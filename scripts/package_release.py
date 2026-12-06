#!/usr/bin/env python3
# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Build and verify bounded deterministic Identity target archives.

This packages trusted caller-selected bytes. It does not authenticate a build,
select a release, establish ABI/minimum-OS support or execute a foreign binary.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import math
import os
import re
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import zipfile
import zlib

try:
    from scripts.release_targets import artifact_filename, get_target
    from scripts.verify_release import SEMVER, package_version, renderer_version
except ModuleNotFoundError:
    from release_targets import artifact_filename, get_target
    from verify_release import SEMVER, package_version, renderer_version

SCHEMA = "identity.target-package/v1"
# Receipt field shape only; actual remote tag admission stays in verify_release_admission.
OBJECT_ID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
MAX_BINARY = 256 * 1024 * 1024
MAX_METADATA = 16 * 1024 * 1024
MAX_JSON_DEPTH = 64
MAX_EXPANDED = MAX_BINARY + MAX_METADATA * 2 + 1024 * 1024
MAX_ARCHIVE = MAX_EXPANDED + 1024 * 1024
RECEIPT_NAME = "target-receipt.json"
SMOKE_NAME = "local-archive-smoke.json"
GZIP_HEADER = bytes.fromhex("1f8b08000000000002ff")  # no flags/name, mtime0, level9 XFL2, OS255
SELECTION_KEYS = ("tag", "tag_object_sha", "commit_sha", "version")
CLAIMS = {
    "formatAndArchitecture": "passed",
    "nativeExecution": "not-run",
    "downloadedInstall": "not-run",
    "published": "not-run",
}


class PackageError(RuntimeError):
    """A declared package boundary was not satisfied."""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise PackageError("JSON object contains a duplicate key")
        result[key] = value
    return result


def _invalid_constant(value):
    raise PackageError("JSON numbers must be finite")


def _finite_float(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise PackageError("JSON numbers must be finite")
    return number


def _check_json_depth(text: str) -> None:
    # Bound nesting before the platform decoder allocates a deeply nested tree.
    # Do not depend on CPython's version-specific recursion behavior.
    depth = 0
    quoted = False
    escaped = False
    for character in text:
        if quoted:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                quoted = False
        elif character == '"':
            quoted = True
        elif character in "{[":
            depth += 1
            if depth > MAX_JSON_DEPTH:
                raise PackageError("metadata exceeds the JSON nesting budget")
        elif character in "}]":
            depth -= 1


def parse_json(data: bytes) -> dict:
    if len(data) > MAX_METADATA:
        raise PackageError("metadata exceeds the JSON byte budget")
    try:
        text = data.decode("utf-8")
        _check_json_depth(text)
        result = json.loads(text, object_pairs_hook=_pairs, parse_constant=_invalid_constant,
                            parse_float=_finite_float)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as error:
        raise PackageError("metadata must be UTF-8 JSON") from error
    if not isinstance(result, dict):
        raise PackageError("metadata must be a JSON object")
    return result


def regular_bytes(path: Path, maximum: int = MAX_METADATA) -> bytes:
    """Read one regular leaf, rejecting links/reparse leaves and bounded changes.

    The explicit parent is resolved once (normal system aliases such as macOS
    /var are allowed); this is not an adversarial concurrent-filesystem sandbox.
    """
    path = Path(path)
    if ".." in path.parts:
        raise PackageError("input path must not contain parent traversal")
    try:
        path = path.parent.resolve(strict=True) / path.name
        before = path.lstat()
        if stat.S_ISLNK(before.st_mode) or getattr(path, "is_junction", lambda: False)():
            raise PackageError("input must not be a symbolic link or junction")
        if not stat.S_ISREG(before.st_mode) or before.st_size > maximum:
            raise PackageError("input must be a bounded regular file")
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        descriptor = os.open(path, flags)
        with os.fdopen(descriptor, "rb") as source:
            opened = os.fstat(source.fileno())
            if (opened.st_dev, opened.st_ino, opened.st_size) != (before.st_dev, before.st_ino, before.st_size):
                raise PackageError("input changed while opening")
            data = source.read(maximum + 1)
            after = os.fstat(source.fileno())
        if len(data) != before.st_size or len(data) > maximum:
            raise PackageError("input changed size or exceeded its bound")
        if (after.st_size, after.st_mtime_ns) != (opened.st_size, opened.st_mtime_ns):
            raise PackageError("input changed while reading")
        return data
    except PackageError:
        raise
    except OSError as error:
        raise PackageError("input is unavailable or not a regular readable file") from error


def source_identity(root: Path, expected_commit: str, version: str) -> None:
    if not isinstance(expected_commit, str) or OBJECT_ID.fullmatch(expected_commit) is None:
        raise PackageError("source commit must be a full lowercase Git object ID")
    if not isinstance(version, str) or SEMVER.fullmatch(version) is None:
        raise PackageError("version must be a plain semantic version")
    if package_version(root) != version or renderer_version(root) != version:
        raise PackageError("selected version must match Cargo and renderer versions")
    for args in (["rev-parse", "HEAD"], ["diff", "--quiet", "HEAD", "--"]):
        completed = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, text=True,
            check=False, timeout=60,
            env={**os.environ, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0"},
        )
        if completed.returncode:
            raise PackageError("source selection requires unchanged tracked HEAD")
        if args[0] == "rev-parse" and completed.stdout.strip() != expected_commit:
            raise PackageError("checkout HEAD does not match source selection")


def selection_identity(selection: dict | None, source_commit: str, version: str) -> dict | None:
    if selection is None:
        return None
    if not isinstance(selection, dict) or not set(SELECTION_KEYS).issubset(selection):
        raise PackageError("selection is missing release identity fields")
    if set(selection) - {*SELECTION_KEYS, "main_sha"}:
        raise PackageError("selection contains unknown fields")
    expected = {"tag": "v" + version, "commit_sha": source_commit, "version": version}
    if any(selection.get(key) != value for key, value in expected.items()):
        raise PackageError("selection tag/source/version does not match package")
    if not isinstance(selection.get("tag_object_sha"), str) or OBJECT_ID.fullmatch(selection["tag_object_sha"]) is None:
        raise PackageError("selection tag object must be a full lowercase Git object ID")
    if "main_sha" in selection and (not isinstance(selection["main_sha"], str) or OBJECT_ID.fullmatch(selection["main_sha"]) is None):
        raise PackageError("selection main observation must be a full lowercase Git object ID")
    return {key: selection[key] for key in SELECTION_KEYS}


def inspect_executable(data: bytes, target: dict) -> dict[str, str]:
    architecture = target["architecture"]
    operating_system = target["os"]
    detected = None
    if data.startswith(b"\x7fELF"):
        if len(data) < 64 or data[4:7] != b"\x02\x01\x01":
            raise PackageError("ELF must be a complete little-endian 64-bit header")
        if int.from_bytes(data[16:18], "little") not in {2, 3}:
            raise PackageError("ELF must be an executable or PIE/shared image")
        machine = int.from_bytes(data[18:20], "little")
        detected = {"format": "elf64", "architecture": {62: "x86_64", 183: "aarch64"}.get(machine)}
        expected_os = "linux"
    elif data[:4] == b"\xcf\xfa\xed\xfe":
        if len(data) < 32 or int.from_bytes(data[12:16], "little") != 2:
            raise PackageError("Mach-O must have a complete 64-bit executable header")
        cpu = int.from_bytes(data[4:8], "little")
        detected = {"format": "mach-o64", "architecture": {0x01000007: "x86_64", 0x0100000C: "aarch64"}.get(cpu)}
        expected_os = "macos"
    elif data.startswith(b"MZ"):
        if len(data) < 64:
            raise PackageError("PE is missing its DOS header")
        offset = int.from_bytes(data[60:64], "little")
        if offset < 64 or offset + 26 > len(data) or data[offset:offset + 4] != b"PE\0\0":
            raise PackageError("PE signature/header is missing or outside input")
        machine = int.from_bytes(data[offset + 4:offset + 6], "little")
        optional_size = int.from_bytes(data[offset + 20:offset + 22], "little")
        if optional_size < 2 or offset + 24 + optional_size > len(data) or data[offset + 24:offset + 26] != b"\x0b\x02":
            raise PackageError("PE must have a complete PE32+ optional header")
        detected = {"format": "pe32+", "architecture": {0x8664: "x86_64", 0xAA64: "aarch64"}.get(machine)}
        expected_os = "windows"
    else:
        raise PackageError("unsupported executable format (expected ELF64, thin Mach-O64 or PE32+)")
    if operating_system != expected_os or detected["architecture"] != architecture:
        raise PackageError("executable format/architecture does not match declared target")
    return detected


def runtime_readme(target: dict, version: str, source_commit: str) -> bytes:
    python = target["runtime"]["pythonMinimum"]
    local_command = ".\\identity.exe" if target["os"] == "windows" else "./identity"
    return (
        f"Identity {version}\n"
        f"Rust target: {target['rustTarget']}\n"
        f"Source commit: {source_commit}\n\n"
        "Extract this complete archive into a directory you own. From that directory,\n"
        f"run {local_command} --version and {local_command} --help. Add its directory\n"
        "to PATH if desired.\n"
        f"The executable is named {target['binaryName']}.\n"
        "Compare the archive checksum with the release's SHA256SUMS before use.\n\n"
        f"Python {python}+ is required for v1 initialization and source preflight.\n"
        "Python is not bundled. IDENTITY_PYTHON can name a trusted interpreter.\n"
        "Other CLI commands may have different runtime requirements; see --help.\n"
        "Retain the previous executable and consumer outputs when rehearsing an\n"
        "upgrade or rollback; this archive performs no system installation.\n\n"
        "LICENSE is this project's license. LICENSE_INVENTORY.json records the\n"
        "declared resolved target build-graph licenses. SBOM.spdx.json is the\n"
        "provided source/build scan, not proof of exact linked runtime contents.\n\n"
        "Packaging inspects executable format/CPU. Minimum OS/libc, native support,\n"
        "downloaded installation, upgrade and publication require separate release\n"
        "evidence. Consult the release compatibility manifest for those results.\n"
    ).encode("utf-8")


def _metadata_members(target: dict, version: str, source_commit: str, binary: bytes,
                      license_text: bytes, inventory: bytes, sbom: bytes) -> dict[str, bytes]:
    document = parse_json(inventory)
    if document.get("schema") != "identity.target-license-inventory/v1":
        raise PackageError("target package requires the explicit target license inventory")
    if any(document.get(k) != value for k, value in {
        "releaseVersion": version, "sourceCommit": source_commit, "rustTarget": target["rustTarget"],
    }.items()):
        raise PackageError("license inventory source/version/target does not match package")
    if document.get("scope") != "cargo-metadata-normal-build-closure":
        raise PackageError("target license inventory has an unsupported scope")
    if document.get("missingLicenseDeclarations") != [] or not isinstance(document.get("packages"), list) or not document["packages"]:
        raise PackageError("target license inventory is empty or has missing licenses")
    for package in document["packages"]:
        if not isinstance(package, dict) or not isinstance(package.get("license"), str) or not package["license"].strip() or package["license"].strip() in {"NOASSERTION", "NONE"}:
            raise PackageError("target package has an undeclared license")
    spdx = parse_json(sbom)
    if spdx.get("spdxVersion") not in {"SPDX-2.2", "SPDX-2.3"} or spdx.get("SPDXID") != "SPDXRef-DOCUMENT":
        raise PackageError("SBOM must be an SPDX 2.2/2.3 document")
    if not isinstance(spdx.get("documentNamespace"), str) or not spdx["documentNamespace"]:
        raise PackageError("SPDX document namespace is missing")
    if not license_text.strip():
        raise PackageError("repository license text is missing")
    readme = runtime_readme(target, version, source_commit)
    return {target["binaryName"]: binary, "LICENSE": license_text,
            "LICENSE_INVENTORY.json": inventory, "SBOM.spdx.json": sbom, "README.txt": readme}


def member_inventory(members: dict[str, bytes], target: dict) -> dict:
    return {name: {"bytes": len(data), "sha256": sha256(data),
                   "mode": 0o755 if name == target["binaryName"] else 0o644}
            for name, data in sorted(members.items())}


def archive_bytes(members: dict[str, bytes], target: dict) -> bytes:
    expected_names = {target["binaryName"], "LICENSE", "LICENSE_INVENTORY.json", "SBOM.spdx.json", "README.txt"}
    if set(members) != expected_names or any(not isinstance(v, bytes) for v in members.values()):
        raise PackageError("archive members must be the exact five regular package files")
    inventory = member_inventory(members, target)
    output = io.BytesIO()
    if target["archiveFormat"] == "tar.gz":
        with gzip.GzipFile(fileobj=output, mode="wb", filename="", mtime=0, compresslevel=9) as compressed:
            with tarfile.open(fileobj=compressed, mode="w", format=tarfile.USTAR_FORMAT) as archive:
                for name, data in sorted(members.items()):
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    info.mode = inventory[name]["mode"]
                    info.uid = info.gid = info.mtime = 0
                    info.uname = info.gname = ""
                    archive.addfile(info, io.BytesIO(data))
    elif target["archiveFormat"] == "zip":
        with zipfile.ZipFile(output, mode="w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for name, data in sorted(members.items()):
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (stat.S_IFREG | inventory[name]["mode"]) << 16
                archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    else:
        raise PackageError("unsupported archive format")
    return output.getvalue()


def verified_members(data: bytes, target: dict, expected_members: dict) -> dict[str, bytes]:
    if not isinstance(data, bytes) or len(data) > MAX_ARCHIVE:
        raise PackageError("archive exceeds input bound")
    names = {target["binaryName"], "LICENSE", "LICENSE_INVENTORY.json", "SBOM.spdx.json", "README.txt"}
    if not isinstance(expected_members, dict) or set(expected_members) != names:
        raise PackageError("expected member inventory is not exact")
    for name, value in expected_members.items():
        if not isinstance(value, dict) or set(value) != {"bytes", "sha256", "mode"}:
            raise PackageError("member metadata fields are not exact")
        maximum = MAX_BINARY if name == target["binaryName"] else MAX_METADATA
        if type(value["bytes"]) is not int or not 0 <= value["bytes"] <= maximum:
            raise PackageError("member size is invalid")
        if not isinstance(value["sha256"], str) or len(value["sha256"]) != 64 or any(c not in "0123456789abcdef" for c in value["sha256"]):
            raise PackageError("member digest is invalid")
        mode = 0o755 if name == target["binaryName"] else 0o644
        if type(value["mode"]) is not int or value["mode"] != mode:
            raise PackageError("member mode is not the fixed package mode")
    if sum(value["bytes"] for value in expected_members.values()) > MAX_EXPANDED:
        raise PackageError("expected expanded inventory exceeds total bound")
    members = {}
    modes = {}
    try:
        if target["archiveFormat"] == "tar.gz":
            if not data.startswith(GZIP_HEADER):
                raise PackageError("gzip outer metadata differs from the fixed package profile")
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as compressed:
                expanded = compressed.read(MAX_EXPANDED + 1)
            if len(expanded) > MAX_EXPANDED:
                raise PackageError("expanded archive exceeds bound")
            with tarfile.open(fileobj=io.BytesIO(expanded), mode="r:") as archive:
                entries = archive.getmembers()
                if len(entries) != 5:
                    raise PackageError("archive inventory is not exact")
                for info in entries:
                    if info.name not in names or info.name in members or not info.isfile() or info.pax_headers or info.uid != 0 or info.gid != 0 or info.mtime != 0 or info.uname or info.gname or info.linkname:
                        raise PackageError("archive contains an unexpected, duplicate or nonregular member")
                    if info.size != expected_members[info.name]["bytes"]:
                        raise PackageError("archive member size disagrees with inventory")
                    source = archive.extractfile(info)
                    if source is None:
                        raise PackageError("archive member is unreadable")
                    members[info.name] = source.read(MAX_BINARY + 1)
                    modes[info.name] = info.mode
        elif target["archiveFormat"] == "zip":
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                if archive.comment:
                    raise PackageError("archive contains an undeclared ZIP comment")
                entries = archive.infolist()
                if len(entries) != 5:
                    raise PackageError("archive inventory is not exact")
                for info in entries:
                    mode = info.external_attr >> 16
                    if info.filename not in names or info.filename in members or info.is_dir() or not stat.S_ISREG(mode) or info.flag_bits & 1 or info.create_system != 3 or info.date_time != (1980, 1, 1, 0, 0, 0) or info.extra or info.comment:
                        raise PackageError("archive contains an unexpected, duplicate, linked or encrypted member")
                    if info.file_size != expected_members[info.filename]["bytes"]:
                        raise PackageError("archive member size disagrees with inventory")
                    with archive.open(info) as source:
                        members[info.filename] = source.read(MAX_BINARY + 1)
                    modes[info.filename] = stat.S_IMODE(mode)
        else:
            raise PackageError("unsupported archive format")
    except PackageError:
        raise
    except (OSError, EOFError, tarfile.TarError, zipfile.BadZipFile, zlib.error, RuntimeError) as error:
        raise PackageError("archive is malformed or unreadable") from error
    observed = member_inventory(members, target)
    if observed != expected_members or any(modes[name] != expected_members[name]["mode"] for name in names):
        raise PackageError("archive member bytes/modes do not match expected inventory")
    return members


def verify_archive(data: bytes, target: dict, expected_members: dict) -> dict:
    return member_inventory(verified_members(data, target, expected_members), target)


def package_release(repository_root: Path, binary: Path, rust_target: str, version: str,
                    source_commit: str, license_inventory: Path, sbom: Path,
                    output_directory: Path, selection: dict | None = None) -> dict:
    root = Path(repository_root).resolve(strict=True)
    target = get_target(root, rust_target)
    source_identity(root, source_commit, version)
    identity = selection_identity(selection, source_commit, version)
    executable = regular_bytes(binary, MAX_BINARY)
    inspection = inspect_executable(executable, target)
    inputs = {Path(binary): executable, Path(license_inventory): regular_bytes(license_inventory),
              Path(sbom): regular_bytes(sbom), root / "LICENSE": regular_bytes(root / "LICENSE")}
    members = _metadata_members(target, version, source_commit, executable,
                                inputs[root / "LICENSE"], inputs[Path(license_inventory)], inputs[Path(sbom)])
    expected = member_inventory(members, target)
    archive = archive_bytes(members, target)
    verify_archive(archive, target, expected)
    filename = artifact_filename(target, version)
    receipt = {
        "schema": SCHEMA, "releaseVersion": version, "sourceCommit": source_commit,
        "rustTarget": rust_target, "targetId": target["id"], "selection": identity,
        "archive": {"filename": filename, "format": target["archiveFormat"], "bytes": len(archive), "sha256": sha256(archive)},
        "binary": {"filename": target["binaryName"], **inspection, "bytes": len(executable), "sha256": sha256(executable)},
        "members": expected, "runtime": target["runtime"],
        "sbomScope": "provided-source-build-scan", "claims": dict(CLAIMS),
    }
    # Recheck caller-selected inputs before the only writes.
    for path, original in inputs.items():
        if regular_bytes(path, MAX_BINARY if path == Path(binary) else MAX_METADATA) != original:
            raise PackageError("input changed before output creation")
    # Source identity is part of the package tuple too. Recheck it after archive
    # construction, just as the selected binary and metadata bytes are rechecked.
    source_identity(root, source_commit, version)
    output = Path(output_directory)
    if ".." in output.parts:
        raise PackageError("output path must not contain parent traversal")
    output = output.parent.resolve(strict=True) / output.name
    try:
        output.mkdir(mode=0o700)  # Atomic no-clobber reservation; parent must already exist.
    except OSError as error:
        raise PackageError("output directory must be new under an existing parent") from error
    # A failed I/O operation may leave this owned partial directory. Never remove
    # or overwrite an existing caller path to recover automatically.
    with (output / filename).open("xb") as destination:
        destination.write(archive)
    with (output / RECEIPT_NAME).open("xb") as destination:
        destination.write(json_bytes(receipt))
    return receipt


def load_package(repository_root: Path, package_directory: Path, selection: dict | None = None) -> tuple[dict, dict, bytes, dict[str, bytes]]:
    root = Path(repository_root).resolve(strict=True)
    directory = Path(package_directory)
    if directory.is_symlink() or getattr(directory, "is_junction", lambda: False)() or not directory.is_dir():
        raise PackageError("package directory must be a regular directory")
    receipt = parse_json(regular_bytes(directory / RECEIPT_NAME))
    required = {"schema", "releaseVersion", "sourceCommit", "rustTarget", "targetId", "selection",
                "archive", "binary", "members", "runtime", "sbomScope", "claims"}
    if set(receipt) != required or receipt["schema"] != SCHEMA:
        raise PackageError("target receipt fields/schema are not exact")
    target = get_target(root, receipt["rustTarget"])
    version = receipt["releaseVersion"]
    source_commit = receipt["sourceCommit"]
    source_identity(root, source_commit, version)
    frozen = selection_identity(receipt["selection"], source_commit, version)
    if receipt["selection"] != frozen:
        raise PackageError("package selection must contain only the fixed release identity")
    if selection is not None and selection_identity(selection, source_commit, version) != frozen:
        raise PackageError("selected release identity differs from package receipt")
    if receipt["targetId"] != target["id"] or json_bytes(receipt["runtime"]) != json_bytes(target["runtime"]) or receipt["claims"] != CLAIMS or receipt["sbomScope"] != "provided-source-build-scan":
        raise PackageError("package receipt target/runtime/claim differs from declared package profile")
    metadata = receipt["archive"]
    filename = artifact_filename(target, version)
    if not isinstance(metadata, dict) or set(metadata) != {"filename", "format", "bytes", "sha256"} or metadata["filename"] != filename or metadata["format"] != target["archiveFormat"]:
        raise PackageError("archive identity is not exact")
    if type(metadata["bytes"]) is not int or not 0 <= metadata["bytes"] <= MAX_ARCHIVE:
        raise PackageError("archive length is invalid")
    actual_names = {path.name for path in directory.iterdir()}
    if actual_names not in ({filename, RECEIPT_NAME}, {filename, RECEIPT_NAME, SMOKE_NAME}):
        raise PackageError("package directory contains unexpected or missing files")
    archive = regular_bytes(directory / filename, MAX_ARCHIVE)
    if len(archive) != metadata["bytes"] or sha256(archive) != metadata["sha256"]:
        raise PackageError("archive length/hash differs from package receipt")
    members = verified_members(archive, target, receipt["members"])
    binary = members[target["binaryName"]]
    expected_binary = {"filename": target["binaryName"], **inspect_executable(binary, target),
                       "bytes": len(binary), "sha256": sha256(binary)}
    if json_bytes(receipt["binary"]) != json_bytes(expected_binary):
        raise PackageError("binary identity differs from package receipt")
    canonical = _metadata_members(target, version, source_commit, binary, regular_bytes(root / "LICENSE"),
                                  members["LICENSE_INVENTORY.json"], members["SBOM.spdx.json"])
    if members != canonical:
        raise PackageError("archive license/guidance does not match the selected repository/package profile")
    return target, receipt, archive, members


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path("."))
    parser.add_argument("--target", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--license-inventory", type=Path, required=True)
    parser.add_argument("--sbom", type=Path, required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    parser.add_argument("--selection", type=Path)
    args = parser.parse_args(argv)
    selection = parse_json(regular_bytes(args.selection)) if args.selection else None
    result = package_release(args.repository_root, args.binary, args.target, args.version, args.source_commit,
                             args.license_inventory, args.sbom, args.output_directory, selection)
    print(json.dumps({"status": "packaged", "target": result["rustTarget"],
                      "archive": result["archive"]["filename"], "sha256": result["archive"]["sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (PackageError, OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"release package failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
