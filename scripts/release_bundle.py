#!/usr/bin/env python3
# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Assemble and verify a closed Identity release payload without publishing it.

The selected source, target declarations and package receipts are caller inputs.
Integrity/source binding does not authenticate a build or a remote release.
Only the workflow's independent annotated-tag admission supplies that gate.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tarfile
from typing import Any
import zipfile

if __package__:
    from . import package_release as archive_lib
    from .release_targets import artifact_filename, get_target, load_targets
    from .verify_release import SEMVER
    from .release_inventory import validate_target_package_source
else:
    import package_release as archive_lib
    from release_targets import artifact_filename, get_target, load_targets
    from verify_release import SEMVER
    from release_inventory import validate_target_package_source


OBJECT_ID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")  # Basic shape only; no remote admission.
SCHEMA = "identity.release-artifacts/v1"
PACKAGE_SCHEMA = "identity.target-package/v1"
SMOKE_SCHEMA = "identity.local-archive-smoke/v1"
MANIFEST = "release-manifest.json"
MATRIX = "COMPATIBILITY.md"
CHECKSUMS = "SHA256SUMS"
MAX_FILE_BYTES = archive_lib.MAX_ARCHIVE
MAX_TOTAL_BYTES = 512 * 1024 * 1024
MAX_JSON_BYTES = archive_lib.MAX_METADATA
PACKAGE_KEYS = {
    "schema", "releaseVersion", "sourceCommit", "rustTarget", "targetId",
    "selection", "archive", "binary", "members", "runtime", "sbomScope", "claims",
}
PACKAGE_CLAIMS = {
    "formatAndArchitecture": "passed", "nativeExecution": "not-run",
    "downloadedInstall": "not-run", "published": "not-run",
}
SMOKE_CLAIMS = {
    "localArchiveExecution": "passed", "downloadedInstall": "not-run",
    "upgradeRollback": "not-run", "published": "not-run",
}


class BundleError(ValueError):
    """A source, inventory, integrity or evidence boundary did not match."""


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode("utf-8")


def fingerprint(data: bytes) -> dict[str, Any]:
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def require_keys(value: Any, expected: set[str], context: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != expected:
        raise BundleError(f"{context} must contain exactly its declared fields")
    return value


def parse_json(data: bytes, context: str) -> dict[str, Any]:
    if len(data) > MAX_JSON_BYTES:
        raise BundleError(f"{context} exceeds its JSON byte budget")
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result = {}
        for key, value in items:
            if key in result:
                raise BundleError(f"{context} contains duplicate object keys")
            result[key] = value
        return result
    def constant(_: str) -> None:
        raise BundleError(f"{context} contains non-finite JSON")
    def finite_float(value: str) -> float:
        number = float(value)
        if not math.isfinite(number):
            raise BundleError(f"{context} contains non-finite JSON")
        return number
    try:
        value = json.loads(data.decode("utf-8"), object_pairs_hook=pairs,
                           parse_constant=constant, parse_float=finite_float)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as error:
        raise BundleError(f"{context} is not UTF-8 JSON") from error
    if not isinstance(value, dict):
        raise BundleError(f"{context} must be an object")
    return value


def _regular_bytes(path: Path, *, limit: int) -> bytes:
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
        raise BundleError("payload input is not a bounded regular file")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags)
    try:
        actual = os.fstat(descriptor)
        if (not stat.S_ISREG(actual.st_mode) or actual.st_size > limit
                or (actual.st_dev, actual.st_ino) != (before.st_dev, before.st_ino)):
            raise BundleError("payload input changed identity")
        with os.fdopen(descriptor, "rb", closefd=False) as source:
            data = source.read(limit + 1)
        if len(data) > limit or len(data) != actual.st_size:
            raise BundleError("payload input exceeded or changed its byte budget")
        after = os.fstat(descriptor)
        if (after.st_size, after.st_mtime_ns) != (actual.st_size, actual.st_mtime_ns):
            raise BundleError("payload input changed while it was read")
        return data
    finally:
        os.close(descriptor)


def regular_bytes(path: Path, *, limit: int = MAX_FILE_BYTES) -> bytes:
    try:
        return _regular_bytes(path, limit=limit)
    except OSError as error:
        raise BundleError("payload input is missing, unreadable or linked") from error


def require_directory(path: Path) -> None:
    try:
        observed = path.lstat()
        junction_tag = getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", 0xA0000003)
        if (not stat.S_ISDIR(observed.st_mode)
                or getattr(observed, "st_reparse_tag", 0) == junction_tag):
            raise BundleError("payload directory must be an actual directory, not a link or junction")
    except OSError as error:
        raise BundleError("payload directory is missing or unreadable") from error


def directory_entries(path: Path) -> set[str]:
    require_directory(path)
    try:
        return {child.name for child in path.iterdir()}
    except OSError as error:
        raise BundleError("payload directory is unreadable") from error


def normalize_selection(value: Any, *, candidate: bool = False) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) not in (
        {"tag", "tag_object_sha", "commit_sha", "version"},
        {"tag", "tag_object_sha", "commit_sha", "version", "main_sha"},
    ):
        raise BundleError("selection must be the existing admitted four-key identity")
    result = {key: value[key] for key in ("tag", "tag_object_sha", "commit_sha", "version")}
    if not isinstance(result["version"], str) or SEMVER.fullmatch(result["version"]) is None:
        raise BundleError("selection version must be plain semantic versioning")
    if not isinstance(result["commit_sha"], str) or OBJECT_ID.fullmatch(result["commit_sha"]) is None:
        raise BundleError("selection source must be a full lowercase Git object ID")
    if "main_sha" in value and (
        not isinstance(value["main_sha"], str) or OBJECT_ID.fullmatch(value["main_sha"]) is None
    ):
        raise BundleError("observed main must be a full Git object ID")
    if candidate:
        if result["tag"] is not None or result["tag_object_sha"] is not None:
            raise BundleError("candidate selection must not impersonate an admitted release tag")
    elif (
        result["tag"] != "v" + result["version"]
        or not isinstance(result["tag_object_sha"], str)
        or OBJECT_ID.fullmatch(result["tag_object_sha"]) is None
    ):
        raise BundleError("release selection requires the exact tag and full annotated-tag object")
    return result


def validate_context(root: Path, selection: dict[str, Any]) -> None:
    try:
        # Reuse the package helper's existing paired-version and clean tracked
        # HEAD check; this local binding is not remote tag authentication.
        archive_lib.source_identity(root, selection["commit_sha"], selection["version"])
    except (ValueError, RuntimeError) as error:
        raise BundleError("selected source/version does not match the clean tracked checkout") from error


def selected_targets(
    root: Path, rust_targets: list[str] | None = None, *, candidate: bool = False
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    config = load_targets(root)
    primary = [target["rustTarget"] for target in config["targets"] if target["cohort"] == "primary"]
    chosen = primary if rust_targets is None else rust_targets
    if (not isinstance(chosen, list) or not chosen
            or any(not isinstance(name, str) for name in chosen)
            or len(set(chosen)) != len(chosen)):
        raise BundleError("expected target selection must be explicit, nonempty and unique")
    for name in chosen:
        get_target(root, name)
    if not candidate and set(chosen) != set(primary):
        raise BundleError("release payload must contain exactly the four primary targets")
    return config, [target for target in config["targets"] if target["rustTarget"] in chosen]


def _filename(name: Any) -> str:
    if not isinstance(name, str) or not name or any(
        part in name for part in ("/", "\\", ":", "\x00", "\r", "\n")
    ) or name in {".", ".."} or name.startswith(".") or len(name.encode("utf-8")) > 240:
        raise BundleError("payload names must be safe flat filenames")
    return name


def _digest(value: Any, context: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
        raise BundleError(f"{context} must be a lowercase SHA-256")
    return value


def _metadata(value: Any, data: bytes, context: str, *, extra: set[str] | None = None) -> None:
    fields = {"bytes", "sha256"} | (extra or set())
    require_keys(value, fields, context)
    if type(value["bytes"]) is not int or value["bytes"] < 0:
        raise BundleError(f"{context} has an invalid byte count")
    _digest(value["sha256"], context)
    if {"bytes": value["bytes"], "sha256": value["sha256"]} != fingerprint(data):
        raise BundleError(f"{context} bytes or SHA-256 disagree")


def _member_bytes(archive: bytes, target: dict[str, Any], member: str) -> bytes:
    # The complete archive has already passed the fixed inventory/hash/type
    # verifier. Read one known member in memory; never extract general paths.
    if target["archiveFormat"] == "zip":
        with zipfile.ZipFile(io.BytesIO(archive)) as source:
            return source.read(member)
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as source:
        file = source.extractfile(member)
        if file is None:
            raise BundleError("required regular archive member is absent")
        return file.read()


def _validate_inventory(data: bytes, target: dict[str, Any], selection: dict[str, Any]) -> None:
    inventory = require_keys(parse_json(data, "target license inventory"), {
        "schema", "releaseVersion", "sourceCommit", "rustTarget",
        "scope", "packages", "missingLicenseDeclarations",
    }, "target license inventory")
    if (
        inventory["schema"] != "identity.target-license-inventory/v1"
        or inventory["releaseVersion"] != selection["version"]
        or inventory["sourceCommit"] != selection["commit_sha"]
        or inventory["rustTarget"] != target["rustTarget"]
        or inventory["scope"] != "cargo-metadata-normal-build-closure"
        or inventory["missingLicenseDeclarations"] != []
        or not isinstance(inventory["packages"], list)
        or not inventory["packages"]
    ):
        raise BundleError("target license inventory binding or scope does not match")
    identities = set()
    for package in inventory["packages"]:
        require_keys(package, {"name", "version", "source", "license"}, "license package")
        if any(not isinstance(package[key], str) or not package[key].strip() for key in package):
            raise BundleError("license package fields must be nonempty strings")
        try:
            validate_target_package_source(package["source"])
        except RuntimeError as error:
            raise BundleError("target inventory has an unsupported or private package source") from error
        tokens = re.findall(r"[A-Za-z0-9.+:-]+", package["license"])
        if any(token.upper() in {"NONE", "NOASSERTION", "UNKNOWN"}
               or token.startswith(("LicenseRef-", "DocumentRef-")) for token in tokens):
            raise BundleError("target inventory cannot hide a missing or unresolved license declaration")
        identity = (package["name"], package["version"], package["source"])
        if identity in identities:
            raise BundleError("target inventory contains duplicate package identities")
        identities.add(identity)


def _validate_spdx(data: bytes) -> None:
    document = parse_json(data, "SPDX source/build scan")
    if (
        document.get("spdxVersion") not in {"SPDX-2.2", "SPDX-2.3"}
        or document.get("SPDXID") != "SPDXRef-DOCUMENT"
        or document.get("dataLicense") != "CC0-1.0"
        or not isinstance(document.get("documentNamespace"), str)
        or not document["documentNamespace"].strip()
        or not isinstance(document.get("name"), str)
        or not document["name"].strip()
    ):
        raise BundleError("provided source/build scan is not a supported SPDX JSON document")


def validate_package_payload(
    raw_receipt: bytes, archive: bytes, target: dict[str, Any],
    selection: dict[str, Any], source_license: bytes, *, candidate: bool,
) -> dict[str, Any]:
    """Verify selected package bytes without Git, Cargo or a source checkout.

    Callers supply their trusted target/selection/license boundary. This verifies
    integrity and binding; it does not authenticate a remote publisher.
    """
    receipt = require_keys(parse_json(raw_receipt, "target package receipt"), PACKAGE_KEYS, "target package receipt")
    expected_selection = None if candidate else selection
    if (
        receipt["schema"] != PACKAGE_SCHEMA
        or receipt["releaseVersion"] != selection["version"]
        or receipt["sourceCommit"] != selection["commit_sha"]
        or receipt["rustTarget"] != target["rustTarget"]
        or receipt["targetId"] != target["id"]
        or receipt["selection"] != expected_selection
        or json_bytes(receipt["runtime"]) != json_bytes(target["runtime"])
        or receipt["sbomScope"] != "provided-source-build-scan"
        or receipt["claims"] != PACKAGE_CLAIMS
    ):
        raise BundleError("target package identity/runtime/evidence claims do not match")
    name = artifact_filename(target, selection["version"])
    _metadata(receipt["archive"], archive, "target archive", extra={"filename", "format"})
    if receipt["archive"]["filename"] != name or receipt["archive"]["format"] != target["archiveFormat"]:
        raise BundleError("target archive filename or format does not match")
    member_names = {target["binaryName"], "LICENSE", "LICENSE_INVENTORY.json", "SBOM.spdx.json", "README.txt"}
    if not isinstance(receipt["members"], dict) or set(receipt["members"]) != member_names:
        raise BundleError("archive receipt must name exactly the five declared members")
    for member, metadata in receipt["members"].items():
        require_keys(metadata, {"bytes", "sha256", "mode"}, "archive member")
        if (
            type(metadata["bytes"]) is not int or metadata["bytes"] < 0
            or type(metadata["mode"]) is not int
            or metadata["mode"] != (0o755 if member == target["binaryName"] else 0o644)
        ):
            raise BundleError("archive member size/mode is invalid")
        _digest(metadata["sha256"], "archive member")
    archive_lib.verify_archive(archive, target, receipt["members"])
    if not isinstance(source_license, bytes) or not source_license.strip() or _member_bytes(archive, target, "LICENSE") != source_license:
        raise BundleError("archive license differs from the selected source license")
    if _member_bytes(archive, target, "README.txt") != archive_lib.runtime_readme(target, selection["version"], selection["commit_sha"]):
        raise BundleError("archive runtime guidance differs from the selected source contract")
    binary = _member_bytes(archive, target, target["binaryName"])
    _metadata(receipt["binary"], binary, "binary", extra={"filename", "format", "architecture"})
    if receipt["binary"]["filename"] != target["binaryName"]:
        raise BundleError("binary filename does not match target")
    inspected = archive_lib.inspect_executable(binary, target)
    if any(receipt["binary"][key] != inspected[key] for key in ("format", "architecture")):
        raise BundleError("binary inspection disagrees with target receipt")
    _validate_inventory(_member_bytes(archive, target, "LICENSE_INVENTORY.json"), target, selection)
    _validate_spdx(_member_bytes(archive, target, "SBOM.spdx.json"))
    return receipt



def validate_package(
    root: Path, raw_receipt: bytes, archive: bytes, target: dict[str, Any],
    selection: dict[str, Any], *, candidate: bool,
) -> dict[str, Any]:
    """Retain the producer's source-license boundary and existing call API."""
    return validate_package_payload(
        raw_receipt, archive, target, selection, regular_bytes(root / "LICENSE"),
        candidate=candidate,
    )


def validate_smoke(
    data: bytes, receipt: dict[str, Any], target: dict[str, Any], selection: dict[str, Any],
    *, candidate: bool,
) -> dict[str, Any]:
    smoke = require_keys(parse_json(data, "local archive smoke"), {
        "schema", "releaseVersion", "sourceCommit", "rustTarget", "targetId", "selection",
        "archiveSha256", "binarySha256", "status", "executionKind", "host",
        "commands", "generation", "preservation", "claims",
    }, "local archive smoke")
    if (
        smoke["schema"] != SMOKE_SCHEMA
        or smoke["releaseVersion"] != selection["version"]
        or smoke["sourceCommit"] != selection["commit_sha"]
        or smoke["rustTarget"] != target["rustTarget"]
        or smoke["targetId"] != target["id"]
        or smoke["selection"] != (None if candidate else selection)
        or smoke["archiveSha256"] != receipt["archive"]["sha256"]
        or smoke["binarySha256"] != receipt["binary"]["sha256"]
        or smoke["status"] != "passed"
        or smoke["executionKind"] != "host-matching-local-archive"
        or smoke["claims"] != SMOKE_CLAIMS
        or not isinstance(smoke["preservation"], dict)
        or set(smoke["preservation"]) != {"archiveUnchanged", "binaryUnchanged", "fixtureUnchanged"}
        or any(value is not True for value in smoke["preservation"].values())
    ):
        raise BundleError("local archive smoke identity or claims do not match")
    host = require_keys(smoke["host"], {
        "system", "processArchitecture", "hostArchitecture", "architectureSources", "translation", "physicalHardwareAttested"
    }, "local archive smoke host")
    system = target["os"]
    if (
        host["system"] != system or host["processArchitecture"] != target["architecture"]
        or host["hostArchitecture"] != target["architecture"]
        or host["physicalHardwareAttested"] is not False
    ):
        raise BundleError("local archive smoke does not match the expected host observations")
    sources = {
        "linux": {"process": "linux-proc-self-exe-elf64", "host": "linux-uname"},
        "macos": {"process": "macos-platform-machine", "host": "macos-sysctl-hw-optional-arm64"},
        "windows": {"process": "windows-iswow64process2-process", "host": "windows-iswow64process2-native"},
    }[target["os"]]
    allowed_sources = [sources]
    if system == "macos" and target["architecture"] == "x86_64":
        allowed_sources.append({**sources, "host": "macos-sysctl-intel-vendor-cputype"})
    if host["architectureSources"] not in allowed_sources:
        raise BundleError("local archive smoke architecture observation sources do not match")
    translation = require_keys(host["translation"], {"status", "mechanism"}, "host translation observation")
    mechanism = {"linux": "linux-kernel-process", "macos": "macos-sysctl", "windows": "windows-iswow64process2"}[target["os"]]
    if translation != {"status": "not-detected", "mechanism": mechanism}:
        raise BundleError("local archive smoke translation is not an accepted observation")
    # Exact command vocabulary is fixed by qualify_release_archive.py.
    command_names = ["version", "help", "generate-one", "verify-one", "generate-two", "verify-two"]
    if not isinstance(smoke["commands"], list) or len(smoke["commands"]) != len(command_names):
        raise BundleError("local archive smoke must retain all six actual commands")
    for command, name in zip(smoke["commands"], command_names):
        require_keys(command, {"name", "exitCode", "stdoutSha256", "stderrSha256"}, "smoke command")
        if command["name"] != name or type(command["exitCode"]) is not int or command["exitCode"] != 0:
            raise BundleError("local archive smoke contains an unsuccessful or unknown command")
        _digest(command["stdoutSha256"], "smoke command output")
        _digest(command["stderrSha256"], "smoke command output")
    generation = require_keys(smoke["generation"], {"first", "second", "equal"}, "smoke generation")
    first, second = generation["first"], generation["second"]
    for item in (first, second):
        require_keys(item, {"sha256", "fileCount"}, "generated output inventory")
        _digest(item["sha256"], "generated output inventory")
        if type(item["fileCount"]) is not int or item["fileCount"] <= 0:
            raise BundleError("generated output inventory must have a positive file count")
    if first != second or generation["equal"] is not True:
        raise BundleError("local archive smoke generations do not agree")
    return smoke


def _target_summary(
    target: dict[str, Any], receipt: dict[str, Any] | None,
    smoke: dict[str, Any] | None, archive_name: str | None, receipt_name: str | None,
    smoke_name: str | None,
) -> dict[str, Any]:
    prepared = receipt is not None
    return {
        "targetId": target["id"], "rustTarget": target["rustTarget"],
        "os": target["os"], "architecture": target["architecture"], "abi": target["abi"],
        "cohort": target["cohort"], "runtime": target["runtime"],
        "archiveFile": archive_name, "receiptFile": receipt_name, "localArchiveSmokeFile": smoke_name,
        "binary": receipt["binary"] if receipt else None,
        "evidence": {
            "archivePrepared": "passed" if prepared else "planned",
            "formatAndArchitecture": "passed" if prepared else "not-run",
            "localArchiveExecution": "passed" if smoke else "not-run",
            "nativePlatformQualification": "not-run",
            "downloadedInstall": "not-run", "upgradeRollback": "not-run", "publication": "not-run",
        },
        "availability": "not-published", "supported": False,
    }


def matrix_markdown(selection: dict[str, Any], candidate: bool, rows: list[dict[str, Any]]) -> bytes:
    lines = [
        "# Identity artifact preparation and compatibility",
        "",
        "Candidate preparation." if candidate else "Selected release preparation; publication is not established.",
        f"Version: {selection['version']}. Source: {selection['commit_sha']}.",
        "",
        "| Rust target | Archive | Format / CPU | Local archive smoke | Downloaded install | Upgrade / rollback | Publication | Supported |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        evidence = row["evidence"]
        lines.append(
            f"| {row['rustTarget']} | {evidence['archivePrepared']} | {evidence['formatAndArchitecture']} | "
            f"{evidence['localArchiveExecution']} | not-run | not-run | not-run | no |"
        )
    lines += [
        "",
        "Prepared archive and matching-host execution evidence are separate from complete native-platform,",
        "minimum-OS/libc, published-download, install, upgrade and rollback qualification.",
        "Every row remains unsupported here. Unknown runtime minima stay unknown.",
        "The source/build-scan SPDX and normal/build Cargo closure inventory have distinct scopes.",
        "",
    ]
    return "\n".join(lines).encode("utf-8")


def _build_outputs(
    root: Path, selection: dict[str, Any], config: dict[str, Any],
    targets: list[dict[str, Any]], payloads: dict[str, tuple[bytes, bytes, bytes | None]],
    *, candidate: bool,
) -> dict[str, bytes]:
    if sum(len(blob) for package in payloads.values() for blob in package if blob is not None) > MAX_TOTAL_BYTES:
        raise BundleError("selected payload exceeds the aggregate byte budget")
    outputs: dict[str, bytes] = {}
    summaries = []
    by_target = {target["rustTarget"]: target for target in targets}
    for target in config["targets"]:
        if target["rustTarget"] not in by_target:
            summaries.append(_target_summary(target, None, None, None, None, None))
            continue
        archive, raw_receipt, raw_smoke = payloads[target["rustTarget"]]
        receipt = validate_package(root, raw_receipt, archive, target, selection, candidate=candidate)
        smoke = validate_smoke(raw_smoke, receipt, target, selection, candidate=candidate) if raw_smoke is not None else None
        archive_name = artifact_filename(target, selection["version"])
        stem = f"identity-{selection['version']}-{target['id']}"
        receipt_name = stem + ".receipt.json"
        smoke_name = stem + ".local-archive-smoke.json" if raw_smoke is not None else None
        for name, data in ((archive_name, archive), (receipt_name, raw_receipt)):
            _filename(name)
            if name in outputs:
                raise BundleError("selected target outputs have duplicate names")
            outputs[name] = data
        if smoke_name:
            _filename(smoke_name)
            outputs[smoke_name] = raw_smoke
        summaries.append(_target_summary(target, receipt, smoke, archive_name, receipt_name, smoke_name))
    outputs[MATRIX] = matrix_markdown(selection, candidate, summaries)
    manifest = {
        "schema": SCHEMA, "mode": "candidate" if candidate else "release",
        "selection": selection,
        "targetConfigSha256": hashlib.sha256(regular_bytes(root / "release" / "targets.json", limit=MAX_JSON_BYTES)).hexdigest(),
        "expectedTargets": [target["rustTarget"] for target in targets],
        "files": {name: fingerprint(data) for name, data in sorted(outputs.items())},
        "targets": summaries,
    }
    outputs[MANIFEST] = json_bytes(manifest)
    outputs[CHECKSUMS] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(outputs.items())
    ).encode("ascii")
    return outputs


def assemble_bundle(
    root: Path, selection_value: dict[str, Any], inputs: Path, output: Path, *,
    candidate: bool = False, rust_targets: list[str] | None = None,
) -> dict[str, Any]:
    selection = normalize_selection(selection_value, candidate=candidate)
    validate_context(root, selection)
    config, targets = selected_targets(root, rust_targets, candidate=candidate)
    if directory_entries(inputs) != {target["id"] for target in targets}:
        raise BundleError("input directories must match the complete explicit target set")
    payloads = {}
    payload_bytes = 0
    for target in targets:
        directory = inputs / target["id"]
        archive_name = artifact_filename(target, selection["version"])
        expected = {archive_name, "target-receipt.json"}
        actual = directory_entries(directory)
        if actual not in (expected, expected | {"local-archive-smoke.json"}):
            raise BundleError("target input has missing or unexpected files")
        payloads[target["rustTarget"]] = (
            regular_bytes(directory / archive_name),
            regular_bytes(directory / "target-receipt.json", limit=MAX_JSON_BYTES),
            regular_bytes(directory / "local-archive-smoke.json", limit=MAX_JSON_BYTES)
            if "local-archive-smoke.json" in actual else None,
        )
        payload_bytes += sum(len(blob) for blob in payloads[target["rustTarget"]] if blob is not None)
        if payload_bytes > MAX_TOTAL_BYTES:
            raise BundleError("selected payload exceeds the aggregate byte budget")
    outputs = _build_outputs(root, selection, config, targets, payloads, candidate=candidate)
    validate_context(root, selection)
    if os.path.lexists(output):
        raise BundleError("bundle output must be new")
    require_directory(output.parent)
    output.mkdir(mode=0o700)
    try:
        for name, data in outputs.items():
            with (output / name).open("xb") as destination:
                destination.write(data)
        verify_bundle(root, selection_value, output, candidate=candidate, rust_targets=rust_targets)
    except BaseException:
        shutil.rmtree(output)
        raise
    return parse_json(outputs[MANIFEST], "generated manifest")


def verify_bundle(
    root: Path, selection_value: dict[str, Any], bundle: Path, *,
    candidate: bool = False, rust_targets: list[str] | None = None,
) -> list[Path]:
    selection = normalize_selection(selection_value, candidate=candidate)
    validate_context(root, selection)
    config, targets = selected_targets(root, rust_targets, candidate=candidate)
    actual_names = directory_entries(bundle)
    for name in actual_names:
        _filename(name)
    payloads = {}
    payload_bytes = 0
    for target in targets:
        archive_name = artifact_filename(target, selection["version"])
        stem = f"identity-{selection['version']}-{target['id']}"
        smoke_name = stem + ".local-archive-smoke.json"
        payloads[target["rustTarget"]] = (
            regular_bytes(bundle / archive_name),
            regular_bytes(bundle / (stem + ".receipt.json"), limit=MAX_JSON_BYTES),
            regular_bytes(bundle / smoke_name, limit=MAX_JSON_BYTES) if smoke_name in actual_names else None,
        )
        payload_bytes += sum(len(blob) for blob in payloads[target["rustTarget"]] if blob is not None)
        if payload_bytes > MAX_TOTAL_BYTES:
            raise BundleError("selected payload exceeds the aggregate byte budget")
    expected = _build_outputs(root, selection, config, targets, payloads, candidate=candidate)
    if actual_names != set(expected):
        raise BundleError("bundle has missing or unexpected files")
    for name, expected_data in expected.items():
        if regular_bytes(bundle / name) != expected_data:
            raise BundleError("bundle metadata, evidence, checksum or bytes disagree")
    validate_context(root, selection)
    return [(bundle / name).absolute() for name in sorted(expected)]


def _write_asset_list(paths: list[Path], destination: Path, bundle: Path) -> None:
    bundle_real = bundle.resolve()
    destination_parent = destination.parent.resolve()
    if destination_parent == bundle_real or bundle_real in destination_parent.parents:
        raise BundleError("private asset list must be outside the public bundle")
    if os.path.lexists(destination):
        raise BundleError("asset list destination must be new")
    data = b"".join(os.fsencode(str(path)) + b"\x00" for path in paths)
    descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "wb", closefd=False) as output:
            output.write(data)
    finally:
        os.close(descriptor)


def export_asset_list(
    root: Path, selection: dict[str, Any], bundle: Path, destination: Path,
) -> list[Path]:
    """Verify a complete release-mode payload before exporting publication argv."""
    paths = verify_bundle(root, selection, bundle, candidate=False)
    manifest = parse_json(regular_bytes(bundle / MANIFEST, limit=MAX_JSON_BYTES), "verified manifest")
    required = set(manifest["expectedTargets"])
    observed = {row["rustTarget"] for row in manifest["targets"]
                if row["evidence"]["localArchiveExecution"] == "passed"}
    if observed != required:
        raise BundleError("publication asset arguments require all selected local archive smoke records")
    _write_asset_list(paths, destination, bundle)
    return paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="operation", required=True)
    for operation in ("assemble", "verify"):
        command = subparsers.add_parser(operation)
        command.add_argument("--repository-root", type=Path, default=Path("."))
        command.add_argument("--selection", type=Path, required=True)
        command.add_argument("--candidate", action="store_true")
        command.add_argument("--target", action="append", dest="rust_targets")
        if operation == "assemble":
            command.add_argument("--inputs", type=Path, required=True)
            command.add_argument("--output", type=Path, required=True)
        else:
            command.add_argument("--bundle", type=Path, required=True)
            command.add_argument("--asset-list", type=Path)
    arguments = parser.parse_args(argv)
    selection = parse_json(regular_bytes(arguments.selection, limit=MAX_JSON_BYTES), "selection")
    if arguments.operation == "assemble":
        assemble_bundle(
            arguments.repository_root, selection, arguments.inputs, arguments.output,
            candidate=arguments.candidate, rust_targets=arguments.rust_targets,
        )
        print("release bundle assembled; compatibility and publication remain separately scoped")
    else:
        if arguments.candidate and arguments.asset_list:
            raise BundleError("candidate preparation cannot emit publication asset arguments")
        assets = verify_bundle(
            arguments.repository_root, selection, arguments.bundle,
            candidate=arguments.candidate, rust_targets=arguments.rust_targets,
        )
        if arguments.asset_list:
            # The high-level exporter deliberately re-verifies release mode;
            # candidate or partial-target payloads cannot bypass this boundary.
            export_asset_list(arguments.repository_root, selection, arguments.bundle, arguments.asset_list)
        print(f"release bundle verified: {len(assets)} closed assets")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (BundleError, ValueError, RuntimeError, OSError, KeyError) as error:
        print(f"release bundle refused: {error}", file=sys.stderr)
        raise SystemExit(1) from error
