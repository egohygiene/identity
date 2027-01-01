#!/usr/bin/env python3
# Copyright 2027 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Exercise the repository's actual Brand Kit in two clean disposable consumers."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import struct
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import verify_consumer_authoring as proof


OUTPUT = "assets/identity"
MODEL = "packages/renderer/brand-kit.view-model.json"
MASTERS = {
    "mark": ("brand/mark.svg", "emblem.svg"),
    "horizontal-lockup": ("brand/identity-horizontal-lockup.svg", "lockup-horizontal.svg"),
}
PNG_SIZES = {
    "web/favicon-32.png": 32,
    "web/favicon-64.png": 64,
    "pwa/icon-192.png": 192,
    "pwa/icon-512.png": 512,
    "pwa/icon-maskable-512.png": 512,
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise proof.ProofError(message)


def check_downloads(root: Path, manifest: dict) -> None:
    generated = root / OUTPUT
    model = json.loads((generated / MODEL).read_bytes())
    targets = {output["path"]: output for output in manifest["outputs"]}
    masters = {}
    for name, (relative, filename) in MASTERS.items():
        original = (ROOT / ".identity/sources" / filename).read_bytes()
        require((generated / relative).read_bytes() == original, f"master changed: {name}")
        masters[relative] = (name, proof.sha256(original))

    expected = set(masters) | set(PNG_SIZES) | {"web/favicon.svg"}
    downloads = model["downloads"]
    require(len(downloads) == len(expected) and {d["path"] for d in downloads} == expected,
            "missing, duplicate or unexpected public downloads")
    for download in downloads:
        path = download["path"]
        target = targets[f"{OUTPUT}/{path}"]
        source, digest = masters.get(path, masters["brand/mark.svg"])
        require((download["sourceAssetId"], download["sourceSha256"]) == (source, digest),
                f"wrong master binding: {path}")
        require((download["id"], download["mediaType"]) == (target["targetId"], target["mediaType"]),
                f"wrong compiler target: {path}")
        # manifest_outputs already checked each artifact hash, including derived PNGs.
        data = (generated / path).read_bytes()
        if path in PNG_SIZES:
            size = PNG_SIZES[path]
            require(data.startswith(b"\x89PNG\r\n\x1a\n") and
                    struct.unpack(">II", data[16:24]) == (size, size), f"wrong PNG size: {path}")
        else:
            require(proof.sha256(data) == digest, f"SVG differs from approved master: {path}")


def generate(binary: Path, root: Path, source_digest: str) -> dict:
    shutil.copytree(ROOT / ".identity", root / ".identity", symlinks=True)
    source = proof.inventory(ROOT / ".identity")
    require(proof.inventory(root / ".identity") == source, "incomplete source copy")
    result = proof.run_binary(binary, "v1-generate", root, OUTPUT)
    require(result.returncode == 0, f"v1-generate failed with exit {result.returncode}")
    proof.verify_read_only(binary, root, OUTPUT, expect_success=True)
    manifest, outputs = proof.manifest_outputs(root, OUTPUT, source_digest)
    # Upgrading an existing kit can change planDigest. Compare the selected bytes
    # to the checkout and compare the full manifest only between fresh runs.
    tracked = json.loads((ROOT / OUTPUT / proof.MANIFEST).read_bytes())
    require(tracked["sourceDigest"] == source_digest, "checkout source binding is stale")
    require(len(outputs) == len(tracked["outputs"]) and
            {row["path"]: row["sha256"] for row in outputs} ==
            {row["path"]: row["sha256"] for row in tracked["outputs"]},
            "selected outputs differ from the checked-in manifest")
    for row in outputs:
        require(proof.sha256((ROOT / row["path"]).read_bytes()) == row["sha256"],
                f"stale checked-in output: {row['path']}")
    check_downloads(root, manifest)
    require(proof.inventory(root / ".identity") == source, "generation mutated canonical inputs")
    return proof.inventory(root / OUTPUT)


def exercise(binary: Path) -> None:
    diagnostics, _ = proof.validator.validate_snapshot(ROOT)
    require(not diagnostics, "root .identity failed validation")
    digest = proof.validator.canonical_source_digest(ROOT)
    with tempfile.TemporaryDirectory(prefix="identity-self-kit-") as directory:
        first = Path(directory) / "first"
        baseline = generate(binary, first, digest)
        require(generate(binary, Path(directory) / "second", digest) == baseline,
                "fresh generated trees differ")
        # Preserve an unrelated legacy file beside managed outputs during refusal.
        legacy = Path(OUTPUT) / "manifest.json"
        shutil.copyfile(ROOT / legacy, first / legacy)
        pristine = proof.inventory(first)
        victim = first / OUTPUT / "web/favicon-32.png"
        saved = victim.read_bytes()
        victim.write_bytes(saved + b"deliberate drift")
        edited = proof.inventory(first)
        proof.verify_read_only(binary, first, OUTPUT, expect_success=False)
        result = proof.run_binary(binary, "v1-generate", first, OUTPUT)
        require(result.returncode == 1, "expected drift refusal during generation")
        require(proof.inventory(first) == edited, "drift refusal changed the consumer")
        victim.write_bytes(saved)
        proof.verify_read_only(binary, first, OUTPUT, expect_success=True)
        require(proof.inventory(first) == pristine, "restoration changed unrelated bytes")
    print(f"Verified {digest}, two fresh generations, eight downloads and drift recovery.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="trusted local Identity executable")
    exercise(parser.parse_args().binary.resolve(strict=True))
