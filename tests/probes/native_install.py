#!/usr/bin/env python3
# Copyright 2027 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Rehearse the documented Mac pilot and a second source install in a disposable prefix."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import qualify_release_archive as archive

PILOT = "89ea6aa8554723c229b1eb6017ffa9da3a2e6247"
PILOT_TREE = "5fb825f78556a29965dfd34cb89308ffec0f61b3"


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def git(root, rev):
    return subprocess.check_output(["git", "rev-parse", "--verify", rev], cwd=root, text=True).strip()


def rehearse(pilot, work):
    require(sys.platform == "darwin" and sys.version_info >= (3, 11), "native Mac with Python 3.11+ required")
    require(git(pilot, "HEAD") == PILOT and git(pilot, "HEAD^{tree}") == PILOT_TREE, "wrong pilot checkout")
    host = archive.host_observation({"os": "macos", "architecture": archive.architecture(platform.machine())})
    head, tree = git(ROOT, "HEAD"), git(ROOT, "HEAD^{tree}")
    require(head != PILOT, "select a different source for replacement")
    prefix = work / "tools" / "pilot"
    sentinel = work / "tools" / "unrelated"
    sentinel.parent.mkdir()
    sentinel.write_bytes(b"keep this file")
    binary = prefix / "bin" / "identity"
    env = {**os.environ, "IDENTITY_PYTHON": sys.executable}

    def invoke(*args, refused=False):
        proc = subprocess.run(args, cwd=work, env=env, timeout=2100, capture_output=True)
        if proc.returncode != (1 if refused else 0):
            raise RuntimeError(f"unexpected exit {proc.returncode} during {Path(args[0]).name} {args[3] if args[0] == sys.executable else args[1]}")
        require(sentinel.read_bytes() == b"keep this file", "sibling changed")
        return proc.stdout

    def manage(operation, *args, root=ROOT, refused=False):
        return invoke(sys.executable, "-I", root / "scripts/install_identity.py",
                      operation, "--prefix", prefix, *args, refused=refused)

    def inspect(commit, source_tree):
        active = (prefix / "current").resolve(strict=True)
        receipt = json.loads((active / "install-receipt.json").read_bytes())
        require(receipt["sourceCommit"] == commit and receipt["provenance"]["sourceTree"] == source_tree,
                "installer activated the wrong source")
        require(receipt["provenance"]["cargoLocked"], "unlocked source build")
        digest = hashlib.sha256(binary.read_bytes()).hexdigest()
        require(receipt["members"]["identity"]["sha256"] == digest, "wrong installed bytes")
        require(json.loads(manage("doctor")), "empty doctor report")
        return active.name, digest

    def install(root, commit, source_tree):
        # The historical installer's hardware check cannot recognize an Intel
        # Mac without hw.optional.arm64. Keep the source and tree pin unchanged.
        installer = ROOT if host["hostArchitecture"] == "x86_64" else root
        manage("source", "--repository-root", root, "--source-commit", commit,
               "--source-tree", source_tree, root=installer)
        slot, digest = inspect(commit, source_tree)
        output = work / commit
        invoke(binary, "self-test", "--output-directory", output)
        report = json.loads((output / "self-test-report.json").read_bytes())
        steps = {row["name"] for row in report["steps"] if row["status"] == "passed"}
        required = {"legacy-v0-init", "v1-init-exact-synthetic-source-import", "v1-drift-rejected",
                    "v1-drift-replacement-refused", "v1-restored-verify", "v1-final-verify"}
        require(report["status"] == "passed" and report["binarySha256"] == digest and
                len(steps) == len(report["steps"]) >= 18 and required <= steps, "incomplete installed self-test")
        require(report["environment"]["pythonRosettaTranslated"] is not True, "translated self-test")
        receipt = json.loads((prefix / "current/install-receipt.json").read_bytes())
        print(json.dumps({"commit": commit, "installer": git(installer, "HEAD"), "tree": source_tree, "sha256": digest,
                          "macOS": platform.mac_ver()[0], "cpu": platform.machine(),
                          "translation": host["translation"], "python": platform.python_version(),
                          "rust": receipt["provenance"]["rustToolchain"], "doctor": "passed",
                          "selfTest": len(steps)}), flush=True)
        return slot, digest

    before = install(pilot, PILOT, PILOT_TREE)
    after = install(ROOT, head, tree)
    require(before[0] != after[0], "replacement reused the old installation")
    manage("rollback")
    require(inspect(PILOT, PILOT_TREE) == before, "rollback changed original bytes")
    manage("rollback", "--installation", after[0])
    require(inspect(head, tree) == after, "reactivation changed replacement bytes")
    extra = prefix / "unowned"
    extra.write_bytes(b"keep")
    manage("uninstall", refused=True)
    require(extra.read_bytes() == b"keep", "uninstall removed foreign content")
    extra.unlink()
    require(inspect(head, tree) == after, "refusal changed installation")
    manage("uninstall")
    require(not os.path.lexists(prefix), "owned prefix still exists")
    print("Source replacement, exact rollback, reactivation, foreign-file refusal and clean uninstall passed.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="identity-pilot-") as directory:
        rehearse(Path(sys.argv[1]).resolve(strict=True), Path(directory).resolve(strict=True))
