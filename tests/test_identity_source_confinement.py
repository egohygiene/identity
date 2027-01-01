# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT

"""Confined JSON regressions for the public standalone validator.

These controls exercise malformed input through both the library and installed
script interfaces. They create disposable fictional consumers only.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts/validate_identity.py"
FIXTURE = ROOT / "tests/fixtures/v1/valid/minimal"
SPEC = importlib.util.spec_from_file_location("confined_identity_validator", VALIDATOR)
assert SPEC is not None and SPEC.loader is not None
validator = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = validator
SPEC.loader.exec_module(validator)


def inventory(root: Path) -> dict[str, bytes]:
    """Include all fixture files so a read-only failure cannot hide output writes."""

    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*") if path.is_file()
    }


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def refresh_digests(root: Path) -> None:
    path = root / ".identity/identity.json"
    project = json.loads(path.read_text(encoding="utf-8"))
    for layer in project["layers"]:
        layer["sha256"] = hashlib.sha256((root / layer["tokens"]).read_bytes()).hexdigest()
    write_json(path, project)


class ConfinedSourceJsonTests(unittest.TestCase):
    def test_oversized_source_has_a_stable_read_only_cli_envelope(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "consumer"
            shutil.copytree(FIXTURE, root)
            path = root / ".identity/identity.json"
            path.write_bytes(b"{" + b" " * validator.MAX_SOURCE_FILE_BYTES + b"}")
            before = inventory(root)
            for snapshot in (False, True):
                args = [sys.executable, "-I", "-S", str(VALIDATOR),
                        "--repository-root", str(root), "--format", "json"]
                if snapshot:
                    args.append("--snapshot")
                result = subprocess.run(args, capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, 1, result.stderr)
                envelope = json.loads(result.stdout)
                self.assertFalse(envelope["valid"])
                self.assertTrue(any(item["code"] == "IDN1001" for item in envelope["diagnostics"]))
                self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(inventory(root), before)
            self.assertFalse((root / "assets/identity").exists())

    def test_snapshot_budgets_count_distinct_reads_and_preserve_the_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            first, second = root / "first", root / "second"
            first.write_bytes(b"12345678")
            second.write_bytes(b"12345")
            with mock.patch.object(validator, "MAX_SOURCE_FILE_BYTES", 8), \
                    mock.patch.object(validator, "MAX_SOURCE_TOTAL_BYTES", 12):
                snapshot = validator.SourceSnapshot(root)
                self.assertEqual(snapshot.read(first), b"12345678")
                snapshot.read(first)  # Verification reads do not consume another budget.
                before = snapshot.as_dict()
                with self.assertRaisesRegex(OSError, "total byte limit"):
                    snapshot.read(second)
                self.assertEqual(snapshot.as_dict(), before)
                self.assertEqual(snapshot.total_bytes, 8)
            with mock.patch.object(validator, "MAX_SOURCE_FILES", 1):
                snapshot = validator.SourceSnapshot(root)
                snapshot.read(first)
                with self.assertRaisesRegex(OSError, "file limit"):
                    snapshot.read(second)
                self.assertEqual(set(snapshot.files), {"first"})

    def test_non_snapshot_source_reads_also_enforce_the_file_budget(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "source"
            path.write_bytes(b"x" * 9)
            with mock.patch.object(validator, "MAX_SOURCE_FILE_BYTES", 8):
                with self.assertRaisesRegex(OSError, "byte limit"):
                    validator.read_source_bytes(path)

    def test_numeric_constants_and_overflow_are_diagnostics_not_values(self) -> None:
        for value in ("NaN", "Infinity", "-Infinity", "1e9999", "-1e9999", "9" * 5000):
            with self.subTest(value=value[:20]), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary) / "consumer"
                shutil.copytree(FIXTURE, root)
                path = root / ".identity/overrides/product.tokens.json"
                document = json.loads(path.read_text(encoding="utf-8"))
                # Insert a real declared number token, not an unrelated schema error.
                document["confined-number"] = {"$type": "number", "$value": "REPLACE_NUMERIC_VALUE"}
                encoded = json.dumps(document).replace('"REPLACE_NUMERIC_VALUE"', value)
                path.write_text(encoded, encoding="utf-8")
                refresh_digests(root)
                before = inventory(root)
                for snapshot in (False, True):
                    diagnostics = (
                        validator.validate_snapshot(root)[0] if snapshot
                        else validator.validate_identity(root)
                    )
                    self.assertTrue(any(item.code == "IDN1001" for item in diagnostics))
                self.assertEqual(inventory(root), before)

    def test_deep_or_huge_json_has_a_stable_cli_envelope(self) -> None:
        inputs = (
            '{"nested":' + "[" * 1500 + "0" + "]" * 1500 + "}",
            '{"nested":' + "[" * 200 + "0" + "]" * 200 + "}",
            '{"number":' + "9" * 5000 + "}",
        )
        for raw in inputs:
            with self.subTest(prefix=raw[:30]), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary) / "consumer"
                shutil.copytree(FIXTURE, root)
                (root / ".identity/identity.json").write_text(raw, encoding="utf-8")
                before = inventory(root)
                for snapshot in (False, True):
                    args = [
                        sys.executable, str(VALIDATOR), "--repository-root", str(root),
                        "--format", "json",
                    ]
                    if snapshot:
                        args.append("--snapshot")
                    result = subprocess.run(
                        args, capture_output=True, text=True, timeout=30, check=False,
                    )
                    self.assertEqual(result.returncode, 1, result.stderr)
                    envelope = json.loads(result.stdout)
                    self.assertFalse(envelope["valid"])
                    self.assertTrue(any(
                        item["code"] == "IDN1001" for item in envelope["diagnostics"]
                    ))
                    self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(inventory(root), before)

    def test_finite_numbers_and_moderate_nesting_remain_valid_json(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "ordinary.json"
            path.write_text(
                '{"finite":[-1,18446744073709551615,1e308,1e-300],"nested":'
                + "[" * 20 + "0" + "]" * 20 + "}", encoding="utf-8",
            )
            diagnostics = []
            self.assertIsNotNone(validator.load_json(path, "ordinary.json", diagnostics))
            self.assertEqual(diagnostics, [])

    def test_token_and_group_metadata_types_match_the_curated_schema(self) -> None:
        invalid = (
            ("$description", False), ("$description", []),
            ("$deprecated", 1), ("$deprecated", {}), ("$deprecated", None),
            ("$type", []), ("$type", {}),
        )
        for location in ("token", "group"):
            for field, value in invalid:
                with self.subTest(location=location, field=field, value=value):
                    with tempfile.TemporaryDirectory() as temporary:
                        root = Path(temporary) / "consumer"
                        shutil.copytree(FIXTURE, root)
                        path = root / ".identity/overrides/product.tokens.json"
                        document = json.loads(path.read_text(encoding="utf-8"))
                        token = {"$type": "number", "$value": 3}
                        if location == "token":
                            token[field] = value
                            document["metadata-probe"] = token
                        else:
                            if field == "$type":
                                token.pop("$type")  # Exercise the invalid inherited type too.
                            document["metadata-probe"] = {field: value, "leaf": token}
                        write_json(path, document)
                        refresh_digests(root)
                        before = inventory(root)
                        diagnostics = validator.validate_identity(root)
                        expected = "IDN1204" if field == "$type" else "IDN1202"
                        self.assertTrue(any(item.code == expected for item in diagnostics))
                        self.assertEqual(inventory(root), before)

    def test_valid_metadata_is_preserved_and_accepted(self) -> None:
        for deprecated in (True, False, "Use the replacement after review."):
            with self.subTest(deprecated=deprecated), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary) / "consumer"
                shutil.copytree(FIXTURE, root)
                path = root / ".identity/overrides/product.tokens.json"
                document = json.loads(path.read_text(encoding="utf-8"))
                document["metadata-probe"] = {
                    "$description": "A supported group.", "$deprecated": deprecated,
                    "leaf": {
                        "$type": "number", "$value": 3,
                        "$description": "A supported token.", "$deprecated": deprecated,
                    },
                }
                write_json(path, document)
                refresh_digests(root)
                before = inventory(root)
                self.assertEqual(validator.validate_identity(root), [])
                self.assertEqual(inventory(root), before)

    def test_dotted_and_nested_keys_cannot_define_the_same_token_path(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "consumer"
            shutil.copytree(FIXTURE, root)
            path = root / ".identity/overrides/product.tokens.json"
            document = json.loads(path.read_text(encoding="utf-8"))
            document["collision.probe"] = {"$type": "number", "$value": 1}
            document["collision"] = {"probe": {"$type": "number", "$value": 2}}
            write_json(path, document)
            refresh_digests(root)
            before = inventory(root)
            diagnostics = validator.validate_identity(root)
            self.assertTrue(any(
                item.code == "IDN1202"
                and "multiple token definitions resolve to collision.probe" in item.message
                for item in diagnostics
            ))
            self.assertEqual(inventory(root), before)


if __name__ == "__main__":
    unittest.main()
