// Copyright 2026 Ego Hygiene
// SPDX-License-Identifier: MIT

//! Thin installed-consumer diagnostics. Trusted code and the existing fictional
//! fixture travel in the binary; no checkout, build or network is required.

use std::ffi::OsStr;
use std::fs;
use std::io::{Read, Write};
use std::process::{Child, Command, Stdio};
use std::sync::mpsc;
use std::thread;
use std::time::{Duration, Instant};

use anyhow::{Context, Result, bail};
use serde_json::{Value, json};

use crate::cli::{DoctorArguments, HealthFormat, SelfTestArguments};
use crate::compiler::sha256_hex;

const SELF_TEST: &str = include_str!("../scripts/self_test_identity.py");
const PYTHON_PROBE: &str = r"import json, platform, sys
print(json.dumps({
    'version': list(sys.version_info[:3]),
    'implementation': platform.python_implementation(),
    'operatingSystem': platform.system(),
    'kernelRelease': platform.release(),
    'kernelMachine': platform.machine(),
    'pythonPointerBits': 64 if sys.maxsize > 2**32 else 32,
}))
";
const PYTHON_RECOVERY: &str = "Install Python 3.11 or newer separately, or set IDENTITY_PYTHON to its executable. Then run identity doctor again.";

macro_rules! fixture_file {
    ($relative:literal) => {
        (
            $relative,
            include_str!(concat!("../tests/fixtures/v1/valid/minimal/", $relative)),
        )
    };
}

// These are references to the one canonical fixture, not maintained copies.
// The integration test compares this report with the complete source fixture.
const FIXTURE: &[(&str, &str)] = &[
    fixture_file!(".identity/brief.md"),
    fixture_file!(".identity/candidates/README.md"),
    fixture_file!(".identity/defaults/organization.tokens.json"),
    fixture_file!(".identity/governance/approvals.json"),
    fixture_file!(".identity/governance/provenance.json"),
    fixture_file!(".identity/guidance/design-references.json"),
    fixture_file!(".identity/guidance/design-system.json"),
    fixture_file!(".identity/guidance/mascot.json"),
    fixture_file!(".identity/guidance/usage.json"),
    fixture_file!(".identity/guidance/voice.json"),
    fixture_file!(".identity/identity.json"),
    fixture_file!(".identity/overrides/product.tokens.json"),
    fixture_file!(".identity/references/README.md"),
    fixture_file!(".identity/sources/kern.svg"),
    fixture_file!(".identity/sources/legacy-wordmark.svg"),
    fixture_file!(".identity/sources/mark.svg"),
    fixture_file!(".identity/targets/profiles.json"),
];

fn stop_probe(child: &mut Child) {
    let _ = child.kill();
    let deadline = Instant::now() + Duration::from_secs(1);
    while child.try_wait().is_ok_and(|status| status.is_none()) && Instant::now() < deadline {
        thread::sleep(Duration::from_millis(10));
    }
}

fn bounded_probe(command: &mut Command) -> Result<Vec<u8>> {
    const MAXIMUM_OUTPUT: u64 = 65_536;
    let mut child = command
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()?;
    let stdout = child
        .stdout
        .take()
        .context("Python probe stdout is unavailable")?;
    let (sender, receiver) = mpsc::channel();
    thread::spawn(move || {
        let mut bytes = Vec::new();
        let result = stdout
            .take(MAXIMUM_OUTPUT + 1)
            .read_to_end(&mut bytes)
            .map(|_| bytes);
        let _ = sender.send(result);
    });
    let deadline = Instant::now() + Duration::from_secs(10);
    let mut captured = None;
    loop {
        if captured.is_none()
            && let Ok(result) = receiver.try_recv()
        {
            captured = Some(result?);
        }
        if captured.as_ref().is_some_and(|bytes| bytes.len() > 65_536) {
            stop_probe(&mut child);
            bail!("Python probe exceeded its output limit");
        }
        if let Some(status) = child.try_wait()? {
            if !status.success() {
                bail!("Python probe failed");
            }
            break;
        }
        if Instant::now() >= deadline {
            stop_probe(&mut child);
            bail!("Python probe exceeded its ten-second limit");
        }
        thread::sleep(Duration::from_millis(10));
    }
    let bytes = if let Some(bytes) = captured {
        bytes
    } else {
        receiver
            .recv_timeout(Duration::from_secs(1))
            .context("Python probe output is unavailable")??
    };
    if bytes.len() > 65_536 {
        bail!("Python probe exceeded its output limit");
    }
    Ok(bytes)
}

fn python_observation(python: &OsStr) -> Value {
    let result = bounded_probe(Command::new(python).args(["-I", "-S", "-c", PYTHON_PROBE]));
    let Ok(output) = result else {
        return json!({"ready": false, "status": "unavailable", "recovery": PYTHON_RECOVERY});
    };
    let Ok(mut result) = serde_json::from_slice::<Value>(&output) else {
        return json!({"ready": false, "status": "invalid-probe-response", "recovery": PYTHON_RECOVERY});
    };
    let version = result.get("version").and_then(Value::as_array);
    let ready = version.is_some_and(|version| {
        version.len() == 3
            && version[0].as_u64().is_some()
            && version[1].as_u64().is_some()
            && version[2].as_u64().is_some()
            && (version[0].as_u64(), version[1].as_u64()) >= (Some(3), Some(11))
    });
    if !result.is_object() {
        return json!({"ready": false, "status": "invalid-probe-response", "recovery": PYTHON_RECOVERY});
    }
    result["ready"] = json!(ready);
    result["status"] = json!(if ready {
        "available"
    } else {
        "unsupported-version"
    });
    result["minimumVersion"] = json!("3.11");
    if !ready {
        result["recovery"] = json!(PYTHON_RECOVERY);
    }
    result
}

fn doctor_report() -> Result<Value> {
    let binary = std::env::current_exe().context("cannot locate this Identity executable")?;
    let bytes = fs::read(binary).context("cannot read this Identity executable for its SHA-256")?;
    Ok(json!({
        "schema": "identity.doctor/v1",
        "packageVersion": env!("CARGO_PKG_VERSION"),
        "binarySha256": sha256_hex(&bytes),
        "compiledBinaryOperatingSystem": std::env::consts::OS,
        "compiledBinaryArchitecture": std::env::consts::ARCH,
        "pythonSelection": if std::env::var_os("IDENTITY_PYTHON").is_some() {
            "IDENTITY_PYTHON"
        } else {
            "platform default"
        },
        "python": python_observation(&crate::python_runtime::executable()),
        "networkRequested": false,
        "buildRequested": false,
        "physicalHardwareAttested": false,
        "supportedPlatformClaim": false,
    }))
}

pub(crate) fn doctor(arguments: &DoctorArguments) -> Result<()> {
    let report = doctor_report()?;
    let ready = report["python"]["ready"].as_bool() == Some(true);
    match arguments.format {
        HealthFormat::Json => println!("{}", serde_json::to_string_pretty(&report)?),
        HealthFormat::Human => {
            println!("Identity {}", env!("CARGO_PKG_VERSION"));
            println!(
                "Binary: {} / {}; sha256:{}",
                std::env::consts::OS,
                std::env::consts::ARCH,
                report["binarySha256"].as_str().unwrap_or_default(),
            );
            println!(
                "Python 3.11+: {} (selection: {})",
                report["python"]["status"].as_str().unwrap_or("unavailable"),
                report["pythonSelection"].as_str().unwrap_or_default(),
            );
            if let Some(version) = report["python"]["version"].as_array() {
                println!(
                    "Selected interpreter version: {}",
                    version
                        .iter()
                        .map(Value::to_string)
                        .collect::<Vec<_>>()
                        .join(".")
                );
            }
            if ready {
                println!(
                    "Ready for local v1 initialization and source preflight. No platform-support qualification is implied."
                );
            } else {
                println!("{PYTHON_RECOVERY}");
            }
        }
    }
    if !ready {
        bail!("Identity v1 prerequisites are incomplete; {PYTHON_RECOVERY}");
    }
    Ok(())
}

pub(crate) fn self_test(arguments: &SelfTestArguments) -> Result<()> {
    let python = crate::python_runtime::executable();
    if python_observation(&python)["ready"].as_bool() != Some(true) {
        bail!("Identity self-test requires the selected Python 3.11+; {PYTHON_RECOVERY}");
    }
    let binary = std::env::current_exe()
        .context("cannot locate this Identity executable")?
        .canonicalize()
        .context("cannot resolve this Identity executable")?;
    let fixture = FIXTURE
        .iter()
        .map(|(path, content)| {
            (
                (*path).to_owned(),
                json!({"content": content, "sha256": sha256_hex(content.as_bytes())}),
            )
        })
        .collect::<serde_json::Map<_, _>>();
    let program = format!(
        "__identity_self_test_fixture = {}\n__identity_self_test_version = {}\n__identity_self_test_architecture = {}\nexec({})\n",
        serde_json::to_string(&fixture)?,
        serde_json::to_string(env!("CARGO_PKG_VERSION"))?,
        serde_json::to_string(std::env::consts::ARCH)?,
        serde_json::to_string(SELF_TEST)?,
    );
    run_self_test_program(&python, &binary, &arguments.output_directory, program)
}

fn run_self_test_program(
    python: &OsStr,
    binary: &std::path::Path,
    output_directory: &std::path::Path,
    program: String,
) -> Result<()> {
    let mut child = Command::new(python)
        .args(["-I", "-S", "-", "--identity"])
        .arg(binary)
        .arg("--output-directory")
        .arg(output_directory)
        .stdin(Stdio::piped())
        .spawn()
        .context("cannot start the isolated installed-binary self-test")?;
    let mut stdin = child
        .stdin
        .take()
        .context("self-test stdin is unavailable")?;
    let (sender, receiver) = mpsc::channel();
    thread::spawn(move || {
        let result = stdin.write_all(program.as_bytes());
        drop(stdin);
        let _ = sender.send(result);
    });
    let deadline = Instant::now() + Duration::from_mins(3);
    let status = loop {
        if let Some(status) = child
            .try_wait()
            .context("cannot observe the installed-binary self-test")?
        {
            break status;
        }
        if Instant::now() >= deadline {
            stop_probe(&mut child);
            bail!(
                "installed-binary self-test exceeded its 180-second total limit; preserve its private output for inspection"
            );
        }
        thread::sleep(Duration::from_millis(10));
    };
    receiver
        .recv_timeout(Duration::from_secs(1))
        .context("embedded self-test input was not consumed within its deadline")?
        .context("cannot send the embedded installed-binary self-test")?;
    if !status.success() {
        bail!("installed-binary self-test failed; an existing destination is never replaced");
    }
    Ok(())
}
