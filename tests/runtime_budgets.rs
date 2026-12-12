// Copyright 2026 Ego Hygiene
// SPDX-License-Identifier: MIT

//! Public CLI refusal must preserve a consumer when the selected interpreter
//! exceeds the finite output budget. Only a disposable test interpreter runs.

#![cfg(unix)]

use std::collections::BTreeMap;
use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::Path;
use std::process::Command;

fn copy(source: &Path, target: &Path) {
    fs::create_dir_all(target).unwrap();
    for entry in fs::read_dir(source).unwrap() {
        let path = entry.unwrap().path();
        let output = target.join(path.file_name().unwrap());
        if path.is_dir() {
            copy(&path, &output);
        } else {
            fs::copy(&path, &output).unwrap();
        }
    }
}

fn inventory(root: &Path) -> BTreeMap<String, Vec<u8>> {
    fn walk(root: &Path, path: &Path, files: &mut BTreeMap<String, Vec<u8>>) {
        for entry in fs::read_dir(path).unwrap() {
            let path = entry.unwrap().path();
            if path.is_dir() {
                walk(root, &path, files);
            } else {
                files.insert(
                    path.strip_prefix(root)
                        .unwrap()
                        .to_string_lossy()
                        .into_owned(),
                    fs::read(path).unwrap(),
                );
            }
        }
    }
    let mut files = BTreeMap::new();
    walk(root, root, &mut files);
    files
}

#[test]
fn oversized_interpreter_output_refuses_generate_and_init_without_writes() {
    let temporary = tempfile::TempDir::new().unwrap();
    let root = temporary.path().join("consumer");
    copy(
        &Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/v1/valid/minimal"),
        &root,
    );
    let request = root.join("request.json");
    fs::write(&request, b"{}").unwrap();
    let candidate = root.join("candidate");
    let interpreter = temporary.path().join("test-python");
    fs::write(
        &interpreter,
        b"#!/usr/bin/env python3\nimport os\nos.write(1, b'x' * (4 * 1024 * 1024 + 1))\n",
    )
    .unwrap();
    fs::set_permissions(&interpreter, fs::Permissions::from_mode(0o700)).unwrap();
    let original = inventory(&root);
    for init in [false, true] {
        let mut command = Command::new(env!("CARGO_BIN_EXE_identity"));
        command
            .env("IDENTITY_PYTHON", &interpreter)
            .current_dir(temporary.path());
        if init {
            command
                .arg("v1-init")
                .arg("--request")
                .arg(&request)
                .arg("--output-directory")
                .arg(&candidate);
        } else {
            command.arg("v1-generate");
        }
        let result = command
            .arg("--repository-root")
            .arg(&root)
            .output()
            .unwrap();
        assert!(!result.status.success());
        assert!(
            result.stdout.len() < 65_536,
            "refusal must not forward the oversized output"
        );
        assert!(String::from_utf8_lossy(&result.stderr).contains("limit"));
        assert_eq!(inventory(&root), original);
        assert!(!candidate.exists());
        assert!(!root.join("assets/identity").exists());
    }
}
