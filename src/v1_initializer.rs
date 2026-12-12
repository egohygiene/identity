// Copyright 2026 Ego Hygiene
// SPDX-License-Identifier: MIT

//! Optional source preparation shares the v1 isolated Python runtime boundary.
//! Only trusted, release-embedded code executes; a consumer supplies data paths.

use std::io::Write;
use std::process::Command;

use anyhow::{Context, Result, bail};

use crate::cli::V1InitArguments;
use crate::compiler::sha256_hex;

const INITIALIZER: &str = include_str!("../scripts/initialize_identity.py");
const VALIDATOR: &str = include_str!("../scripts/validate_identity.py");

pub(crate) fn run(arguments: &V1InitArguments) -> Result<()> {
    let python = crate::python_runtime::executable();
    let mut command = Command::new(python);
    command
        .args(["-I", "-S", "-", "--repository-root"])
        .arg(&arguments.repository_root)
        .arg("--request")
        .arg(&arguments.request)
        .arg("--output-directory")
        .arg(&arguments.output_directory);
    let program = format!(
        "import sys\nif sys.version_info < (3, 11):\n    raise SystemExit('Python 3.11 or newer is required')\n__identity_validator_source = {}\n__identity_initializer_sha256 = {}\n__identity_implementation_version = {}\nexec({})\n",
        serde_json::to_string(VALIDATOR)?,
        serde_json::to_string(&sha256_hex(INITIALIZER.as_bytes()))?,
        serde_json::to_string(env!("CARGO_PKG_VERSION"))?,
        serde_json::to_string(INITIALIZER)?,
    );
    let output = crate::python_runtime::run(
        &mut command,
        program.into_bytes(),
        crate::python_runtime::SOURCE_LIMITS,
    ).context("v1-init requires bounded Python 3.11+ execution; install it separately or select IDENTITY_PYTHON")?;
    std::io::stdout().write_all(&output.stdout)?;
    std::io::stderr().write_all(&output.stderr)?;
    if !output.status.success() {
        bail!("v1 candidate preparation failed; supplied source is not adopted or regenerated");
    }
    Ok(())
}
