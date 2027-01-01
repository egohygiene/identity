#!/usr/bin/env python3
# Copyright 2027 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Compare frozen public consumer inputs using the known Linux release and a local build."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import verify_consumer_authoring as proof

PINS = {
    "mantle": ("dc6a6985e0da23cd026fb0b651372fe0e5116dd5",
               "f8128c8a8080cd67aa8e9cc25b3eaa9fbda7d47a"),
    "egolint": ("7387cd7a2b034a24373fbf24faa0a177a2f64204",
                "caab2b743a8d7b9fa4818c7fa4a52a3a7a296064"),
}
RELEASE = "https://github.com/egohygiene/identity/releases/download/v1.0.0/identity-1.0.0-linux-x86_64-gnu.tar.gz"
DIGEST = "f8a961790b959fc683b215729c20c743399c7b1d4d8aadf8b1a30e8c3663532a"
OUTPUT = "assets/identity"


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def download(work):
    archive = work / "original.tar.gz"
    with urllib.request.urlopen(RELEASE, timeout=60) as response:
        data = response.read(64 * 1024 * 1024)
    require(proof.sha256(data) == DIGEST, "v1.0.0 archive digest mismatch")
    archive.write_bytes(data)
    binary = work / "identity"
    with tarfile.open(archive) as bundle:
        entries = [item for item in bundle if item.name == "identity" and item.isfile()]
        require(len(entries) == 1, "ambiguous released executable")
        binary.write_bytes(bundle.extractfile(entries[0]).read())
    binary.chmod(0o700)
    return binary


def checkout(work, name, rev):
    destination = work / rev
    url = f"https://github.com/egohygiene/{name}.git"
    subprocess.run(["git", "init", "-q", destination], check=True)
    subprocess.run(["git", "fetch", "-q", "--depth=1", "--no-tags", url, rev],
                   cwd=destination, check=True, timeout=180)
    subprocess.run(["git", "checkout", "-q", "--detach", rev], cwd=destination, check=True)
    require(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=destination,
                                    text=True).strip() == rev, "wrong consumer revision")
    workflow = (destination / ".github/workflows/identity.yml").read_bytes()
    require(DIGEST.encode() in workflow, "unexpected historical compiler pin")
    return destination, proof.sha256(workflow)


def compare_old_generation(work, old, current, manifest):
    """Differentiate a compiler refusal from missing or changed selected outputs."""
    proof.copy_consumer(current, work, OUTPUT)
    result = proof.run_binary(old, "v1-generate", work, OUTPUT)
    if result.returncode:
        require(result.returncode == 1, "unexpected compiler execution failure")
        return {"freshGeneration": "refused"}
    proof.verify_read_only(old, work, OUTPUT, expect_success=True)
    generated = json.loads((work / OUTPUT / proof.MANIFEST).read_bytes())
    earlier = {row["path"]: row["sha256"] for row in generated["outputs"]}
    later = {row["path"]: row["sha256"] for row in manifest["outputs"]}
    return {"freshGeneration": "passed", "sourceMatches": generated["sourceDigest"] == manifest["sourceDigest"],
            "oldCount": len(earlier), "missing": sorted(later.keys() - earlier.keys()),
            "extra": sorted(earlier.keys() - later.keys()),
            "changed": sorted(key for key in later.keys() & earlier.keys() if later[key] != earlier[key])}


def exercise(work, name, old, candidate, revision):
    control, expanded = PINS[name]
    prior, workflow = checkout(work, name, control)
    current, same = checkout(work, name, expanded)
    require(workflow == same, "compiler workflow changed between controls")
    print(name, "release, original input", proof.verify_read_only(old, prior, OUTPUT, expect_success=True), flush=True)
    print(name, "release, expanded input", proof.verify_read_only(old, current, OUTPUT, expect_success=False), flush=True)
    actual = json.loads((current / OUTPUT / proof.MANIFEST).read_bytes())
    print(name, "v1.0.0 comparison", json.dumps(compare_old_generation(
        work / (name + "-old"), old, current, actual)), flush=True)
    for row in actual["outputs"]:
        relative = Path(row["path"])
        require(not relative.is_absolute() and ".." not in relative.parts and
                relative.is_relative_to(OUTPUT), "unexpected output path")
        file = (current / relative).resolve(strict=True)
        require(file.is_relative_to(current) and proof.sha256(file.read_bytes()) == row["sha256"],
                "consumer checkout differs from recorded output")
    proof.verify_read_only(candidate, current, OUTPUT, expect_success=True)
    result = proof.prove(argparse.Namespace(repository_root=current, identity_binary=candidate,
                         consumer_repository="egohygiene/" + name, consumer_revision=expanded,
                         identity_revision=revision, output_root=OUTPUT, exercise_lifecycle=True))
    require(len(actual["outputs"]) == 25, "unexpected consumer manifest size")
    expected = {row["path"]: row["sha256"] for row in actual["outputs"]}
    observed = {row["path"]: row["sha256"] for row in result["baseline"]["outputs"]}
    require(result["consumer"]["sourceDigest"] == actual["sourceDigest"] and
            expected == observed and len(observed) == 25, "fresh source build did not reproduce expanded outputs")
    # Reselect complete matching snapshots. Never replace a consumer's working tree.
    proof.verify_read_only(old, prior, OUTPUT, expect_success=True)
    proof.verify_read_only(candidate, current, OUTPUT, expect_success=True)
    print(json.dumps({"repository": name, "control": control, "expanded": expanded, "workflow": workflow,
                      "controlArchive": DIGEST, "candidate": revision, "binary": proof.sha256(candidate.read_bytes()),
                      "sourceDigest": actual["sourceDigest"], "outputs": len(observed),
                      "firstGeneration": result["baseline"]["independentGenerations"][0],
                      "secondGeneration": result["baseline"]["independentGenerations"][1],
                      "lifecycle": "passed", "matchingPairRollbackAndReapply": True}), flush=True)


if __name__ == "__main__":
    implementation = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    with tempfile.TemporaryDirectory(prefix="identity-pin-check-") as directory:
        workspace = Path(directory).resolve(strict=True)
        release = download(workspace)
        for consumer in PINS:
            exercise(workspace, consumer, release, Path(sys.argv[1]).resolve(strict=True), implementation)
