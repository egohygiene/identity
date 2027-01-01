# Copyright 2027 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Verify the local linux/amd64 config when Docker reports an OCI index ID."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import tarfile
import tempfile
from typing import BinaryIO


def verify_export(stream: BinaryIO, manifest_digest: str, config_digest: str) -> None:
    """Read only the three required metadata records. Never extract layers or paths."""
    manifest_path = "blobs/sha256/" + manifest_digest.removeprefix("sha256:")
    config_path = "blobs/sha256/" + config_digest.removeprefix("sha256:")
    required = {"index.json", manifest_path, config_path}
    data = {}
    try:
        with tarfile.open(fileobj=stream, mode="r:") as archive:
            for number, member in enumerate(archive):
                if number >= 4096:
                    raise RuntimeError("Unexpected Docker export member count")
                if member.name not in required:
                    continue
                if member.name in data or not member.isfile() or not 0 < member.size <= 1024 * 1024:
                    raise RuntimeError("Invalid or duplicate Docker image metadata")
                with archive.extractfile(member) as record:
                    data[member.name] = record.read()
    except tarfile.TarError as exc:
        raise RuntimeError("Invalid Docker image export") from exc
    if data.keys() != required:
        raise RuntimeError("Docker export lacks the pinned platform manifest or config")
    for path, digest in ((manifest_path, manifest_digest), (config_path, config_digest)):
        if "sha256:" + hashlib.sha256(data[path]).hexdigest() != digest:
            raise RuntimeError("Docker export blob digest differs from its pinned identity")
    index = json.loads(data["index.json"])
    manifest = json.loads(data[manifest_path])
    config = json.loads(data[config_path])
    if (not isinstance(index, dict) or not isinstance(index.get("manifests"), list)
            or len(index["manifests"]) != 1 or not isinstance(index["manifests"][0], dict)
            or index["manifests"][0].get("digest") != manifest_digest):
        raise RuntimeError("Docker export did not select exactly the pinned platform manifest")
    if (not isinstance(manifest, dict) or not isinstance(manifest.get("config"), dict)
            or manifest["config"].get("digest") != config_digest
            or manifest["config"].get("size") != len(data[config_path])):
        raise RuntimeError("Docker platform manifest names a different config")
    if not isinstance(config, dict) or (config.get("os"), config.get("architecture")) != ("linux", "amd64"):
        raise RuntimeError("Docker export selected the wrong platform")


def verify_index(reference: str, index: dict, manifest_digest: str, config_digest: str) -> None:
    """Docker's containerd store returns the index digest in image inspect's Id."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]*@sha256:[0-9a-f]{64}", reference):
        raise RuntimeError("Expected a pinned Docker image reference")
    for digest in (manifest_digest, config_digest):
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            raise RuntimeError("Invalid pinned platform digest")
    selected = [row.get("digest") for row in index["manifests"]
                if row.get("platform", {}).get("os") == "linux"
                and row.get("platform", {}).get("architecture") == "amd64"]
    if selected != [manifest_digest]:
        raise RuntimeError("Registry index lacks a unique pinned linux/amd64 manifest")

    # The selected images fit the normal 4 GiB browser preflight reserve.
    # Check the temporary volume independently and remove the export on every exit.
    if shutil.disk_usage(tempfile.gettempdir()).free < 4 * 1024 ** 3:
        raise RuntimeError("Insufficient temporary storage for Docker image verification")
    with tempfile.TemporaryFile() as stream:
        saved = subprocess.run(
            ["docker", "image", "save", "--platform", "linux/amd64", reference],
            stdout=stream, stderr=subprocess.DEVNULL, timeout=300, check=False,
        )
        if saved.returncode:
            raise RuntimeError("Docker could not export the selected local image")
        stream.seek(0)
        verify_export(stream, manifest_digest, config_digest)
