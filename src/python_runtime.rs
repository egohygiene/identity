// Copyright 2026 Ego Hygiene
// SPDX-License-Identifier: MIT

//! Interpreter selection and finite execution of trusted embedded Python.

use std::ffi::OsString;
use std::io::{self, Read, Write};
use std::process::{Child, Command, Output, Stdio};
use std::sync::mpsc;
use std::thread;
use std::time::{Duration, Instant};

#[derive(Clone, Copy)]
pub(crate) struct Limits {
    pub timeout: Duration,
    pub output_bytes: usize,
}

pub(crate) const SOURCE_LIMITS: Limits = Limits {
    timeout: Duration::from_mins(1),
    output_bytes: 4 * 1024 * 1024,
};

pub(crate) fn executable() -> OsString {
    std::env::var_os("IDENTITY_PYTHON")
        .unwrap_or_else(|| if cfg!(windows) { "python" } else { "python3" }.into())
}

struct OwnedChild {
    child: Child,
    stopped: bool,
}

impl OwnedChild {
    fn stop(&mut self) {
        if self.stopped {
            return;
        }
        self.stopped = true;
        // A dedicated Unix process group also contains a trusted interpreter's
        // descendants, including one retaining a pipe after the leader exits.
        #[cfg(unix)]
        if let Ok(group) = i32::try_from(self.child.id()) {
            unsafe extern "C" {
                fn kill(pid: i32, signal: i32) -> i32;
            }
            // SAFETY: spawn selected process_group(0), so this positive child ID
            // identifies only our new process group. SIGKILL has no pointer args.
            unsafe {
                kill(-group, 9);
            }
        }
        let _ = self.child.kill();
        let _ = self.child.wait();
    }
}

impl Drop for OwnedChild {
    fn drop(&mut self) {
        self.stop();
    }
}

enum Event {
    Input(io::Result<()>),
    Stdout(io::Result<Vec<u8>>),
    Stderr(io::Result<Vec<u8>>),
}

fn capture(stream: impl Read, limit: usize) -> io::Result<Vec<u8>> {
    let mut bytes = Vec::new();
    stream.take((limit as u64) + 1).read_to_end(&mut bytes)?;
    if bytes.len() > limit {
        return Err(io::Error::new(
            io::ErrorKind::InvalidData,
            "isolated Python exceeded its output byte limit",
        ));
    }
    Ok(bytes)
}

/// Bound input delivery, both output pipes and the total subprocess lifetime.
/// The caller supplies trusted embedded code, never consumer executable code.
pub(crate) fn run(command: &mut Command, program: Vec<u8>, limits: Limits) -> io::Result<Output> {
    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        command.process_group(0);
    }
    let child = command
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()?;
    let mut owned = OwnedChild {
        child,
        stopped: false,
    };
    let mut stdin = owned.child.stdin.take().expect("piped Python stdin");
    let stdout = owned.child.stdout.take().expect("piped Python stdout");
    let stderr = owned.child.stderr.take().expect("piped Python stderr");
    let (sender, receiver) = mpsc::channel();
    let input_sender = sender.clone();
    thread::spawn(move || {
        let result = stdin.write_all(&program);
        drop(stdin);
        let _ = input_sender.send(Event::Input(result));
    });
    let stdout_sender = sender.clone();
    thread::spawn(move || {
        let _ = stdout_sender.send(Event::Stdout(capture(stdout, limits.output_bytes)));
    });
    thread::spawn(move || {
        let _ = sender.send(Event::Stderr(capture(stderr, limits.output_bytes)));
    });
    let started = Instant::now();
    let mut input_sent = false;
    let mut output = None;
    let mut error_output = None;
    let mut status = None;
    loop {
        if status.is_none() {
            status = owned.child.try_wait()?;
        }
        if input_sent
            && output.is_some()
            && error_output.is_some()
            && let Some(status) = status
        {
            owned.stop();
            return Ok(Output {
                status,
                stdout: output.expect("captured Python stdout"),
                stderr: error_output.expect("captured Python stderr"),
            });
        }
        if started.elapsed() >= limits.timeout {
            return Err(io::Error::new(
                io::ErrorKind::TimedOut,
                "isolated Python exceeded its total time limit",
            ));
        }
        match receiver.recv_timeout(Duration::from_millis(5)) {
            Ok(Event::Input(result)) => {
                result?;
                input_sent = true;
            }
            Ok(Event::Stdout(result)) => output = Some(result?),
            Ok(Event::Stderr(result)) => error_output = Some(result?),
            Err(mpsc::RecvTimeoutError::Timeout) => {}
            Err(mpsc::RecvTimeoutError::Disconnected) => {
                // The leader may need another scheduling turn after its pipes
                // close. Continue observing it within the same total deadline.
                thread::sleep(Duration::from_millis(5));
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn command(source: &str) -> Command {
        let mut command = Command::new(executable());
        command.args(["-I", "-S", "-c", source]);
        command
    }

    #[test]
    fn both_pipes_and_exit_status_are_preserved() {
        // Python's text streams translate LF on Windows. Test the pipe bytes directly.
        let source = concat!(
            "import sys\n",
            "sys.stdout.buffer.write(sys.stdin.buffer.read())\n",
            "sys.stderr.buffer.write(b'error\\n')\n",
            "sys.exit(3)\n",
        );
        let input = b"input\x00\r\n\xff\n";
        let result = run(&mut command(source), input.to_vec(), SOURCE_LIMITS).unwrap();
        assert_eq!(result.stdout, input);
        assert_eq!(result.stderr, b"error\n");
        assert_eq!(result.status.code(), Some(3));
    }

    #[test]
    fn each_output_pipe_has_a_finite_limit() {
        for stream in ["stdout", "stderr"] {
            let source =
                format!("import sys; sys.{stream}.write('x' * 4096); sys.{stream}.flush()");
            let error = run(
                &mut command(&source),
                Vec::new(),
                Limits {
                    timeout: Duration::from_secs(2),
                    output_bytes: 128,
                },
            )
            .unwrap_err();
            assert_eq!(error.kind(), io::ErrorKind::InvalidData);
        }
    }

    #[test]
    fn stalled_input_delivery_obeys_the_same_deadline() {
        let start = Instant::now();
        let error = run(
            &mut command("import time; time.sleep(30)"),
            vec![b'x'; 1024 * 1024],
            Limits {
                timeout: Duration::from_millis(150),
                output_bytes: 128,
            },
        )
        .unwrap_err();
        assert_eq!(error.kind(), io::ErrorKind::TimedOut);
        assert!(start.elapsed() < Duration::from_secs(3));
    }

    #[cfg(target_os = "linux")]
    #[test]
    fn deadline_stops_an_owned_descendant_retaining_the_pipe() {
        let directory = tempfile::TempDir::new().unwrap();
        let pid_file = directory.path().join("child.pid");
        let source = "import pathlib, subprocess, sys; child=subprocess.Popen([sys.executable, '-I', '-S', '-c', 'import time; time.sleep(30)']); pathlib.Path(sys.argv[1]).write_text(str(child.pid))";
        let mut child = command(source);
        child.arg(&pid_file);
        let error = run(
            &mut child,
            Vec::new(),
            Limits {
                timeout: Duration::from_millis(500),
                output_bytes: 128,
            },
        )
        .unwrap_err();
        assert_eq!(error.kind(), io::ErrorKind::TimedOut);
        let pid = std::fs::read_to_string(pid_file).unwrap();
        // Signal delivery and the container init's orphan reaping are async.
        // A zombie is already terminated; do not mistake that for a live child.
        let stopped = || {
            std::fs::read_to_string(format!("/proc/{pid}/status")).map_or(true, |status| {
                status.lines().any(|line| line.starts_with("State:\tZ"))
            })
        };
        let start = Instant::now();
        while !stopped() && start.elapsed() < Duration::from_secs(1) {
            thread::sleep(Duration::from_millis(5));
        }
        assert!(stopped(), "owned descendant must no longer be running");
    }
}
