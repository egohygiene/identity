#!/usr/bin/env python3
# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Install a pinned Identity release or a reviewed local source candidate.

This manager owns only its closed user prefix. It never installs a runtime,
edits a shell profile, publishes a release, or qualifies a platform.
"""
from __future__ import annotations

import sys
if sys.version_info < (3, 11):
    raise SystemExit("Identity installation requires Python 3.11+; select an existing trusted interpreter.")

import argparse
import hashlib
from contextlib import contextmanager
import io
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import stat
import subprocess
import tarfile
import tempfile
import tomllib
from urllib.parse import urlsplit
from urllib.request import urlopen
import uuid

if __package__:
    from . import package_release as package
    from . import release_bundle as bundle
    from .qualify_release_archive import architecture, host_observation
    from .release_targets import artifact_filename, get_target, load_targets
    from .verify_release import SEMVER, package_version, renderer_version
else:
    # -I excludes the script directory; restore only this trusted script's
    # own helper directory, never the consumer's working directory/PYTHONPATH.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import package_release as package
    import release_bundle as bundle
    from qualify_release_archive import architecture, host_observation
    from release_targets import artifact_filename, get_target, load_targets
    from verify_release import SEMVER, package_version, renderer_version

OWNER = {"schema": "identity.user-install/v1", "owner": "egohygiene/identity"}
RECEIPT_SCHEMA = "identity.installed-version/v1"
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
RELEASE_BASE = "https://github.com/egohygiene/identity/releases/download"
DIGEST = re.compile(r"[0-9a-f]{64}")
INSTALL_ID = re.compile(r"(?:source|release)-[0-9a-f]{64}")
FILE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,239}")
MAX_SOURCE = 64 * 1024 * 1024
MAX_SOURCE_EXPANDED = 128 * 1024 * 1024


class InstallError(RuntimeError):
    """A pinned input or owned-prefix boundary was not satisfied."""


def require_python() -> None:
    if sys.version_info < (3, 11):
        raise InstallError("Python 3.11+ is required; select an existing trusted interpreter explicitly")


def digest(value: object, label: str) -> str:
    if not isinstance(value, str) or DIGEST.fullmatch(value) is None:
        raise InstallError(label + " must be a full lowercase SHA-256")
    return value


def source_commit(value: object, label: str = "source commit") -> str:
    if not isinstance(value, str) or package.OBJECT_ID.fullmatch(value) is None:
        raise InstallError(label + " must be a full lowercase Git object ID")
    return value


def version_string(value: object) -> str:
    if not isinstance(value, str) or SEMVER.fullmatch(value) is None:
        raise InstallError("version must be a plain semantic version, without a leading v")
    return value


CONFIG_SCHEMA = "identity.install-config/v1"
MAX_CONFIG = 64 * 1024


def nonempty_environment(environment: dict[str, str], name: str) -> str | None:
    value = environment.get(name)
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise InstallError(name + " must be a string")
    return value


def xdg_base(environment: dict[str, str], name: str, fallback: Path) -> Path:
    value = nonempty_environment(environment, name)
    # XDG requires absolute values; relative values never depend on cwd.
    if value is not None and Path(value).is_absolute():
        return Path(value)
    return fallback


def configured_path(value: Path | str, base: Path, home: Path) -> Path:
    raw = os.fspath(value)
    if not isinstance(raw, str) or not raw.strip() or any(character in raw for character in "\0\r\n"):
        raise InstallError("installation paths must be nonempty single-line paths")
    if raw == "~":
        path = home
    elif raw.startswith("~/"):
        path = home / raw[2:]
    else:
        path = Path(raw).expanduser()
    return path if path.is_absolute() else base / path


def cli_path(value: str) -> Path:
    if not value.strip() or any(character in value for character in "\0\r\n"):
        raise argparse.ArgumentTypeError("path must be nonempty and single-line")
    return Path(value)


def read_install_config(path: Path) -> str:
    try:
        value = tomllib.loads(package.regular_bytes(path, MAX_CONFIG).decode("utf-8"))
    except (package.PackageError, OSError, UnicodeError, tomllib.TOMLDecodeError) as error:
        raise InstallError("selected installation config must be bounded regular UTF-8 TOML (links are refused)") from error
    if (set(value) != {"schema", "install"} or value.get("schema") != CONFIG_SCHEMA
            or not isinstance(value.get("install"), dict)
            or set(value["install"]) != {"prefix"}):
        raise InstallError("installation config requires only schema and [install].prefix")
    prefix = value["install"]["prefix"]
    if not isinstance(prefix, str) or not prefix.strip():
        raise InstallError("installation config prefix must be a nonempty string")
    return prefix


def default_prefix(environment: dict[str, str] | None = None, home: Path | None = None) -> Path:
    selected_environment = os.environ if environment is None else environment
    selected_home = Path.home() if home is None else Path(home)
    return xdg_base(selected_environment, "XDG_DATA_HOME", selected_home / ".local" / "share") / "identity"


def resolve_install_prefix(prefix: Path | None = None, config: Path | None = None, *,
                           environment: dict[str, str] | None = None,
                           cwd: Path | None = None, home: Path | None = None) -> Path:
    """Resolve one setting; never discover project/cwd config.

    Higher-priority prefixes short-circuit unused lower layers. Config cannot
    select executable code, source commits, versions, targets or publication.
    """
    selected_environment = os.environ if environment is None else environment
    working_directory = Path.cwd() if cwd is None else Path(cwd)
    selected_home = Path.home() if home is None else Path(home)
    if prefix is not None:
        return configured_path(prefix, working_directory, selected_home)
    environment_prefix = nonempty_environment(selected_environment, "IDENTITY_INSTALL_PREFIX")
    if environment_prefix is not None:
        return configured_path(environment_prefix, working_directory, selected_home)
    selected_config = config
    if selected_config is None:
        selected_config = nonempty_environment(selected_environment, "IDENTITY_INSTALL_CONFIG")
    if selected_config is not None:
        location = configured_path(selected_config, working_directory, selected_home)
        try:
            location = location.parent.resolve(strict=True) / location.name
        except OSError as error:
            raise InstallError("selected installation config directory is unavailable") from error
        return configured_path(read_install_config(location), location.parent, selected_home)
    location = xdg_base(selected_environment, "XDG_CONFIG_HOME", selected_home / ".config") / "identity" / "install.toml"
    if os.path.lexists(location):
        return configured_path(read_install_config(location), location.parent, selected_home)
    return default_prefix(selected_environment, selected_home)


def checked_path(value: Path) -> Path:
    path = Path(value).expanduser()
    if not path.name or path.name in {".", ".."}:
        raise InstallError("prefix must have a named installation leaf")
    # Resolve parents, not the leaf: links/unowned prefixes still fail ownership.
    return path.parent.resolve(strict=False) / path.name


def directory(path: Path) -> None:
    observed = path.lstat()
    if not stat.S_ISDIR(observed.st_mode) or getattr(path, "is_junction", lambda: False)():
        raise InstallError("owned directories must not be links or junctions")
    if hasattr(os, "geteuid") and observed.st_uid != os.geteuid():
        raise InstallError("installation paths must belong to the current user")
    if stat.S_IMODE(observed.st_mode) != 0o700:
        raise InstallError("installation directories must retain private owner-only 0700 permissions")


def exact_entries(path: Path, expected: set[str]) -> None:
    directory(path)
    if {child.name for child in path.iterdir()} != expected:
        raise InstallError("installation contains missing or unowned files; preserve and inspect it")


def read_json(path: Path) -> dict:
    return package.parse_json(package.regular_bytes(path))


def write_file(path: Path, data: bytes, mode: int = 0o600) -> None:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    with os.fdopen(descriptor, "wb") as destination:
        destination.write(data)
        os.fchmod(destination.fileno(), mode)


def symlink_target(path: Path, expected: str | None = None) -> str:
    if not stat.S_ISLNK(path.lstat().st_mode):
        raise InstallError("installation pointer was replaced or is not a symbolic link")
    actual = os.readlink(path)
    if expected is not None and actual != expected:
        raise InstallError("installation pointer was changed")
    return actual


def require_posix() -> None:
    if os.name != "posix":
        raise InstallError("this prefix manager currently supports macOS/Linux only; Windows lifecycle qualification is pending")


def selected_host(root: Path = REPOSITORY_ROOT) -> tuple[dict, dict]:
    require_posix()
    system = {"Darwin": "macos", "Linux": "linux"}.get(platform.system())
    cpu = architecture(platform.machine())
    if system == "macos":
        triple = cpu + "-apple-darwin"
    elif system == "linux":
        libc = platform.libc_ver()[0].lower()
        if libc not in {"glibc", "musl"}:
            raise InstallError("Linux libc could not be identified; no compatible archive is selected")
        triple = cpu + "-unknown-linux-" + ("gnu" if libc == "glibc" else "musl")
    else:
        raise InstallError("host operating system is absent from the reviewed target plan")
    target = get_target(root, triple)
    try:
        observation = host_observation(target)
    except package.PackageError as error:
        raise InstallError(str(error) + "; on Apple Silicon use a native Terminal and native Python, outside Rosetta") from error
    return target, observation


def checked_members(receipt: dict, path: Path) -> None:
    fields = {"schema", "kind", "version", "sourceCommit", "rustTarget", "binaryName",
              "previous", "provenance", "members"}
    if set(receipt) != fields or receipt["schema"] != RECEIPT_SCHEMA:
        raise InstallError("installed version receipt does not match this manager")
    if receipt["kind"] not in {"source", "release"}:
        raise InstallError("installed version kind is invalid")
    version_string(receipt["version"])
    source_commit(receipt["sourceCommit"])
    if receipt["binaryName"] != "identity":
        raise InstallError("POSIX installed binary name is invalid")
    if receipt["previous"] is not None and (not isinstance(receipt["previous"], str) or INSTALL_ID.fullmatch(receipt["previous"]) is None):
        raise InstallError("previous installation identity is invalid")
    members = receipt["members"]
    expected = {"identity", "LICENSE"} if receipt["kind"] == "source" else {
        "identity", "LICENSE", "LICENSE_INVENTORY.json", "SBOM.spdx.json", "README.txt"}
    if not isinstance(members, dict) or set(members) != expected:
        raise InstallError("installed member inventory is not exact")
    exact_entries(path, expected | {"install-receipt.json"})
    for name, metadata in members.items():
        if not isinstance(metadata, dict) or set(metadata) != {"bytes", "sha256", "mode"}:
            raise InstallError("installed member metadata is not exact")
        maximum = package.MAX_BINARY if name == "identity" else package.MAX_METADATA
        if type(metadata["bytes"]) is not int or not 0 <= metadata["bytes"] <= maximum:
            raise InstallError("installed member size is invalid")
        digest(metadata["sha256"], "installed member digest")
        mode = 0o755 if name == "identity" else 0o644
        if type(metadata["mode"]) is not int or metadata["mode"] != mode:
            raise InstallError("installed member mode is invalid")
        data = package.regular_bytes(path / name, maximum)
        observed = (path / name).lstat()
        if len(data) != metadata["bytes"] or package.sha256(data) != metadata["sha256"] or stat.S_IMODE(observed.st_mode) != mode:
            raise InstallError("installed files changed; refusing to replace or remove user changes")


def inspect_prefix(prefix: Path, *, locked: bool = False) -> tuple[str, dict[str, dict]]:
    expected = {"owner.json", "versions", "current", "bin"} | ({".lock"} if locked else set())
    exact_entries(prefix, expected)
    if read_json(prefix / "owner.json") != OWNER:
        raise InstallError("prefix is not owned by this Identity manager")
    exact_entries(prefix / "bin", {"identity"})
    symlink_target(prefix / "bin" / "identity", "../current/identity")
    directory(prefix / "versions")
    receipts = {}
    for version_path in (prefix / "versions").iterdir():
        if INSTALL_ID.fullmatch(version_path.name) is None:
            raise InstallError("version directory is unowned or has an invalid identity")
        receipt = read_json(version_path / "install-receipt.json")
        checked_members(receipt, version_path)
        identity = receipt["kind"] + "-" + package.sha256(package.json_bytes({
            key: value for key, value in receipt.items() if key != "previous"}))
        if version_path.name != identity:
            raise InstallError("installed version identity does not match its content receipt")
        receipts[version_path.name] = receipt
    current = symlink_target(prefix / "current")
    if not current.startswith("versions/") or current.count("/") != 1 or current[9:] not in receipts:
        raise InstallError("active installation pointer leaves the owned version inventory")
    for receipt in receipts.values():
        if receipt["previous"] is not None and receipt["previous"] not in receipts:
            raise InstallError("installation history references a missing version")
    return current[9:], receipts


@contextmanager
def prefix_lock(prefix: Path):
    directory(prefix)
    lock = prefix / ".lock"
    try:
        lock.mkdir(mode=0o700)
    except FileExistsError as error:
        raise InstallError("installation is locked; wait for the other manager or inspect an interrupted operation") from error
    try:
        yield
    finally:
        lock.rmdir()


def activate(prefix: Path, identity: str) -> None:
    pointer = prefix / (".activate-" + uuid.uuid4().hex)
    try:
        os.symlink("versions/" + identity, pointer)
        os.replace(pointer, prefix / "current")
    finally:
        if pointer.is_symlink():
            pointer.unlink()


def probe_executable(binary: Path, version: str) -> None:
    for arguments in (["--version"], ["--help"]):
        try:
            result = subprocess.run([str(binary), *arguments], check=False,
                                    capture_output=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise InstallError("candidate executable could not run on this host") from error
        if result.returncode or not result.stdout.strip():
            raise InstallError("candidate executable failed its version/help preflight")
        if arguments == ["--version"] and result.stdout.decode("utf-8").strip() != "identity " + version:
            raise InstallError("candidate executable version differs from the pinned version")


def preflight_prefix(prefix: Path) -> Path:
    prefix = checked_path(prefix)
    if os.path.lexists(prefix):
        inspect_prefix(prefix)
    return prefix


def create_install_parents(prefix: Path) -> None:
    """Create missing containers only; existing ancestors remain unowned.

    Existing permissions/ownership are untouched. No parent is removed on
    rollback, uninstall or a failed installation.
    """
    missing = []
    cursor = prefix.parent
    while not os.path.lexists(cursor):
        missing.append(cursor)
        if cursor == cursor.parent:
            raise InstallError("installation parent has no existing ancestor")
        cursor = cursor.parent
    if not stat.S_ISDIR(cursor.stat().st_mode):
        raise InstallError("installation ancestor must be a directory")
    for path in reversed(missing):
        # Concurrent creation is a refusal/retry, never implicit adoption.
        path.mkdir(mode=0o700)
        path.chmod(0o700)


def install_members(prefix: Path, members: dict[str, bytes], metadata: dict) -> dict:
    prefix = preflight_prefix(prefix)
    target, _ = selected_host()
    if metadata.get("rustTarget") != target["rustTarget"]:
        raise InstallError("candidate target does not match the observed host")
    package.inspect_executable(members["identity"], target)
    fresh = not os.path.lexists(prefix)
    if fresh:
        create_install_parents(prefix)
        prefix.mkdir(mode=0o700)
        try:
            write_file(prefix / "owner.json", package.json_bytes(OWNER))
            (prefix / "versions").mkdir(mode=0o700)
            (prefix / "bin").mkdir(mode=0o700)
            os.symlink("../current/identity", prefix / "bin" / "identity")
        except BaseException:
            shutil.rmtree(prefix)
            raise
    try:
        with prefix_lock(prefix):
            if fresh:
                exact_entries(prefix, {"owner.json", "versions", "bin", ".lock"})
                current = None
            else:
                current, _ = inspect_prefix(prefix, locked=True)
            receipt = {**metadata, "schema": RECEIPT_SCHEMA, "previous": current,
                       "members": package.member_inventory(members, {"binaryName": "identity"})}
            identity = receipt["kind"] + "-" + package.sha256(package.json_bytes({
                key: value for key, value in receipt.items() if key != "previous"}))
            destination = prefix / "versions" / identity
            if os.path.lexists(destination):
                raise InstallError("this exact candidate is already installed; use rollback --installation to reactivate it")
            destination.mkdir(mode=0o700)
            try:
                for name, data in sorted(members.items()):
                    if FILE_NAME.fullmatch(name) is None:
                        raise InstallError("installed member has an invalid flat filename")
                    write_file(destination / name, data, receipt["members"][name]["mode"])
                write_file(destination / "install-receipt.json", package.json_bytes(receipt))
                checked_members(receipt, destination)
                probe_executable(destination / "identity", receipt["version"])
                activate(prefix, identity)
                inspect_prefix(prefix, locked=True)
            except BaseException:
                # If activation succeeded before a later bounded check failed,
                # restore the previous pointer before discarding the new bytes.
                pointer = prefix / "current"
                if current is not None and pointer.is_symlink() and os.readlink(pointer) == "versions/" + identity:
                    try:
                        activate(prefix, current)
                    except BaseException as recovery_error:
                        raise InstallError("activation recovery incomplete; both versions were retained for inspection") from recovery_error
                shutil.rmtree(destination)
                raise
            return {"installation": identity, "binary": str(prefix / "bin" / "identity"), "receipt": receipt}
    except BaseException:
        if fresh:
            shutil.rmtree(prefix)
        raise


def rollback(prefix: Path, installation: str | None = None) -> str:
    require_posix()
    prefix = checked_path(prefix)
    with prefix_lock(prefix):
        current, receipts = inspect_prefix(prefix, locked=True)
        selected = installation or receipts[current]["previous"]
        if not isinstance(selected, str) or selected not in receipts:
            raise InstallError("no retained previous installation matches; no files were changed")
        target, _ = selected_host()
        if receipts[selected]["rustTarget"] != target["rustTarget"]:
            raise InstallError("retained installation target does not match this host")
        activate(prefix, selected)
        inspect_prefix(prefix, locked=True)
        return selected


def uninstall(prefix: Path) -> None:
    require_posix()
    prefix = checked_path(prefix)
    # Do not remove an arbitrary prefix, edited binary, added file, or link.
    with prefix_lock(prefix):
        inspect_prefix(prefix, locked=True)
        # Serialized, user-owned prefix contract; not a hostile concurrent-filesystem sandbox.
        for name in ("current",):
            (prefix / name).unlink()
        (prefix / "bin" / "identity").unlink()
        (prefix / "bin").rmdir()
        shutil.rmtree(prefix / "versions")
        (prefix / "owner.json").unlink()
    prefix.rmdir()


def run_binary(prefix: Path, arguments: list[str]) -> subprocess.CompletedProcess:
    prefix = checked_path(prefix)
    current, receipts = inspect_prefix(prefix)
    binary = prefix / "versions" / current / "identity"
    target, _ = selected_host()
    if receipts[current]["rustTarget"] != target["rustTarget"]:
        raise InstallError("installed target does not match this host")
    result = subprocess.run([str(binary), *arguments], check=False, timeout=180,
                            capture_output=True)
    inspect_prefix(prefix)
    return result


def fetch_https(url: str, maximum: int) -> bytes:
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname != "github.com" or parsed.username or parsed.password:
        raise InstallError("release download URL must be HTTPS on the configured GitHub repository")
    try:
        with urlopen(url, timeout=60) as response:
            final = urlsplit(response.geturl())
            host = final.hostname or ""
            if final.scheme != "https" or not (host == "github.com" or host.endswith(".githubusercontent.com")):
                raise InstallError("release download redirected outside trusted HTTPS asset hosts")
            data = response.read(maximum + 1)
    except OSError as error:
        raise InstallError("release asset unavailable; no installation was changed (historical v1.0.0 has no Mac archive)") from error
    if len(data) > maximum:
        raise InstallError("download exceeds the bounded release asset size")
    return data


def checksum_inventory(data: bytes) -> dict[str, str]:
    try:
        text = data.decode("ascii")
    except UnicodeError as error:
        raise InstallError("SHA256SUMS must be ASCII") from error
    entries = {}
    for line in text.splitlines(keepends=True):
        if re.fullmatch(r"[0-9a-f]{64}  [A-Za-z0-9][A-Za-z0-9._+-]{0,239}\n", line) is None:
            raise InstallError("SHA256SUMS contains an invalid record")
        sha, name = line[:-1].split("  ", 1)
        if name in entries:
            raise InstallError("SHA256SUMS contains duplicate names")
        entries[name] = sha
    if not entries or len(entries) > 64:
        raise InstallError("SHA256SUMS inventory is empty or too large")
    return entries


def released_members(version: str, commit: str, *, root: Path = REPOSITORY_ROOT,
                     fetch=fetch_https) -> tuple[dict[str, bytes], dict]:
    version_string(version)
    source_commit(commit)
    target, _ = selected_host(root)
    base = RELEASE_BASE + "/v" + version + "/"
    checksums = checksum_inventory(fetch(base + "SHA256SUMS", package.MAX_METADATA))
    raw_manifest = fetch(base + "release-manifest.json", package.MAX_METADATA)
    if checksums.get("release-manifest.json") != package.sha256(raw_manifest):
        raise InstallError("release manifest SHA-256 does not match SHA256SUMS")
    manifest = package.parse_json(raw_manifest)
    if set(manifest) != {"schema", "mode", "selection", "targetConfigSha256", "expectedTargets", "files", "targets"}:
        raise InstallError("release manifest fields are not exact")
    selection = bundle.normalize_selection(manifest["selection"], candidate=False)
    if manifest["schema"] != bundle.SCHEMA or manifest["mode"] != "release" or selection["version"] != version or selection["commit_sha"] != commit:
        raise InstallError("release manifest does not match the pinned version/source")
    if manifest["targetConfigSha256"] != package.sha256(package.regular_bytes(root / "release" / "targets.json")):
        raise InstallError("release target configuration differs from this reviewed installer")
    primary = {row["rustTarget"] for row in load_targets(root)["targets"] if row["cohort"] == "primary"}
    if not isinstance(manifest["expectedTargets"], list) or set(manifest["expectedTargets"]) != primary or len(manifest["expectedTargets"]) != len(primary):
        raise InstallError("release manifest does not select the finite primary target cohort")
    files = manifest["files"]
    if not isinstance(files, dict) or set(checksums) != set(files) | {"release-manifest.json"}:
        raise InstallError("release checksums and manifest inventory disagree")
    for name, value in files.items():
        if not isinstance(name, str) or FILE_NAME.fullmatch(name) is None or not isinstance(value, dict) or set(value) != {"bytes", "sha256"}:
            raise InstallError("release manifest file inventory is malformed")
        if type(value["bytes"]) is not int or not 0 <= value["bytes"] <= package.MAX_ARCHIVE or checksums.get(name) != digest(value["sha256"], "manifest file digest"):
            raise InstallError("release manifest file size or digest is invalid")
    if not isinstance(manifest["targets"], list):
        raise InstallError("release target rows are invalid")
    selected = [row for row in manifest["targets"] if isinstance(row, dict) and row.get("rustTarget") == target["rustTarget"]]
    if len(selected) != 1:
        raise InstallError("release has no unique archive for this host")
    row = selected[0]
    name = artifact_filename(target, version)
    receipt_name = f"identity-{version}-{target['id']}.receipt.json"
    if row.get("archiveFile") != name or row.get("receiptFile") != receipt_name:
        raise InstallError("release target filenames disagree with the canonical naming contract")
    payloads = {}
    for filename, maximum in ((name, package.MAX_ARCHIVE), (receipt_name, package.MAX_METADATA)):
        if filename not in files:
            raise InstallError("selected release asset is absent from the manifest")
        data = fetch(base + filename, maximum)
        if len(data) != files[filename]["bytes"] or package.sha256(data) != files[filename]["sha256"]:
            raise InstallError("downloaded release asset size or SHA-256 does not match")
        payloads[filename] = data
    receipt = bundle.validate_package_payload(
        payloads[receipt_name], payloads[name], target, selection,
        package.regular_bytes(root / "LICENSE"), candidate=False)
    members = package.verified_members(payloads[name], target, receipt["members"])
    return members, {
        "kind": "release", "version": version, "sourceCommit": commit,
        "rustTarget": target["rustTarget"], "binaryName": "identity",
        "provenance": {"archiveSha256": package.sha256(payloads[name]),
                       "manifestSha256": package.sha256(raw_manifest),
                       "selection": selection, "authenticity": "HTTPS-and-caller-pinned-source; checksum-is-not-publisher-signature"},
    }


def command(arguments: list[str], *, cwd: Path, maximum: int = MAX_SOURCE,
            environment: dict | None = None, timeout: int = 60) -> bytes:
    try:
        result = subprocess.run(arguments, cwd=cwd, env=environment, check=False,
                                capture_output=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise InstallError("required command unavailable or timed out: " + arguments[0]) from error
    if result.returncode:
        # Keep compiler/tool diagnostics bounded; do not dump the inherited environment.
        detail = result.stderr[-4096:].decode("utf-8", errors="replace").strip()
        raise InstallError("required command failed: " + arguments[0] + "; inspect prerequisites and the selected source" + ("\n" + detail if detail else ""))
    if len(result.stdout) > maximum:
        raise InstallError("required command output exceeds its bound")
    return result.stdout


def source_inventory(data: bytes, oid_length: int) -> dict[str, dict[str, str]]:
    """Read Git's NUL-delimited tracked blob inventory, not checkout attributes."""
    result = {}
    records = data.split(b"\0")
    if records[-1] != b"" or len(records) > 20001:
        raise InstallError("tracked source inventory is malformed or exceeds its bound")
    for record in records[:-1]:
        try:
            metadata, raw_name = record.split(b"\t", 1)
            mode, kind, raw_oid = metadata.split(b" ")
            name = raw_name.decode("utf-8")
            oid = raw_oid.decode("ascii")
        except (ValueError, UnicodeError) as error:
            raise InstallError("tracked source inventory must use regular UTF-8 paths") from error
        path = PurePosixPath(name)
        if (name in result or not path.parts or path.is_absolute() or ".." in path.parts
                or "\\" in name or path.as_posix() != name):
            raise InstallError("tracked source inventory contains an unsafe or duplicate path")
        if mode not in {b"100644", b"100755"} or kind != b"blob":
            raise InstallError("source candidate cannot contain tracked links, submodules or special files")
        source_commit(oid, "tracked blob object")
        if len(oid) != oid_length:
            raise InstallError("tracked blob object format differs from the selected commit")
        result[name] = {"mode": mode.decode("ascii"), "objectId": oid}
    if not result:
        raise InstallError("tracked source inventory is empty")
    return result


@contextmanager
def source_archive(data: bytes):
    """Translate tar parsing failures to the installer's bounded public error."""
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
            yield archive
    except (tarfile.TarError, EOFError) as error:
        raise InstallError("source archive is malformed or truncated") from error


def verify_source_archive(data: bytes, expected: dict[str, dict[str, str]]) -> None:
    """Bind build file bytes/executable bits to the independently pinned Git tree.

    Git archive honors local info/attributes. Export omission/substitution must
    therefore be refused even when HEAD/tree are correct and no archive SHA is
    supplied. Directory/tar read-write metadata is not canonical Git file mode.
    Extraction below always materializes private directories and fixed 644/755.
    """
    expected_directories = {
        parent.as_posix() for name in expected
        for parent in PurePosixPath(name).parents if parent.parts
    }
    observed = set()
    directories = set()
    total = 0
    with source_archive(data) as archive:
        entries = archive.getmembers()
        if len(entries) > 20000:
            raise InstallError("source archive has too many members")
        for entry in entries:
            if entry.isdir():
                name = entry.name.rstrip("/")
                if name not in expected_directories or name in directories:
                    raise InstallError("source archive directories differ from the pinned Git tree")
                directories.add(name)
                continue
            if not entry.isfile() or entry.name not in expected or entry.name in observed:
                raise InstallError("source archive members differ from the pinned regular Git blobs")
            metadata = expected[entry.name]
            if bool(entry.mode & 0o111) != (metadata["mode"] == "100755"):
                raise InstallError("source archive executable bits differ from the pinned Git mode")
            total += entry.size
            if entry.size < 0 or total > MAX_SOURCE_EXPANDED:
                raise InstallError("source archive expanded bytes exceed their bound")
            member = archive.extractfile(entry)
            if member is None:
                raise InstallError("source archive member cannot be read")
            raw = member.read(MAX_SOURCE_EXPANDED + 1)
            if len(raw) != entry.size:
                raise InstallError("source archive member size differs")
            algorithm = "sha1" if len(metadata["objectId"]) == 40 else "sha256"
            object_bytes = b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
            if hashlib.new(algorithm, object_bytes).hexdigest() != metadata["objectId"]:
                raise InstallError("source archive bytes differ from the pinned Git blob; inspect export attributes")
            observed.add(entry.name)
    if observed != set(expected):
        raise InstallError("source archive omits pinned Git files; inspect export-ignore attributes")


def export_source(root: Path, commit: str, expected_tree: str, expected_sha: str | None = None) -> bytes:
    source_commit(commit)
    source_commit(expected_tree, "source tree")
    if expected_sha is not None:
        digest(expected_sha, "source archive digest")
    environment = {**os.environ, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0"}
    observed = command(["git", "-C", str(root), "rev-parse", "HEAD"], cwd=root, environment=environment).decode("ascii").strip()
    if observed != commit:
        raise InstallError("source checkout HEAD differs from the pinned full commit")
    observed_tree = command(["git", "-C", str(root), "rev-parse", commit + "^{tree}"], cwd=root, environment=environment).decode("ascii").strip()
    if observed_tree != expected_tree:
        raise InstallError("source Git tree differs from the independently pinned tree object")
    command(["git", "-C", str(root), "diff", "--quiet", "HEAD", "--"], cwd=root, environment=environment)
    listing = command(["git", "-C", str(root), "ls-tree", "-r", "-z", "--full-tree", commit], cwd=root, environment=environment)
    expected_members = source_inventory(listing, len(commit))
    archive = command(["git", "-C", str(root), "archive", "--format=tar", commit], cwd=root, environment=environment)
    verify_source_archive(archive, expected_members)
    if expected_sha is not None and package.sha256(archive) != expected_sha:
        raise InstallError("tracked source archive differs from the supplied SHA-256")
    return archive


def unpack_source(data: bytes, destination: Path) -> None:
    total = 0
    names = set()
    with source_archive(data) as archive:
        entries = archive.getmembers()
        if len(entries) > 20000:
            raise InstallError("source archive has too many members")
        for entry in entries:
            path = PurePosixPath(entry.name)
            if path.is_absolute() or ".." in path.parts or "\\" in entry.name or not path.parts or entry.name in names:
                raise InstallError("source archive contains a duplicate or unsafe path")
            names.add(entry.name)
            if not (entry.isdir() or entry.isfile()) or entry.size < 0:
                raise InstallError("source archive contains a link or nonregular member")
            total += entry.size
            if total > MAX_SOURCE_EXPANDED:
                raise InstallError("expanded source archive exceeds its bound")
            output = destination.joinpath(*path.parts)
            if entry.isdir():
                output.mkdir(mode=0o700, parents=True, exist_ok=True)
            else:
                output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                source = archive.extractfile(entry)
                if source is None:
                    raise InstallError("source archive member is unreadable")
                raw = source.read(MAX_SOURCE_EXPANDED + 1)
                if len(raw) != entry.size:
                    raise InstallError("source archive member changed size")
                write_file(output, raw, 0o755 if entry.mode & 0o111 else 0o644)


def source_members(root: Path, commit: str, expected_tree: str, expected_sha: str | None = None, *, config_root: Path = REPOSITORY_ROOT) -> tuple[dict[str, bytes], dict]:
    root = Path(root).resolve(strict=True)
    archive = export_source(root, commit, expected_tree, expected_sha)
    target, host = selected_host(config_root)
    with tempfile.TemporaryDirectory(prefix="identity-source-build-") as temporary:
        sandbox = Path(temporary)
        source = sandbox / "source"
        source.mkdir(mode=0o700)
        unpack_source(archive, source)
        version = package_version(source)
        if renderer_version(source) != version:
            raise InstallError("source candidate has mismatched Cargo/renderer versions")
        toolchain = tomllib.loads(package.regular_bytes(source / "rust-toolchain.toml").decode("utf-8"))["toolchain"]["channel"]
        if not isinstance(toolchain, str) or re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", toolchain) is None:
            raise InstallError("source candidate must pin an exact Rust toolchain")
        environment = {key: value for key, value in os.environ.items()
                       if not key.startswith("CARGO_") and key not in {
                           "RUSTFLAGS", "RUSTDOCFLAGS", "RUSTC", "RUSTDOC", "RUSTC_WRAPPER",
                           "RUSTC_WORKSPACE_WRAPPER", "RUSTUP_TOOLCHAIN"}}
        environment["CARGO_HOME"] = str(sandbox / "cargo-home")
        environment["CARGO_TARGET_DIR"] = str(sandbox / "target")
        if target["os"] == "macos":
            command(["xcrun", "--find", "clang"], cwd=source, environment=environment)
        command(["rustup", "run", toolchain, "rustc", "--version"], cwd=source, environment=environment)
        command(["rustup", "run", toolchain, "cargo", "--version"], cwd=source, environment=environment)
        print("Building the pinned Identity source candidate with Rust " + toolchain + " (first build may take several minutes).", flush=True)
        command(["rustup", "run", toolchain, "cargo", "build", "--locked", "--release",
                 "--target", target["rustTarget"]], cwd=source, maximum=package.MAX_METADATA,
                environment=environment, timeout=1800)
        binary = package.regular_bytes(sandbox / "target" / target["rustTarget"] / "release" / "identity", package.MAX_BINARY)
        package.inspect_executable(binary, target)
        members = {"identity": binary, "LICENSE": package.regular_bytes(source / "LICENSE")}
        # Re-observe the caller's source after the build; never silently build a moving selection.
        if export_source(root, commit, expected_tree, expected_sha) != archive:
            raise InstallError("source changed during candidate build")
    return members, {
        "kind": "source", "version": version, "sourceCommit": commit,
        "rustTarget": target["rustTarget"], "binaryName": "identity",
        "provenance": {"sourceTree": expected_tree, "sourceArchiveSha256": package.sha256(archive),
                       "expectedArchiveSha256": expected_sha, "rustToolchain": toolchain,
                       "cargoLocked": True, "host": host, "published": False},
    }


def main(argv: list[str] | None = None) -> int:
    require_python()
    parser = argparse.ArgumentParser(description=__doc__)
    operations = parser.add_subparsers(dest="operation", required=True)
    for name in ("install", "source", "doctor", "rollback", "uninstall"):
        operation = operations.add_parser(name)
        operation.add_argument("--prefix", type=cli_path, help="Owned payload directory; overrides environment/configuration.")
        operation.add_argument("--config", type=cli_path, help="Explicit installer TOML; never discovered from a project.")
        if name == "install":
            operation.add_argument("--version", required=True)
            operation.add_argument("--source-commit", required=True)
        elif name == "source":
            operation.add_argument("--repository-root", type=Path, required=True)
            operation.add_argument("--source-commit", required=True)
            operation.add_argument("--source-tree", required=True)
            operation.add_argument("--source-sha256", help="Optional independently supplied SHA-256 of the exact Git tar archive.")
        elif name == "rollback":
            operation.add_argument("--installation")
    arguments = parser.parse_args(argv)
    arguments.prefix = resolve_install_prefix(arguments.prefix, arguments.config)
    if arguments.operation in {"install", "source"}:
        preflight_prefix(arguments.prefix)
        if arguments.operation == "source":
            members, metadata = source_members(arguments.repository_root, arguments.source_commit, arguments.source_tree, arguments.source_sha256)
        else:
            members, metadata = released_members(arguments.version, arguments.source_commit)
        result = install_members(arguments.prefix, members, metadata)
        print("Installed " + result["installation"])
        print("Binary: " + result["binary"])
        print("Run that binary's doctor and self-test before adopting it; no shell profile was changed.")
    elif arguments.operation == "doctor":
        result = run_binary(arguments.prefix, ["doctor", "--format", "json"])
        sys.stdout.buffer.write(result.stdout)
        sys.stderr.buffer.write(result.stderr)
        return result.returncode
    elif arguments.operation == "rollback":
        print("Activated retained installation: " + rollback(arguments.prefix, arguments.installation))
    elif arguments.operation == "uninstall":
        uninstall(arguments.prefix)
        print("Removed the unchanged owned Identity prefix.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (InstallError, package.PackageError, bundle.BundleError, OSError, ValueError,
            KeyError, TypeError, subprocess.TimeoutExpired, tarfile.TarError) as error:
        print("Identity installation refused: " + str(error), file=sys.stderr)
        raise SystemExit(1) from error
