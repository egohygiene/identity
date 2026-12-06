#!/usr/bin/env python3
# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Read the finite repository packaging plan without claiming platform support."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import stat
import sys
from typing import Any

if __package__:
    from .verify_release import SEMVER
else:
    from verify_release import SEMVER


SCHEMA = "identity.release-targets/v1"
MAX_CONFIG_BYTES = 65536
TARGET_KEYS = {
    "id", "rustTarget", "os", "architecture", "abi", "cohort",
    "archiveFormat", "binaryName", "runnerLabel", "runtime", "status",
}
RUNTIME_KEYS = {
    "pythonMinimum", "pythonBundled", "pythonRequiredFor",
    "minimumOS", "minimumLibc",
}
# Finite target/format and documented scheduling identities, not support claims.
# The JSON file remains the source of each row's declared runtime requirements.
TARGET_SHAPES = {
    "aarch64-apple-darwin": ("macos-aarch64", "macos", "aarch64", "darwin", "primary", "tar.gz", "identity", "macos-15"),
    "x86_64-apple-darwin": ("macos-x86_64", "macos", "x86_64", "darwin", "primary", "tar.gz", "identity", "macos-15-intel"),
    "x86_64-unknown-linux-gnu": ("linux-x86_64-gnu", "linux", "x86_64", "gnu", "primary", "tar.gz", "identity", "ubuntu-24.04"),
    "x86_64-pc-windows-msvc": ("windows-x86_64-msvc", "windows", "x86_64", "msvc", "primary", "zip", "identity.exe", "windows-2025"),
    "aarch64-unknown-linux-gnu": ("linux-aarch64-gnu", "linux", "aarch64", "gnu", "expansion", "tar.gz", "identity", None),
    "x86_64-unknown-linux-musl": ("linux-x86_64-musl", "linux", "x86_64", "musl", "expansion", "tar.gz", "identity", None),
    "aarch64-unknown-linux-musl": ("linux-aarch64-musl", "linux", "aarch64", "musl", "expansion", "tar.gz", "identity", None),
    "aarch64-pc-windows-msvc": ("windows-aarch64-msvc", "windows", "aarch64", "msvc", "expansion", "zip", "identity.exe", None),
}
SHAPE_KEYS = ("id", "os", "architecture", "abi", "cohort", "archiveFormat", "binaryName", "runnerLabel")


class ReleaseTargetError(ValueError):
    """The selected repository target plan is unsupported or inconsistent."""


def _object(value: Any, keys: set[str], context: str) -> dict[str, Any]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise ReleaseTargetError(f"{context} must be an object with string keys")
    if set(value) != keys:
        raise ReleaseTargetError(f"{context} has missing or unexpected fields")
    return value


def _optional_text(value: Any, context: str) -> None:
    if value is None:
        return
    if (not isinstance(value, str) or not value or len(value) > 128
            or value != value.strip() or any(ord(character) < 32 for character in value)):
        raise ReleaseTargetError(f"{context} must be null or a nonempty bounded policy string")


def _validate_target(value: Any) -> dict[str, Any]:
    target = _object(value, TARGET_KEYS, "release target")
    triple = target["rustTarget"]
    if not isinstance(triple, str) or triple not in TARGET_SHAPES:
        raise ReleaseTargetError("release target has an unsupported Rust triple")
    for key, expected in zip(SHAPE_KEYS, TARGET_SHAPES[triple]):
        # Exact types matter: bool/numeric aliases must not satisfy a string/null field.
        if type(target[key]) is not type(expected) or target[key] != expected:
            raise ReleaseTargetError(f"release target {key} does not match its reviewed Rust target")
    if target["status"] != "planned" or not isinstance(target["status"], str):
        raise ReleaseTargetError("static target configuration may declare planned status only")
    runtime = _object(target["runtime"], RUNTIME_KEYS, "release target runtime")
    if runtime["pythonMinimum"] != "3.11" or not isinstance(runtime["pythonMinimum"], str):
        raise ReleaseTargetError("current v1 runtime prerequisite must retain Python 3.11+")
    if runtime["pythonBundled"] is not False:
        raise ReleaseTargetError("the current CLI does not bundle a Python runtime")
    required_for = runtime["pythonRequiredFor"]
    if (not isinstance(required_for, list) or len(required_for) != 2
            or not all(isinstance(item, str) for item in required_for)
            or set(required_for) != {"v1-init", "v1-source-preflight"}):
        raise ReleaseTargetError("Python prerequisite scope must name v1 init and source preflight")
    _optional_text(runtime["minimumOS"], "minimumOS")
    _optional_text(runtime["minimumLibc"], "minimumLibc")
    if target["os"] != "linux" and runtime["minimumLibc"] is not None:
        raise ReleaseTargetError("minimumLibc is applicable only to the selected Linux ABI")
    return target


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ReleaseTargetError("release target JSON contains a duplicate object field")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    del value
    raise ReleaseTargetError("release target JSON must contain finite standard JSON values")


def load_targets(repository_root: Path) -> dict[str, Any]:
    """Load and validate the entire closed target plan; never write or acquire tools."""
    root = Path(repository_root).resolve()
    path = root / "release" / "targets.json"
    try:
        if (root / "release").is_symlink() or not stat.S_ISREG(path.lstat().st_mode):
            raise ReleaseTargetError("release/targets.json must be a repository-owned regular file")
        with path.open("rb") as source:
            raw = source.read(MAX_CONFIG_BYTES + 1)
    except OSError as error:
        raise ReleaseTargetError("could not read repository release/targets.json") from error
    if len(raw) > MAX_CONFIG_BYTES:
        raise ReleaseTargetError("release target configuration exceeds the bounded input size")
    try:
        plan = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object,
                          parse_constant=_reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as error:
        raise ReleaseTargetError("release target configuration is not valid UTF-8 JSON") from error
    plan = _object(plan, {"schema", "targets"}, "release target plan")
    if plan["schema"] != SCHEMA or not isinstance(plan["schema"], str):
        raise ReleaseTargetError("unsupported release target plan schema")
    targets = plan["targets"]
    if not isinstance(targets, list) or len(targets) != len(TARGET_SHAPES):
        raise ReleaseTargetError("release target plan must retain all eight reviewed target rows")
    ids: set[str] = set()
    triples: set[str] = set()
    for value in targets:
        target = _validate_target(value)
        if target["id"] in ids or target["rustTarget"] in triples:
            raise ReleaseTargetError("release target IDs and Rust triples must be unique")
        ids.add(target["id"])
        triples.add(target["rustTarget"])
    if triples != set(TARGET_SHAPES):
        raise ReleaseTargetError("release target plan is missing a reviewed Rust target")
    return plan


def get_target(repository_root: Path, rust_target: str) -> dict[str, Any]:
    """Return one validated row selected by an exact Rust triple."""
    if not isinstance(rust_target, str):
        raise ReleaseTargetError("Rust target selection must be an exact string")
    for target in load_targets(repository_root)["targets"]:
        if target["rustTarget"] == rust_target:
            return target
    raise ReleaseTargetError("requested Rust target is absent from the reviewed plan")


def artifact_filename(target: dict[str, Any], version: str) -> str:
    """Name an archive; the caller still owns paired-version/source admission."""
    target = _validate_target(target)
    if not isinstance(version, str) or SEMVER.fullmatch(version) is None:
        raise ReleaseTargetError("artifact version must satisfy the existing release version grammar")
    name = f"identity-{version}-{target['id']}.{target['archiveFormat']}"
    if len(name.encode("utf-8")) > 240:
        raise ReleaseTargetError("artifact filename exceeds the portable component budget")
    return name


def workflow_matrix(repository_root: Path, cohort: str = "primary") -> dict[str, list[dict[str, str]]]:
    """Render scheduling inputs, without converting planned rows into evidence."""
    if not isinstance(cohort, str) or cohort not in {"primary", "expansion"}:
        raise ReleaseTargetError("workflow cohort must be primary or expansion")
    selected = [target for target in load_targets(repository_root)["targets"]
                if target["cohort"] == cohort]
    if not selected or any(target["runnerLabel"] is None for target in selected):
        raise ReleaseTargetError("requested cohort has no complete reviewed runner selection")
    return {"include": [
        {
            "target": target["rustTarget"],
            "runner": target["runnerLabel"],
            "target_id": target["id"],
            "archive_format": target["archiveFormat"],
            "binary_name": target["binaryName"],
        }
        for target in sorted(selected, key=lambda row: row["rustTarget"])
    ]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path("."))
    parser.add_argument("command", choices=("validate", "matrix"), nargs="?", default="validate",
                        help="Validate the plan or emit reviewed scheduling inputs as JSON.")
    parser.add_argument("--cohort", choices=("primary", "expansion"), default="primary",
                        help="Cohort selected by matrix; expansion remains unscheduled.")
    arguments = parser.parse_args()
    if arguments.command == "matrix":
        print(json.dumps(workflow_matrix(arguments.repository_root, arguments.cohort),
                         sort_keys=True, separators=(",", ":")))
    else:
        plan = load_targets(arguments.repository_root)
        print(f"release target plan valid: {len(plan['targets'])} planned rows; no support or publication claim")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ReleaseTargetError, OSError) as error:
        print(f"release target plan failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
