#!/usr/bin/env python3
# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Create a deterministic license inventory from Cargo's locked metadata."""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit


SCHEMA = "identity.license-inventory/v1"


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repository-root",
        type=Path,
        default=Path("."),
        help="Identity repository root whose locked Cargo graph is inventoried.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Destination JSON file for the deterministic inventory.",
    )
    parser.add_argument(
        "--target",
        help="Explicit configured Rust target; emits a separate resolved-target inventory.",
    )
    parser.add_argument(
        "--source-commit",
        help="Expected full Git commit, required with --target; tracked source must remain clean.",
    )
    return parser.parse_args()


def cargo_metadata(
    repository_root: Path, *, rust_target: str | None = None,
) -> dict[str, Any]:
    arguments = ["cargo", "metadata", "--locked", "--format-version", "1"]
    options: dict[str, Any] = {}
    if rust_target is not None:
        arguments.extend(["--offline", "--filter-platform", rust_target])
        options["timeout"] = 120
    try:
        completed = subprocess.run(
            arguments,
            cwd=repository_root,
            check=False,
            capture_output=True,
            text=True,
            **options,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("cargo metadata could not complete") from error
    if completed.returncode != 0:
        if rust_target is not None:
            raise RuntimeError("cargo metadata failed for the selected target")
        raise RuntimeError(f"cargo metadata failed:\n{completed.stderr}")
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"cargo metadata returned invalid JSON: {error}") from error


def cargo_version(repository_root: Path) -> str:
    with (repository_root / "Cargo.toml").open("rb") as source:
        manifest = tomllib.load(source)
    version = manifest.get("package", {}).get("version")
    if not isinstance(version, str):
        raise RuntimeError("Cargo.toml package.version is missing")
    return version


def inventory(metadata: dict[str, Any], *, release_version: str) -> dict[str, Any]:
    packages = metadata.get("packages")
    if not isinstance(packages, list):
        raise RuntimeError("cargo metadata did not include a packages list")

    entries: list[dict[str, str]] = []
    missing_licenses: list[str] = []
    for package in packages:
        if not isinstance(package, dict):
            raise RuntimeError("cargo metadata package entry was not an object")
        name = package.get("name")
        version = package.get("version")
        source = package.get("source") or "workspace"
        license_expression = package.get("license")
        if not isinstance(name, str) or not isinstance(version, str) or not isinstance(source, str):
            raise RuntimeError("cargo metadata package entry was missing name, version, or source")
        if not isinstance(license_expression, str) or not license_expression.strip():
            missing_licenses.append(f"{name}@{version}")
            license_expression = "NOASSERTION"
        entries.append(
            {
                "name": name,
                "version": version,
                "source": source,
                "license": license_expression,
            }
        )

    entries.sort(key=lambda entry: (entry["name"], entry["version"], entry["source"]))
    return {
        "schema": SCHEMA,
        "releaseVersion": release_version,
        "packages": entries,
        "missingLicenseDeclarations": sorted(missing_licenses),
    }


TARGET_SCHEMA = "identity.target-license-inventory/v1"
SOURCE_OBJECT_ID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
TARGET_SCOPE = "cargo-metadata-normal-build-closure"
MAX_PACKAGES = 16_384
MAX_DEPENDENCY_EDGES = 131_072



def validate_target_package_source(source: str) -> None:
    """Keep local paths and credential-bearing source URLs out of public records."""
    if source == "workspace":
        return
    kind, separator, uri = source.partition("+")
    if not separator or kind not in {"registry", "sparse", "git"}:
        raise RuntimeError("target package has an unsupported declared source")
    try:
        parsed = urlsplit(uri)
        username = parsed.username
        password = parsed.password
        hostname = parsed.hostname
    except ValueError as error:
        raise RuntimeError("target package source URL is malformed") from error
    if parsed.scheme not in {"https", "ssh"} or not hostname or password is not None:
        raise RuntimeError("target package source is not a public remote declaration")
    if username is not None and not (parsed.scheme == "ssh" and username == "git"):
        raise RuntimeError("target package source must not contain credentials")
    if kind != "git" and (parsed.query or parsed.fragment):
        raise RuntimeError("target registry source must not contain query or fragment data")
    if kind == "git" and set(parse_qs(parsed.query, keep_blank_values=True)) - {"branch", "tag", "rev"}:
        raise RuntimeError("target Git source contains unsupported query data")


def target_inventory(
    metadata: dict[str, Any], *, release_version: str, rust_target: str,
    source_commit: str,
) -> dict[str, Any]:
    """Inventory Cargo's already target-filtered normal/build metadata closure.

    Cargo's packages array also contains packages outside the selected graph.
    Do not filter licenses by array membership or treat this projection as an
    inventory of linked binary contents or exact host compilation units.
    """
    if not isinstance(source_commit, str) or re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", source_commit) is None:
        raise RuntimeError("target inventory requires a full lowercase source commit")
    if not isinstance(rust_target, str) or re.fullmatch(r"[a-z0-9_]+(?:-[a-z0-9_]+){2,3}", rust_target) is None:
        raise RuntimeError("target inventory requires an explicit Rust target triple")
    if not isinstance(metadata, dict):
        raise RuntimeError("target metadata was not an object")
    packages = metadata.get("packages")
    resolve = metadata.get("resolve")
    if not isinstance(packages, list) or not 0 < len(packages) <= MAX_PACKAGES:
        raise RuntimeError("target metadata has an invalid or excessive packages list")
    if not isinstance(resolve, dict):
        raise RuntimeError("target metadata is missing its resolved graph")
    root = resolve.get("root")
    nodes = resolve.get("nodes")
    if not isinstance(root, str) or not root or not isinstance(nodes, list):
        raise RuntimeError("target metadata requires one resolved package root")
    if not 0 < len(nodes) <= MAX_PACKAGES:
        raise RuntimeError("target metadata has an invalid or excessive nodes list")

    by_package: dict[str, dict[str, Any]] = {}
    for package in packages:
        if not isinstance(package, dict):
            raise RuntimeError("target metadata package was not an object")
        identifier = package.get("id")
        if not isinstance(identifier, str) or not identifier or identifier in by_package:
            raise RuntimeError("target metadata contains an invalid or duplicate package ID")
        by_package[identifier] = package

    by_node: dict[str, dict[str, Any]] = {}
    for node in nodes:
        if not isinstance(node, dict):
            raise RuntimeError("target metadata node was not an object")
        identifier = node.get("id")
        if not isinstance(identifier, str) or not identifier or identifier in by_node:
            raise RuntimeError("target metadata contains an invalid or duplicate node ID")
        if identifier not in by_package:
            raise RuntimeError("target metadata node has no corresponding package")
        by_node[identifier] = node
    if root not in by_package or root not in by_node:
        raise RuntimeError("target metadata root is missing from the resolved graph")
    root_package = by_package[root]
    if (root_package.get("name"), root_package.get("version"), root_package.get("source")) != (
        "identity", release_version, None,
    ):
        raise RuntimeError("target metadata root must match the workspace Identity version")

    pending = [root]
    selected: set[str] = set()
    edge_count = 0
    while pending:
        identifier = pending.pop()
        if identifier in selected:
            continue
        selected.add(identifier)
        node = by_node.get(identifier)
        if node is None:
            raise RuntimeError("selected target dependency has no resolved node")
        dependencies = node.get("deps")
        if not isinstance(dependencies, list):
            raise RuntimeError("target graph requires classified dependency edges")
        for dependency in dependencies:
            edge_count += 1
            if edge_count > MAX_DEPENDENCY_EDGES:
                raise RuntimeError("target graph exceeds the dependency-edge budget")
            if not isinstance(dependency, dict):
                raise RuntimeError("target dependency edge was not an object")
            target = dependency.get("pkg")
            kinds = dependency.get("dep_kinds")
            if not isinstance(target, str) or target not in by_package or target not in by_node:
                raise RuntimeError("target dependency edge references a missing package or node")
            if not isinstance(kinds, list) or not kinds:
                raise RuntimeError("target dependency edge is missing kind information")
            include = False
            for kind in kinds:
                if not isinstance(kind, dict) or "kind" not in kind:
                    raise RuntimeError("target dependency kind was malformed")
                value = kind["kind"]
                if value not in (None, "build", "dev"):
                    raise RuntimeError("target dependency kind is unsupported")
                include = include or value in (None, "build")
            if include:
                pending.append(target)

    # Validate original source types before the legacy truthy normalization:
    # false/zero/empty containers must never be relabeled as workspace packages.
    selected_packages = []
    for identifier in selected:
        package = by_package[identifier]
        if "source" not in package:
            raise RuntimeError("selected target package is missing its declared source")
        declared_source = package["source"]
        if declared_source is not None:
            if (not isinstance(declared_source, str) or not declared_source.strip()
                    or declared_source == "workspace"):
                raise RuntimeError("selected target package source is malformed")
            validate_target_package_source(declared_source)
        selected_packages.append(package)

    # Reuse the historical normalized package representation and sorting. Cargo
    # path IDs, manifest paths and host directories never enter the public result.
    result = inventory(
        {"packages": selected_packages},
        release_version=release_version,
    )
    unknown = set(result["missingLicenseDeclarations"])
    identities: set[tuple[str, str, str]] = set()
    for package in result["packages"]:
        validate_target_package_source(package["source"])
        identity = (package["name"], package["version"], package["source"])
        if identity in identities:
            raise RuntimeError("target packages have ambiguous normalized identities")
        identities.add(identity)
        tokens = re.findall(r"[A-Za-z0-9.+:-]+", package["license"])
        if any(token.upper() in {"NONE", "NOASSERTION", "UNKNOWN"} or
               token.startswith(("LicenseRef-", "DocumentRef-")) for token in tokens):
            unknown.add(f"{package['name']}@{package['version']}")
    if unknown:
        raise RuntimeError("selected target graph has missing or unresolved license declarations")
    return {
        "schema": TARGET_SCHEMA,
        "releaseVersion": release_version,
        "sourceCommit": source_commit,
        "rustTarget": rust_target,
        "scope": TARGET_SCOPE,
        "packages": result["packages"],
        "missingLicenseDeclarations": [],
    }



def _git_source(repository_root: Path, *arguments: str) -> str:
    """Read local source state; this is not remote tag or publication admission."""
    try:
        completed = subprocess.run(
            ["git", "-C", str(repository_root), *arguments],
            check=False,
            capture_output=True,
            text=True,
            timeout=60,
            env={**os.environ, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0"},
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("target inventory could not inspect local Git source state") from error
    if completed.returncode:
        raise RuntimeError("target inventory local Git source read failed")
    return completed.stdout.strip()


def target_repository_inventory(
    repository_root: Path, *, rust_target: str, source_commit: str,
) -> dict[str, Any]:
    """Bind filtered metadata to a clean tracked checkout, without tag admission."""
    if __package__:
        from .release_targets import get_target
        from .verify_release import package_version, renderer_version
    else:
        from release_targets import get_target
        from verify_release import package_version, renderer_version

    if not isinstance(source_commit, str) or SOURCE_OBJECT_ID.fullmatch(source_commit) is None:
        raise RuntimeError("target inventory requires a full lowercase source commit")
    if get_target(repository_root, rust_target)["rustTarget"] != rust_target:
        raise RuntimeError("configured Rust target selection does not agree")

    def verify_source() -> None:
        if _git_source(repository_root, "rev-parse", "--verify", "HEAD^{commit}") != source_commit:
            raise RuntimeError("target inventory source does not match the expected commit")
        if _git_source(repository_root, "status", "--porcelain", "--untracked-files=no"):
            raise RuntimeError("target inventory requires unchanged tracked source files")

    verify_source()
    version = package_version(repository_root)
    if renderer_version(repository_root) != version:
        raise RuntimeError("target inventory requires paired Cargo and renderer versions")
    metadata = cargo_metadata(repository_root, rust_target=rust_target)
    result = target_inventory(
        metadata, release_version=version, rust_target=rust_target,
        source_commit=source_commit,
    )
    verify_source()
    return result


def write_target_inventory(output: Path, result: dict[str, Any]) -> None:
    """Write only a fresh caller-selected output, refusing links and clobber."""
    output = output.absolute()
    for path in (output, *output.parents):
        try:
            attributes = path.lstat()
        except FileNotFoundError:
            continue
        except OSError as error:
            raise RuntimeError("target inventory output ancestry could not be inspected") from error
        if stat.S_ISLNK(attributes.st_mode) or (
            getattr(attributes, "st_file_attributes", 0)
            & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
        ):
            raise RuntimeError("target inventory output must not traverse links or reparse points")
    if output.exists():
        raise RuntimeError("target inventory output already exists")
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8", newline="\n") as destination:
            destination.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    except OSError as error:
        raise RuntimeError("target inventory could not create its new output") from error


def main() -> int:
    arguments = parse_arguments()
    repository_root = arguments.repository_root.resolve()
    if arguments.target is not None:
        if arguments.source_commit is None:
            raise RuntimeError("--target requires --source-commit")
        result = target_repository_inventory(
            repository_root, rust_target=arguments.target,
            source_commit=arguments.source_commit,
        )
        write_target_inventory(arguments.output, result)
        print(f"target license inventory passed: {len(result['packages'])} packages")
        return 0
    if arguments.source_commit is not None:
        raise RuntimeError("--source-commit requires --target")
    result = inventory(cargo_metadata(repository_root), release_version=cargo_version(repository_root))
    if result["missingLicenseDeclarations"]:
        missing = ", ".join(result["missingLicenseDeclarations"])
        raise RuntimeError(f"locked dependency graph has packages without licenses: {missing}")

    output = arguments.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"license inventory passed: {len(result['packages'])} packages")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as error:
        print(f"license inventory failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
