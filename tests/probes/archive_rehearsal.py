#!/usr/bin/env python3
# Copyright 2027 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Build two local packages from identical inputs and check the actual archive on its host."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import package_release as package
import qualify_release_archive as smoke
import release_inventory as licenses


def exercise(triple, scan, work):
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    target = package.get_target(ROOT, triple)
    binary = ROOT / "target" / triple / "release" / target["binaryName"]
    version = package.package_version(ROOT)
    inventory = licenses.target_repository_inventory(ROOT, rust_target=triple, source_commit=commit)
    license_file = work / "license-inventory.json"
    licenses.write_target_inventory(license_file, inventory)
    scan_bytes = scan.read_bytes()
    spdx = json.loads(scan_bytes)
    rows = {(row["name"], row["version"]) for row in inventory["packages"]}
    observed = {(row["name"], row.get("versionInfo")) for row in spdx["packages"]}
    if not observed or not rows or inventory["missingLicenseDeclarations"]:
        raise RuntimeError("empty scan, empty target graph or missing declaration")
    # A workspace scan also includes development and non-selected packages.
    # Keep gaps explicit. Name/version coverage alone cannot approve redistribution.
    missing = sorted(f"{name}@{version}" for name, version in rows - observed)
    print(json.dumps({"target": triple, "source": commit, "targetPackages": len(rows),
                      "spdxRecords": len(spdx["packages"]), "missingInScan": missing,
                      "sbomSha256": hashlib.sha256(scan_bytes).hexdigest(),
                      "inventorySha256": hashlib.sha256(license_file.read_bytes()).hexdigest()}), flush=True)

    def build(path):
        return package.package_release(ROOT, binary, triple, version, commit, license_file, scan, path)

    first = work / "first"
    receipt = build(first)
    second = work / "second"
    if build(second) != receipt:
        raise RuntimeError("package receipts differ")
    _, _, data, members = package.load_package(ROOT, first)
    if data != package.load_package(ROOT, second)[2]:
        raise RuntimeError("archive bytes differ for identical inputs")
    if members["SBOM.spdx.json"] != scan_bytes or members["LICENSE_INVENTORY.json"] != license_file.read_bytes():
        raise RuntimeError("packaged inventory or scan changed")
    damaged = second / receipt["archive"]["filename"]
    damaged.write_bytes(data[:-1])
    try:
        package.load_package(ROOT, second)
    except package.PackageError:
        pass
    else:
        raise RuntimeError("truncated archive accepted")
    result = smoke.qualify_archive(ROOT, first, work / "smoke.json")
    print(json.dumps({"host": result["host"], "archiveSha256": result["archiveSha256"],
                      "binarySha256": result["binarySha256"], "members": sorted(members),
                      "sameInputRepack": True, "corruptionRefused": True,
                      "twoFreshGenerations": result["generation"]["equal"], "published": False}))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="identity-package-") as directory:
        exercise(sys.argv[1], Path(sys.argv[2]).resolve(strict=True), Path(directory).resolve(strict=True))
