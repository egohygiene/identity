#!/usr/bin/env python3
# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Prepare a self-contained Python 3.11+ Identity installer zipapp, without publishing."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import subprocess
import zipfile

if __package__:
    from . import package_release as package
    from .verify_release import package_version
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import package_release as package
    from verify_release import package_version

INPUTS = (
    "LICENSE", "release/targets.json",
    "scripts/install_identity.py", "scripts/package_release.py",
    "scripts/release_bundle.py", "scripts/release_targets.py",
    "scripts/verify_release.py", "scripts/release_inventory.py",
    "scripts/qualify_release_archive.py", "scripts/release_smoke.py",
)
MAX_INSTALLER = 2 * 1024 * 1024

BOOTSTRAP = r'''# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
import sys
if sys.version_info < (3, 11):
    raise SystemExit("Identity installer requires Python 3.11+.")
import hashlib
from pathlib import Path
import runpy
import tempfile
import zipfile

EXPECTED = __EXPECTED__
MAX_BYTES = 2097152
with zipfile.ZipFile(sys.argv[0]) as source:
    entries = source.infolist()
    if len(entries) != len(EXPECTED) + 1 or {entry.filename for entry in entries} != set(EXPECTED) | {"__main__.py"}:
        raise SystemExit("Installer archive has missing, duplicate or unexpected files.")
    with tempfile.TemporaryDirectory(prefix="identity-installer-") as temporary:
        root = Path(temporary)
        total = 0
        for entry in entries:
            if entry.filename == "__main__.py":
                continue
            expected = EXPECTED[entry.filename]
            if entry.file_size != expected["bytes"] or entry.file_size > MAX_BYTES or entry.flag_bits & 1:
                raise SystemExit("Installer member metadata differs from the prepared inventory.")
            total += entry.file_size
            if total > MAX_BYTES:
                raise SystemExit("Installer payload exceeds its byte budget.")
            data = source.read(entry)
            if hashlib.sha256(data).hexdigest() != expected["sha256"]:
                raise SystemExit("Installer member SHA-256 differs from its prepared inventory.")
            destination = root.joinpath(*entry.filename.split("/"))
            destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with destination.open("xb") as output:
                output.write(data)
        sys.path.insert(0, str(root))
        sys.path.insert(0, str(root / "scripts"))
        sys.argv[0] = str(root / "scripts" / "install_identity.py")
        runpy.run_path(sys.argv[0], run_name="__main__")
'''


def build_installer(repository_root: Path, commit: str, output: Path) -> dict:
    root = Path(repository_root).resolve(strict=True)
    version = package_version(root)
    package.source_identity(root, commit, version)
    payload = {name: package.regular_bytes(root / name, MAX_INSTALLER) for name in INPUTS}
    # Known inputs must be the committed bytes, including newly added scripts.
    # The producer's clean tracked-tree check alone cannot cover untracked inputs.
    for name, data in payload.items():
        observed = subprocess.run(
            ["git", "-C", str(root), "show", commit + ":" + name],
            env={**os.environ, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0"},
            capture_output=True, check=False, timeout=60)
        if observed.returncode or observed.stdout != data:
            raise package.PackageError("installer input differs from the pinned committed source")
    # A regular package prevents host-installed modules named scripts from
    # replacing the reviewed helper namespace in the standalone distribution.
    payload["scripts/__init__.py"] = b""
    manifest = {name: {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                for name, data in sorted(payload.items())}
    if sum(len(data) for data in payload.values()) > MAX_INSTALLER:
        raise package.PackageError("installer payload exceeds its bound")
    bootstrap = BOOTSTRAP.replace("__EXPECTED__", repr(manifest)).encode("utf-8")
    payload["__main__.py"] = bootstrap
    output = Path(output)
    if ".." in output.parts:
        raise package.PackageError("installer output must not contain parent traversal")
    output = output.parent.resolve(strict=True) / output.name
    if os.path.lexists(output):
        raise package.PackageError("installer output must be new")
    package.source_identity(root, commit, version)
    # A fresh file, deterministic ZIP metadata and no shell/runtime installation.
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
                for name, data in sorted(payload.items()):
                    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                    info.create_system = 3
                    info.external_attr = 0o100644 << 16
                    info.compress_type = zipfile.ZIP_DEFLATED
                    archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        package.source_identity(root, commit, version)
        for name in INPUTS:
            if package.regular_bytes(root / name, MAX_INSTALLER) != payload[name]:
                raise package.PackageError("installer inputs changed during preparation")
    except BaseException:
        output.unlink(missing_ok=True)
        raise
    data = package.regular_bytes(output, MAX_INSTALLER)
    return {"schema": "identity.installer-preparation/v1", "sourceCommit": commit,
            "version": version, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "members": manifest, "published": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path("."))
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args(argv)
    print(json.dumps(build_installer(arguments.repository_root, arguments.source_commit, arguments.output),
                     sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (package.PackageError, OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        print("Installer preparation refused: " + str(error), file=sys.stderr)
        raise SystemExit(1) from error
