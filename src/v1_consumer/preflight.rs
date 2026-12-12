// Copyright 2026 Ego Hygiene
// SPDX-License-Identifier: MIT

//! The release embeds the authoritative stdlib validator; consumer checkouts
//! never supply executable validation code. Python runs without site packages,
//! PYTHONPATH, or imports from the current working directory.

use std::collections::BTreeMap;
use std::fs;
use std::io::{self, Read};
use std::path::Path;
use std::process::Command;

use serde::Deserialize;

use crate::compiler::{CompilerError, CompilerResult, Diagnostic, FailureKind, sha256_hex};

const VALIDATOR: &str = include_str!("../../scripts/validate_identity.py");

pub(super) fn read_source(path: &Path) -> io::Result<Vec<u8>> {
    const MAXIMUM: u64 = 16 * 1024 * 1024;
    let source = fs::File::open(path)?;
    if !source.metadata()?.is_file() {
        return Err(io::Error::new(
            io::ErrorKind::InvalidData,
            "source is not a regular file",
        ));
    }
    let mut bytes = Vec::new();
    source.take(MAXIMUM + 1).read_to_end(&mut bytes)?;
    if bytes.len() as u64 > MAXIMUM {
        return Err(io::Error::new(
            io::ErrorKind::InvalidData,
            "source file exceeds the 16 MiB byte limit",
        ));
    }
    Ok(bytes)
}

#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Snapshot {
    files: BTreeMap<String, String>,
    directories: Vec<String>,
}

impl Snapshot {
    pub(super) fn verify(&self, root: &Path) -> CompilerResult<()> {
        for (relative, digest) in &self.files {
            let path = checked_path(root, relative)?;
            let metadata = fs::metadata(&path).map_err(|error| stale(relative, error))?;
            if !metadata.is_file() {
                return Err(stale(relative, "source is no longer a regular file"));
            }
            let bytes = read_source(&path).map_err(|error| stale(relative, error))?;
            if sha256_hex(&bytes) != *digest {
                return Err(stale(relative, "source bytes changed after preflight"));
            }
        }
        for relative in &self.directories {
            if !checked_path(root, relative)?.is_dir() {
                return Err(stale(relative, "source directory changed after preflight"));
            }
        }
        Ok(())
    }
}

fn checked_path(root: &Path, relative: &str) -> CompilerResult<std::path::PathBuf> {
    crate::compiler::validate_portable_path(relative, "source path")?;
    let mut path = root.to_path_buf();
    for segment in relative.split('/') {
        path.push(segment);
        let metadata = path
            .symlink_metadata()
            .map_err(|error| stale(relative, error))?;
        if metadata.file_type().is_symlink() {
            return Err(stale(relative, "source path traverses a symbolic link"));
        }
    }
    Ok(path)
}

pub(super) fn stale(path: &str, message: impl std::fmt::Display) -> CompilerError {
    CompilerError::new(
        FailureKind::Drifted,
        Diagnostic::error(
            "IDN3303",
            FailureKind::Drifted,
            Some(path.to_owned()),
            message.to_string(),
            "Reload and validate the source, then create a new plan.",
        ),
    )
}

fn unavailable(message: impl std::fmt::Display) -> CompilerError {
    CompilerError::new(
        FailureKind::Unsupported,
        Diagnostic::error(
            "IDN3302",
            FailureKind::Unsupported,
            None,
            format!("cannot run embedded v1 source preflight: {message}"),
            "Install Python 3.11 or newer on PATH (python3 on Unix, python on Windows), or set IDENTITY_PYTHON to its executable path.",
        ),
    )
}

#[derive(Deserialize)]
struct PreflightResult {
    schema: String,
    valid: bool,
    diagnostics: Vec<SourceDiagnostic>,
    snapshot: Snapshot,
}

#[derive(Deserialize)]
struct SourceDiagnostic {
    code: String,
    path: String,
    message: String,
    recovery: String,
    severity: String,
}

pub(super) fn validate(root: &Path) -> CompilerResult<Snapshot> {
    let python = crate::python_runtime::executable();
    let mut command = Command::new(python);
    command
        .args(["-I", "-S", "-", "--repository-root"])
        .arg(root)
        .args(["--format", "json", "--snapshot"]);
    // exec preserves future imports and the validator's normal __main__ entry.
    let source = serde_json::to_string(VALIDATOR).expect("serialize embedded validator");
    let program = format!(
        "import sys\nif sys.version_info < (3, 11):\n    raise SystemExit('Python 3.11 or newer is required')\nexec({source})\n"
    );
    let output = crate::python_runtime::run(
        &mut command,
        program.into_bytes(),
        crate::python_runtime::SOURCE_LIMITS,
    )
    .map_err(unavailable)?;
    let result: PreflightResult = serde_json::from_slice(&output.stdout).map_err(|error| {
        unavailable(format!("invalid authoritative validator response: {error}"))
    })?;
    if result.schema != "identity.diagnostics/v1"
        || result.valid != result.diagnostics.is_empty()
        || result.valid != output.status.success()
        || result
            .diagnostics
            .iter()
            .any(|value| value.severity != "error")
    {
        return Err(unavailable("invalid authoritative validator response"));
    }
    if !result.valid {
        return Err(CompilerError::from_diagnostics(
            FailureKind::Invalid,
            result
                .diagnostics
                .into_iter()
                .map(|value| {
                    Diagnostic::error(
                        value.code,
                        FailureKind::Invalid,
                        Some(value.path),
                        value.message,
                        value.recovery,
                    )
                })
                .collect(),
        ));
    }
    result.snapshot.verify(root)?;
    Ok(result.snapshot)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn snapshot_reverification_bounds_a_source_that_grew_after_validation() {
        let root = tempfile::TempDir::new().unwrap();
        let path = root.path().join("source.json");
        fs::write(&path, b"{}").unwrap();
        let snapshot = Snapshot {
            files: BTreeMap::from([("source.json".to_owned(), sha256_hex(b"{}"))]),
            directories: Vec::new(),
        };
        snapshot.verify(root.path()).unwrap();
        fs::File::options()
            .write(true)
            .open(&path)
            .unwrap()
            .set_len(16 * 1024 * 1024 + 1)
            .unwrap();
        let error = snapshot.verify(root.path()).unwrap_err();
        assert!(error.to_string().contains("16 MiB byte limit"));
        assert_eq!(fs::metadata(path).unwrap().len(), 16 * 1024 * 1024 + 1);
    }
}
