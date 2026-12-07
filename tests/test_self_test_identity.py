# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Installed self-test failure controls must preserve destinations and redact reports."""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("identity_installed_self_test", ROOT / "scripts/self_test_identity.py")
assert SPEC and SPEC.loader
health = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(health)


class InstalledSelfTestControls(unittest.TestCase):
    def test_fixture_paths_and_digests_are_checked_before_materialization(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            content = "canonical synthetic bytes\n"
            digest = hashlib.sha256(content.encode()).hexdigest()
            for path, expected in [
                (".identity/../escape", digest),
                ("/absolute", digest),
                (".identity\\escape", digest),
                (".identity/source", "0" * 64),
            ]:
                with self.subTest(path=path, expected=expected):
                    with self.assertRaises(health.SelfTestFailure):
                        health.materialize_fixture(root, {path: {"content": content, "sha256": expected}})
                    self.assertEqual(list(root.iterdir()), [])
            inventory = health.materialize_fixture(root, {".identity/source": {"content": content, "sha256": digest}})
            self.assertEqual(inventory["source"]["sha256"], digest)
            self.assertEqual((root / ".identity/source").read_bytes(), content.encode())

    def test_existing_destination_is_never_reused_or_cleaned(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            destination = root / "existing"
            destination.mkdir()
            (destination / "notes").write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                health.run_self_test(Path(sys.executable), destination, {}, "test", "test")
            self.assertEqual((destination / "notes").read_bytes(), b"keep")
            self.assertEqual(list(destination.iterdir()), [destination / "notes"])
            self.assertFalse((destination / "self-test-report.json").exists())

    def test_wrong_executable_writes_failed_receipt_without_private_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            destination = root / "probe"
            with contextlib.redirect_stderr(io.StringIO()):
                result = health.run_self_test(Path(sys.executable), destination, {}, "not-identity", "test")
            self.assertEqual(result, 1)
            content = (destination / "self-test-report.json").read_text()
            report = json.loads(content)
            self.assertEqual(report["status"], "failed")
            self.assertIn("disagrees", report["failure"])
            self.assertEqual(report["binarySha256"], hashlib.sha256(Path(sys.executable).resolve().read_bytes()).hexdigest())
            self.assertNotIn(str(root), content)
            self.assertNotIn(str(Path(sys.executable)), content)
            self.assertFalse((destination / ".identity").exists())
            self.assertFalse((destination / "synthetic-v1").exists())

    def test_child_timeout_and_output_limits_are_real_failures(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaisesRegex(health.SelfTestFailure, "timed out"):
                health.run_bounded(
                    [sys.executable, "-I", "-S", "-c", "import time; time.sleep(5)"],
                    cwd=root, environment=os.environ.copy(), timeout=0.05,
                )
            with self.assertRaisesRegex(health.SelfTestFailure, "output limit"):
                health.run_bounded(
                    [sys.executable, "-I", "-S", "-c", "print('x' * 70000)"],
                    cwd=root, environment=os.environ.copy(),
                )
            self.assertEqual(list(root.iterdir()), [])

    def test_selected_interpreter_survives_changed_cwd_and_preserves_parent_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            child_root = root / "consumer"
            child_root.mkdir()
            probe = health.InstalledProbe(Path(sys.executable), root, "test")
            script = "import json,os; print(json.dumps(os.environ['IDENTITY_PYTHON']))"
            with mock.patch.dict(os.environ, {"IDENTITY_PYTHON": "./relative-python"}):
                result = probe.run("selected-interpreter", ["-I", "-S", "-c", script], cwd=child_root)
                self.assertEqual(json.loads(result.stdout), str(Path(sys.executable).resolve()))
                self.assertEqual(os.environ["IDENTITY_PYTHON"], "./relative-python")
                missing = probe.run("explicit-missing", ["-I", "-S", "-c", script],
                                    cwd=child_root, missing_python=True)
                self.assertEqual(json.loads(missing.stdout), str(root / "deliberately-absent-python"))
                self.assertEqual(os.environ["IDENTITY_PYTHON"], "./relative-python")


if __name__ == "__main__":
    unittest.main()
