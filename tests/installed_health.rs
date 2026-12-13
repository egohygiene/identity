// Copyright 2026 Ego Hygiene
// SPDX-License-Identifier: MIT

//! Public commands must exercise the exact built executable outside a checkout.
//! The self-test itself must never rebuild or require installed support files.

use std::collections::BTreeMap;
use std::fs;
use std::path::Path;
use std::process::Command;

use serde_json::Value;
use sha2::{Digest, Sha256};
use tempfile::TempDir;

fn inventory(root: &Path) -> BTreeMap<String, Value> {
    fn walk(root: &Path, path: &Path, result: &mut BTreeMap<String, Value>) {
        for entry in fs::read_dir(path).unwrap() {
            let path = entry.unwrap().path();
            if path.is_dir() {
                walk(root, &path, result);
            } else {
                let bytes = fs::read(&path).unwrap();
                result.insert(
                    path.strip_prefix(root)
                        .unwrap()
                        .to_str()
                        .unwrap()
                        .replace('\\', "/"),
                    serde_json::json!({
                        "bytes": bytes.len(),
                        "sha256": format!("{:x}", Sha256::digest(&bytes)),
                    }),
                );
            }
        }
    }
    let mut result = BTreeMap::new();
    walk(root, root, &mut result);
    result
}

#[test]
fn doctor_identifies_the_actual_binary_and_missing_runtime_without_private_paths() {
    let temporary = TempDir::new().unwrap();
    let binary = env!("CARGO_BIN_EXE_identity");
    let output = Command::new(binary)
        .current_dir(temporary.path())
        .args(["doctor", "--format", "json"])
        .output()
        .unwrap();
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let report: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(report["schema"], "identity.doctor/v1");
    assert_eq!(report["python"]["ready"], true);
    assert_eq!(report["networkRequested"], false);
    assert_eq!(report["buildRequested"], false);
    assert_eq!(report["supportedPlatformClaim"], false);
    assert_eq!(
        report["binarySha256"],
        format!("{:x}", Sha256::digest(fs::read(binary).unwrap()))
    );
    assert!(!String::from_utf8_lossy(&output.stdout).contains(temporary.path().to_str().unwrap()));
    let missing = temporary.path().join("missing-python");
    for arguments in [
        vec!["doctor", "--format", "json"],
        vec!["self-test", "--output-directory", "must-not-exist"],
    ] {
        let failure = Command::new(binary)
            .current_dir(temporary.path())
            .env("IDENTITY_PYTHON", &missing)
            .args(arguments)
            .output()
            .unwrap();
        assert!(!failure.status.success());
        let stderr = String::from_utf8_lossy(&failure.stderr);
        assert!(stderr.contains("Python 3.11"));
        assert!(!stderr.contains(temporary.path().to_str().unwrap()));
        assert!(
            !String::from_utf8_lossy(&failure.stdout).contains(temporary.path().to_str().unwrap())
        );
    }
    assert!(!temporary.path().join("must-not-exist").exists());
    assert_eq!(fs::read_dir(temporary.path()).unwrap().count(), 0);
}

#[test]
fn installed_self_test_preserves_canonical_fixture_and_refuses_existing_destination() {
    let temporary = TempDir::new().unwrap();
    // Consumer Python files and PYTHONPATH must never become executable code.
    fs::write(
        temporary.path().join("json.py"),
        "raise RuntimeError('untrusted consumer code')\n",
    )
    .unwrap();
    fs::write(
        temporary.path().join("sitecustomize.py"),
        "raise RuntimeError('untrusted consumer code')\n",
    )
    .unwrap();
    fs::write(
        temporary.path().join("notes.txt"),
        "keep unrelated caller bytes",
    )
    .unwrap();
    let output_root = temporary.path().join("private pilot");
    let output = Command::new(env!("CARGO_BIN_EXE_identity"))
        .current_dir(temporary.path())
        .env("PYTHONPATH", temporary.path())
        .arg("self-test")
        .arg("--output-directory")
        .arg(&output_root)
        .output()
        .unwrap();
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    assert!(String::from_utf8_lossy(&output.stdout).contains("self-test PASSED"));
    let bytes = fs::read(output_root.join("self-test-report.json")).unwrap();
    let report: Value = serde_json::from_slice(&bytes).unwrap();
    assert_eq!(report["status"], "passed");
    assert_eq!(report["packageVersion"], env!("CARGO_PKG_VERSION"));
    assert_eq!(report["networkRequested"], false);
    assert_eq!(report["buildRequested"], false);
    assert_eq!(report["initialization"]["status"], "incomplete");
    assert_eq!(report["initialization"]["inventedApprovals"], false);
    assert_eq!(
        report["preservation"]["canonicalSourceAndApprovalsUnchanged"],
        true
    );
    assert_eq!(report["preservation"]["unrelatedFilesUnchanged"], true);
    let canonical =
        Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/v1/valid/minimal/.identity");
    let expected = serde_json::to_value(inventory(&canonical)).unwrap();
    assert_eq!(report["fixture"]["files"], expected);
    assert_eq!(
        serde_json::to_value(inventory(&output_root.join("synthetic-v1/.identity"))).unwrap(),
        expected
    );
    assert!(
        report["steps"]
            .as_array()
            .unwrap()
            .iter()
            .all(|step| step["status"] == "passed")
    );
    let recovery = report["steps"]
        .as_array()
        .unwrap()
        .iter()
        .find(|step| step["name"] == "v1-no-op-recovery-without-python")
        .unwrap();
    assert_eq!(recovery["pythonDeliberatelyUnavailable"], true);
    assert!(!String::from_utf8_lossy(&bytes).contains(temporary.path().to_str().unwrap()));
    assert_eq!(
        fs::read_to_string(temporary.path().join("notes.txt")).unwrap(),
        "keep unrelated caller bytes"
    );
    assert!(!temporary.path().join(".identity").exists());
    assert!(!temporary.path().join("assets").exists());
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        assert_eq!(
            fs::metadata(&output_root).unwrap().permissions().mode() & 0o777,
            0o700
        );
    }
    let before = inventory(&output_root);
    let again = Command::new(env!("CARGO_BIN_EXE_identity"))
        .arg("self-test")
        .arg("--output-directory")
        .arg(&output_root)
        .output()
        .unwrap();
    assert!(!again.status.success());
    assert_eq!(inventory(&output_root), before);
}
