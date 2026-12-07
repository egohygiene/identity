#!/usr/bin/env python3
# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Exercise the exact installed CLI using only new, explicitly synthetic consumers.

The Rust command embeds this trusted standard-library script and the canonical
minimal fixture. It never builds, downloads, installs, or adopts real identity
source. Direct execution is intentionally unsupported without that payload.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import signal
import stat
import subprocess
import sys
import tempfile
import time
from typing import Any


class SelfTestFailure(RuntimeError):
    """A bounded installed-binary check did not produce its expected result."""


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def inventory(root: Path) -> dict[str, dict[str, Any]]:
    result = {}
    for path in sorted(root.rglob("*")):
        metadata = path.lstat()
        if stat.S_ISLNK(metadata.st_mode):
            raise SelfTestFailure("unexpected link in private self-test data")
        if stat.S_ISDIR(metadata.st_mode):
            continue
        if not stat.S_ISREG(metadata.st_mode):
            raise SelfTestFailure("unexpected special file in private self-test data")
        content = path.read_bytes()
        result[path.relative_to(root).as_posix()] = {"bytes": len(content), "sha256": digest(content)}
    return result


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SelfTestFailure(message)


def materialize_fixture(root: Path, fixture: dict[str, dict[str, str]]) -> dict[str, dict[str, Any]]:
    require(bool(fixture), "embedded synthetic fixture is empty")
    for relative, record in sorted(fixture.items()):
        parts = relative.split("/")
        require(parts[0] == ".identity" and all(part not in {"", ".", ".."} for part in parts)
                and "\\" not in relative, "embedded fixture contains an unsafe path")
        content = record["content"].encode("utf-8")
        require(digest(content) == record["sha256"], "embedded fixture hash does not match its bytes")
        path = root.joinpath(*parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(content)
    return inventory(root / ".identity")


def observe_environment() -> dict[str, Any]:
    result = {
        "operatingSystem": platform.system(),
        "kernelRelease": platform.release(),
        "kernelMachine": platform.machine(),
        "pythonImplementation": platform.python_implementation(),
        "pythonVersion": platform.python_version(),
        "pythonPointerBits": 64 if sys.maxsize > 2**32 else 32,
        "physicalHardwareAttested": False,
        "supportedPlatformClaim": False,
    }
    if sys.platform == "darwin":
        try:
            probe = subprocess.run(
                ["/usr/sbin/sysctl", "-n", "sysctl.proc_translated"],
                check=False, capture_output=True, text=True, timeout=5,
            )
            value = probe.stdout.strip()
            result["pythonRosettaTranslated"] = value == "1" if probe.returncode == 0 and value in {"0", "1"} else None
        except (OSError, subprocess.TimeoutExpired):
            result["pythonRosettaTranslated"] = None
    return result


def run_bounded(arguments: list[str], *, cwd: Path, environment: dict[str, str],
                timeout: float = 90) -> subprocess.CompletedProcess[str]:
    """Avoid pipe deadlocks, unbounded captured output and inherited pipe waits."""
    limit = 65_536
    with tempfile.TemporaryFile(dir=cwd) as stdout, tempfile.TemporaryFile(dir=cwd) as stderr:
        child = subprocess.Popen(
            arguments, cwd=cwd, env=environment, stdout=stdout, stderr=stderr,
            start_new_session=os.name == "posix",
        )
        deadline = time.monotonic() + timeout
        failure = None
        while child.poll() is None:
            if os.fstat(stdout.fileno()).st_size > limit or os.fstat(stderr.fileno()).st_size > limit:
                failure = "command exceeded the 64-KiB output limit"
                break
            if time.monotonic() >= deadline:
                failure = "command timed out"
                break
            time.sleep(0.01)
        if failure:
            try:
                if os.name == "posix":
                    os.killpg(child.pid, signal.SIGKILL)
                else:
                    child.kill()
            except ProcessLookupError:
                pass
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
            raise SelfTestFailure(failure)
        stdout.seek(0)
        stderr.seek(0)
        output = stdout.read(limit + 1)
        error_output = stderr.read(limit + 1)
        require(len(output) <= limit and len(error_output) <= limit,
                "command exceeded the 64-KiB output limit")
        return subprocess.CompletedProcess(arguments, child.returncode,
                                           output.decode("utf-8", errors="replace"),
                                           error_output.decode("utf-8", errors="replace"))


class InstalledProbe:
    def __init__(self, binary: Path, root: Path, expected_version: str):
        self.binary = binary
        self.root = root
        self.binary_digest = digest(binary.read_bytes())
        self.expected_version = expected_version
        self.python = str(Path(sys.executable).resolve(strict=True))
        self.steps: list[dict[str, Any]] = []

    def run(self, name: str, arguments: list[str], *, cwd: Path, expected_success: bool = True,
            missing_python: bool = False) -> subprocess.CompletedProcess[str]:
        require(digest(self.binary.read_bytes()) == self.binary_digest, "installed executable changed during self-test")
        environment = os.environ.copy()
        # Freeze the actual selected interpreter before changing child cwd.
        # Relative overrides/PATH entries must not select another executable.
        environment["IDENTITY_PYTHON"] = self.python
        if missing_python:
            environment["IDENTITY_PYTHON"] = str(self.root / "deliberately-absent-python")
        try:
            completed = run_bounded([str(self.binary), *arguments], cwd=cwd, environment=environment)
        except SelfTestFailure as error:
            self.steps.append({"name": name, "status": "failed", "reason": str(error)})
            raise SelfTestFailure(f"{name}: {error}") from error
        except OSError as error:
            self.steps.append({"name": name, "status": "failed", "reason": "command could not start"})
            raise SelfTestFailure(f"{name}: installed command could not start") from error
        matched = (completed.returncode == 0) == expected_success
        self.steps.append({
            "name": name, "status": "passed" if matched else "failed",
            "exitCode": completed.returncode,
            "expected": "success" if expected_success else "nonzero rejection",
            "pythonDeliberatelyUnavailable": missing_python,
        })
        require(matched, f"{name}: unexpected command result; inspect the step in self-test-report.json")
        return completed


def exercise(probe: InstalledProbe, fixture: dict[str, dict[str, str]]) -> dict[str, Any]:
    root = probe.root
    version = probe.run("installed-version", ["--version"], cwd=root)
    require(version.stdout.strip() == f"identity {probe.expected_version}", "installed --version disagrees with this executable")
    help_result = probe.run("installed-help", ["--help"], cwd=root)
    require("v1-init" in help_result.stdout and "v1-generate" in help_result.stdout, "installed help is missing v1 commands")

    fresh = root / "fresh-consumer"
    fresh.mkdir()
    notes = b"Unrelated synthetic consumer notes: preserve these bytes.\n"
    (fresh / "notes.txt").write_bytes(notes)
    (fresh / "request.json").write_bytes(json_bytes({"schema": "identity.initialization-request/v1"}))
    probe.run("v1-init-incomplete-review-candidate", [
        "v1-init", "--repository-root", ".", "--request", "request.json",
        "--output-directory", "review-candidate",
    ], cwd=fresh)
    candidate = fresh / "review-candidate"
    report = json.loads((candidate / "initialization-report.json").read_bytes())
    require(report["status"] == "incomplete" and report["sourceValid"] is False,
            "missing human facts must remain an incomplete review candidate")
    approvals = json.loads((candidate / ".identity/governance/approvals.json").read_bytes())
    require(approvals["decisions"] == [], "initializer invented approvals")
    require(not (fresh / ".identity").exists() and not (fresh / "assets").exists(),
            "initializer adopted canonical source or generated assets")
    candidate_before = inventory(candidate)
    probe.run("v1-init-existing-candidate-refused", [
        "v1-init", "--repository-root", ".", "--request", "request.json",
        "--output-directory", "review-candidate",
    ], cwd=fresh, expected_success=False)
    require(inventory(candidate) == candidate_before, "repeat initialization modified its existing candidate")
    probe.run("legacy-v0-init", [
        "init", "--repository-root", ".", "--project-id", "synthetic-pilot",
        "--display-name", "Synthetic Pilot",
    ], cwd=fresh)
    legacy_before = inventory(fresh / ".identity")
    probe.run("legacy-v0-validate", ["validate", "--repository-root", "."], cwd=fresh)
    probe.run("v1-init-preserves-legacy-source", [
        "v1-init", "--repository-root", ".", "--request", "request.json",
        "--output-directory", "second-review-candidate",
    ], cwd=fresh)
    require(inventory(fresh / ".identity") == legacy_before, "v1 preparation changed legacy canonical source")
    require((fresh / "notes.txt").read_bytes() == notes, "unrelated consumer file changed")

    native = root / "synthetic-v1"
    native.mkdir()
    source_before = materialize_fixture(native, fixture)
    (native / "notes.txt").write_bytes(notes)
    probe.run("v1-missing-runtime-rejected-before-writes", ["v1-generate", "--repository-root", "."],
              cwd=native, expected_success=False, missing_python=True)
    require(not (native / "assets").exists() and not (native / ".cache").exists(),
            "missing v1 runtime caused writes")
    (native / "import-request.json").write_bytes(json_bytes({
        "schema": "identity.initialization-request/v1", "sourceRoot": ".",
    }))
    probe.run("v1-init-exact-synthetic-source-import", [
        "v1-init", "--repository-root", ".", "--request", "import-request.json",
        "--output-directory", "import-review-candidate",
    ], cwd=native)
    imported = native / "import-review-candidate"
    import_report = json.loads((imported / "initialization-report.json").read_bytes())
    require(import_report["status"] == "ready-for-review" and import_report["sourceValid"] is True,
            "validated synthetic import did not remain a separate review candidate")
    require(inventory(imported / ".identity") == source_before,
            "source import changed existing synthetic source or approval bytes")
    probe.run("v1-source-preflight-generate", ["v1-generate", "--repository-root", "."], cwd=native)
    probe.run("v1-verify", ["v1-verify", "--repository-root", "."], cwd=native)
    generated = native / "assets/identity"
    generated_before = inventory(generated)
    require(bool(generated_before), "v1 generation produced no files")
    # Keep the compiler's ownership manifest intact. Drifted generated files
    # require explicit owner approval; this probe never invents that approval.
    outputs = [relative for relative in sorted(generated_before) if relative != ".identity-manifest.json"]
    require(bool(outputs), "generation produced no ordinary output to probe")
    victim = generated / outputs[0]
    original_bytes = victim.read_bytes()
    manifest_bytes = (generated / ".identity-manifest.json").read_bytes()
    drifted_bytes = original_bytes + b"\nintentional synthetic drift\n"
    victim.write_bytes(drifted_bytes)
    probe.run("v1-drift-rejected", ["v1-verify", "--repository-root", "."], cwd=native, expected_success=False)
    probe.run("v1-drift-replacement-refused", ["v1-generate", "--repository-root", "."],
              cwd=native, expected_success=False)
    require(victim.read_bytes() == drifted_bytes
            and (generated / ".identity-manifest.json").read_bytes() == manifest_bytes,
            "drift refusal changed the edited output or its ownership manifest")
    # Restore only the probe's deliberately edited synthetic output from its
    # own captured bytes, then exercise normal verification and generation.
    victim.write_bytes(original_bytes)
    probe.run("v1-restored-verify", ["v1-verify", "--repository-root", "."], cwd=native)
    require(inventory(generated) == generated_before, "captured fixture restoration changed generated bytes")
    inspection = probe.run("v1-inspect-without-python", ["v1-inspect", "--repository-root", "."],
                           cwd=native, missing_python=True)
    require("Pending transactions: 0" in inspection.stdout, "fresh generated fixture unexpectedly has pending transactions")
    recovery = probe.run("v1-no-op-recovery-without-python", ["v1-recover", "--repository-root", "."],
                         cwd=native, missing_python=True)
    require("Recovered 0 v1 Identity transactions" in recovery.stdout, "clean-fixture recovery must be a no-op")
    probe.run("v1-repeat-generation", ["v1-generate", "--repository-root", "."], cwd=native)
    probe.run("v1-final-verify", ["v1-verify", "--repository-root", "."], cwd=native)
    require(inventory(generated) == generated_before, "repeated generation changed deterministic output bytes")
    require(inventory(native / ".identity") == source_before, "generation modified canonical fixture source or approvals")
    require((native / "notes.txt").read_bytes() == notes, "v1 commands changed an unrelated file")
    require(digest(probe.binary.read_bytes()) == probe.binary_digest, "installed executable changed during self-test")
    return {
        "fixture": {
            "source": "tests/fixtures/v1/valid/minimal/.identity",
            "scope": "existing fictional Example Product fixture; its synthetic decisions approve no real brand",
            "files": source_before,
            "inventorySha256": digest(json_bytes(source_before)),
        },
        "generated": {"files": generated_before, "inventorySha256": digest(json_bytes(generated_before))},
        "preservation": {"canonicalSourceAndApprovalsUnchanged": True, "unrelatedFilesUnchanged": True},
        "initialization": {"status": "incomplete", "inventedApprovals": False, "canonicalSourceAdopted": False},
        "driftProbe": {"verifyRefused": True, "replacementWithoutApprovalRefused": True,
                       "restoration": "exact captured synthetic artifact bytes; no approval bypass"},
    }


def run_self_test(binary: Path, output: Path, fixture: dict[str, dict[str, str]],
                  expected_version: str, compiled_architecture: str) -> int:
    require(sys.version_info >= (3, 11), "Python 3.11 or newer is required")
    binary = binary.resolve(strict=True)
    require(binary.is_file(), "installed identity executable is not a regular file")
    # Resolve only the explicitly selected existing parent. Never remove/reuse
    # an existing destination, including dangling links.
    require(output.name not in {"", ".", ".."}, "select a new self-test output directory")
    parent = output.parent.resolve(strict=True)
    require(parent.is_dir(), "self-test output parent must already be a directory")
    output = parent / output.name
    output.mkdir(mode=0o700)
    probe = InstalledProbe(binary, output, expected_version)
    report: dict[str, Any] = {
        "schema": "identity.installed-self-test/v1",
        "status": "running",
        "observedAt": datetime.now(timezone.utc).isoformat(),
        "packageVersion": expected_version,
        "binarySha256": probe.binary_digest,
        "compiledBinaryArchitecture": compiled_architecture,
        "environment": observe_environment(),
        "childInterpreterSelection": "absolute executable of this selected self-test interpreter",
        "directoryPrivacy": "POSIX mode 0700" if os.name == "posix" else "inherited local permissions; no ACL qualification",
        "networkRequested": False,
        "buildRequested": False,
        "scope": "new synthetic consumers only; local smoke, not native release or interrupted-transaction qualification",
        "steps": probe.steps,
    }
    try:
        report.update(exercise(probe, fixture))
        report["status"] = "passed"
    except (SelfTestFailure, OSError, ValueError, KeyError, TypeError) as error:
        report["status"] = "failed"
        # Error arguments, child stdout/stderr and absolute paths are private.
        report["failure"] = str(error) if isinstance(error, SelfTestFailure) else "self-test data or I/O check failed"
    (output / "self-test-report.json").write_bytes(json_bytes(report))
    if report["status"] != "passed":
        print("Identity self-test FAILED. The new output directory was preserved; review self-test-report.json.", file=sys.stderr)
        return 1
    print(f"Identity self-test PASSED: {len(probe.steps)} installed-binary checks; {len(report['generated']['files'])} generated files.")
    print("The new private output directory contains self-test-report.json and explicitly synthetic examples.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--identity", type=Path, required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    arguments = parser.parse_args()
    fixture = globals().get("__identity_self_test_fixture")
    version = globals().get("__identity_self_test_version")
    architecture = globals().get("__identity_self_test_architecture")
    require(isinstance(fixture, dict) and isinstance(version, str) and isinstance(architecture, str),
            "use the installed identity self-test command, which embeds its trusted fixture")
    return run_self_test(arguments.identity, arguments.output_directory, fixture, version, architecture)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (SelfTestFailure, OSError, ValueError) as error:
        message = str(error) if isinstance(error, SelfTestFailure) else "destination unavailable or already exists; choose a new directory with an existing parent"
        print(f"Identity self-test failed: {message}", file=sys.stderr)
        raise SystemExit(1) from error
