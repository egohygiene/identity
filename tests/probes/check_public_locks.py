#!/usr/bin/env python3
# Copyright 2027 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Check this public repository's registry pins against OSV without sending lockfiles."""

import hashlib
import json
from pathlib import Path
import re
import tomllib
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
LOCKS = ["Cargo.lock", "renderer/pnpm-lock.yaml", "experience/pnpm-lock.yaml"]


def packages(locks):
    for row in tomllib.loads(locks["Cargo.lock"].decode())["package"]:
        if "source" not in row:
            continue
        if row["source"] != "registry+https://github.com/rust-lang/crates.io-index":
            raise ValueError("unexpected package source")
        yield "crates.io", row["name"], row["version"]
    for lock in LOCKS[1:]:
        entries = locks[lock].decode().split("\npackages:\n", 1)[1].split("\nsnapshots:\n")[0]
        found = 0
        for line in entries.splitlines():
            if not re.match(r"^  \S", line):
                continue
            match = re.fullmatch(r"  '?(@?[\w./-]+)@([\w.+-]+)'?:", line)
            if not match:
                raise ValueError("unrecognized pnpm package key")
            found += 1
            yield "npm", *match.groups()
        if not found:
            raise ValueError("missing pnpm packages")


def main():
    locks = {name: (ROOT / name).read_bytes() for name in LOCKS}
    pins = sorted(set(packages(locks)))
    queries = [{"package": {"ecosystem": eco, "name": name}, "version": version}
               for eco, name, version in pins]
    request = urllib.request.Request("https://api.osv.dev/v1/querybatch",
                                     data=json.dumps({"queries": queries}).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=45) as response:
        results = json.loads(response.read(4_000_000))["results"]
    if len(results) != len(pins) or any(not isinstance(r, dict) or set(r) - {"vulns"} for r in results):
        raise ValueError("incomplete or paginated OSV response")
    hits = [pin for pin, result in zip(pins, results, strict=True) if result.get("vulns")]
    if any((ROOT / name).read_bytes() != data for name, data in locks.items()):
        raise ValueError("lockfile changed during query")
    print(json.dumps({"locks": {name: hashlib.sha256(data).hexdigest() for name, data in locks.items()},
                      "checked": len(results), "matchesNeedingReview": hits}))
    if hits:
        raise SystemExit("Review matching versions before selecting a release.")


if __name__ == "__main__":
    main()
