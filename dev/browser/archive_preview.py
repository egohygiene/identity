#!/usr/bin/env python3
# Copyright 2027 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Retain the exact reviewed local site, including hidden files, in the browser evidence."""

from pathlib import Path
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from package_public_brand_kit import source_files, write_archive


def retain(site, output):
    if output.exists() or output.is_symlink() or output.is_relative_to(site):
        raise ValueError("preview archive needs a fresh path outside the site")
    files = source_files(site)
    records = [{"path": file.relative_to(site).as_posix()} for file in files]
    write_archive(output, site, records)
    with zipfile.ZipFile(output) as bundle:
        names = ["identity-brand-kit/" + record["path"] for record in records]
        if bundle.namelist() != names or any(bundle.read(name) != file.read_bytes()
                                           for name, file in zip(names, files, strict=True)):
            raise ValueError("archived preview differs from verified site")


if __name__ == "__main__":
    retain(Path(sys.argv[1]).resolve(strict=True), Path(sys.argv[2]).absolute())
