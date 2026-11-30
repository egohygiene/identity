# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Closed release-plan and scheduling checks; no target is built or qualified."""

from __future__ import annotations

import copy
import errno
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
try:
    specification = importlib.util.spec_from_file_location("release_targets", SCRIPTS / "release_targets.py")
    release_targets = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(release_targets)
finally:
    sys.path.pop(0)


class ReleaseTargetTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="identity release µ ")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "release").mkdir()
        self.path = self.root / "release/targets.json"
        self.plan = json.loads((ROOT / "release/targets.json").read_text(encoding="utf-8"))
        self.write(self.plan)

    def write(self, plan):
        self.path.write_text(json.dumps(plan), encoding="utf-8")

    def test_complete_plan_is_read_only_and_preserves_unknown_prerequisite_minima(self):
        before = self.path.read_bytes()
        plan = release_targets.load_targets(self.root)
        self.assertEqual(len(plan["targets"]), 8)
        self.assertEqual(sum(row["cohort"] == "primary" for row in plan["targets"]), 4)
        for row in plan["targets"]:
            self.assertEqual(row["status"], "planned")
            self.assertIsNone(row["runtime"]["minimumOS"])
            self.assertIsNone(row["runtime"]["minimumLibc"])
            self.assertEqual(row["runtime"]["pythonMinimum"], "3.11")
            self.assertFalse(row["runtime"]["pythonBundled"])
            self.assertEqual(set(row["runtime"]["pythonRequiredFor"]),
                             {"v1-init", "v1-source-preflight"})
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual([p.name for p in (self.root / "release").iterdir()], ["targets.json"])

    def test_schema_and_closed_structure_are_required(self):
        cases = []
        for key, value in (("schema", "identity.release-targets/v2"), ("unexpected", True)):
            plan = copy.deepcopy(self.plan)
            plan[key] = value
            cases.append(plan)
        for location in ("target", "runtime"):
            plan = copy.deepcopy(self.plan)
            obj = plan["targets"][0] if location == "target" else plan["targets"][0]["runtime"]
            obj["unexpected"] = "not an extension"
            cases.append(plan)
        plan = copy.deepcopy(self.plan)
        del plan["targets"][0]["runtime"]["minimumOS"]
        cases.append(plan)
        cases.extend([[], {"schema": self.plan["schema"], "targets": None}])
        for plan in cases:
            with self.subTest(plan=type(plan).__name__):
                self.write(plan)
                with self.assertRaises(release_targets.ReleaseTargetError):
                    release_targets.load_targets(self.root)

    def test_missing_duplicate_and_unknown_target_identities_fail(self):
        missing = copy.deepcopy(self.plan)
        missing["targets"].pop()
        duplicate = copy.deepcopy(self.plan)
        duplicate["targets"][-1] = copy.deepcopy(duplicate["targets"][0])
        unknown = copy.deepcopy(self.plan)
        unknown["targets"][0]["rustTarget"] = "mips-unknown-linux-gnu"
        for plan in (missing, duplicate, unknown):
            self.write(plan)
            with self.assertRaises(release_targets.ReleaseTargetError):
                release_targets.load_targets(self.root)

    def test_target_architecture_archive_binary_and_runner_bindings_cannot_be_mixed(self):
        for key, value in (
            ("id", "../arbitrary"),
            ("os", "windows"),
            ("architecture", "x86_64"),
            ("abi", "gnu"),
            ("cohort", "expansion"),
            ("archiveFormat", "zip"),
            ("binaryName", "identity.exe"),
            ("runnerLabel", "macos-15-intel"),
            ("runnerLabel", "macos-15-large"),
            ("runnerLabel", None),
        ):
            plan = copy.deepcopy(self.plan)
            plan["targets"][0][key] = value
            self.write(plan)
            with self.subTest(key=key, value=value), self.assertRaises(release_targets.ReleaseTargetError):
                release_targets.load_targets(self.root)

    def test_static_plan_cannot_supply_passed_support_or_hide_python_prerequisites(self):
        for key, value in (
            ("status", "passed"),
            ("pythonMinimum", "3.9"),
            ("pythonBundled", True),
            ("pythonRequiredFor", ["all-cli-commands"]),
            ("pythonRequiredFor", ["v1-init", "v1-init"]),
            ("minimumOS", ""),
            ("minimumOS", " 15 "),
            ("minimumOS", "15\nsecret"),
            ("minimumLibc", "glibc 2.39"),
        ):
            plan = copy.deepcopy(self.plan)
            obj = plan["targets"][0] if key == "status" else plan["targets"][0]["runtime"]
            obj[key] = value
            self.write(plan)
            with self.subTest(key=key), self.assertRaises(release_targets.ReleaseTargetError):
                release_targets.load_targets(self.root)

    def test_nonstandard_duplicate_malformed_deep_and_oversized_json_fail(self):
        cases = [
            b'{"schema":"identity.release-targets/v1","schema":"identity.release-targets/v1","targets":[]}',
            b'{"schema":NaN,"targets":[]}',
            b"{",
            b"\xff",
            b"[" * 4000 + b"]" * 4000,
            b" " * (release_targets.MAX_CONFIG_BYTES + 1),
        ]
        for data in cases:
            self.path.write_bytes(data)
            with self.subTest(size=len(data)), self.assertRaises(release_targets.ReleaseTargetError):
                release_targets.load_targets(self.root)

    def test_schema_minimum_patterns_match_reader_including_strict_end_and_unicode_trim(self):
        # Exercise the schema's actual search-pattern semantics without claiming
        # a complete JSON Schema implementation or adding a runtime dependency.
        schema = json.loads((ROOT / "release/targets.schema.json").read_text(encoding="utf-8"))
        cases = [
            (None, True), ("15", True), ("15 alpha 2", True), ("å", True),
            ("", False), (" ", False), ("\t", False), ("\u3000", False),
            (" 15", False), ("15 ", False), ("15\n", False),
            ("15\nsecret", False), ("15\0", False), ("\u008515", False),
            ("15\u0085", False), ("\u00a015", False), ("15\u3000", False),
            ("\u200b15", True), ("15\u0085inside", True),
            ("a" * 128, True), ("a" * 129, False),
        ]
        linux_index = next(index for index, row in enumerate(self.plan["targets"])
                           if row["rustTarget"] == "x86_64-unknown-linux-gnu")
        for field in ("minimumOS", "minimumLibc"):
            rule = schema["$defs"]["runtime"]["properties"][field]
            for value, expected in cases:
                with self.subTest(field=field, value=repr(value)):
                    schema_field_allows = value is None or (
                        isinstance(value, str)
                        and rule["minLength"] <= len(value) <= rule["maxLength"]
                        and re.search(rule["pattern"], value) is not None
                    )
                    plan = copy.deepcopy(self.plan)
                    plan["targets"][linux_index]["runtime"][field] = value
                    self.write(plan)
                    try:
                        release_targets.load_targets(self.root)
                        reader_allows = True
                    except release_targets.ReleaseTargetError:
                        reader_allows = False
                    self.assertEqual(schema_field_allows, expected)
                    self.assertEqual(reader_allows, expected)

    def test_schema_nonlinux_libc_constraint_matches_reader_without_restricting_linux(self):
        schema = json.loads((ROOT / "release/targets.schema.json").read_text(encoding="utf-8"))
        branches = {
            branch["properties"]["rustTarget"]["const"]: branch["properties"]
            for branch in schema["$defs"]["target"]["oneOf"]
        }
        for index, row in enumerate(self.plan["targets"]):
            constraint = branches[row["rustTarget"]].get("runtime", {}).get(
                "properties", {}).get("minimumLibc")
            self.assertEqual(constraint, None if row["os"] == "linux" else {"const": None})
            for value in (None, "glibc 2.39", "musl 1.2"):
                with self.subTest(target=row["rustTarget"], value=value):
                    schema_branch_allows = constraint is None or value == constraint["const"]
                    plan = copy.deepcopy(self.plan)
                    plan["targets"][index]["runtime"]["minimumLibc"] = value
                    self.write(plan)
                    try:
                        release_targets.load_targets(self.root)
                        reader_allows = True
                    except release_targets.ReleaseTargetError:
                        reader_allows = False
                    self.assertEqual(schema_branch_allows, reader_allows)
                    self.assertEqual(reader_allows, row["os"] == "linux" or value is None)

    def test_lookup_is_exact_and_returns_independent_data(self):
        row = release_targets.get_target(self.root, "x86_64-unknown-linux-gnu")
        self.assertEqual(row["id"], "linux-x86_64-gnu")
        row["status"] = "passed"
        self.assertEqual(release_targets.get_target(self.root, "x86_64-unknown-linux-gnu")["status"], "planned")
        for target in ("linux-x86_64-gnu", "x86_64-unknown-linux-gnu ", None):
            with self.subTest(target=target), self.assertRaises(release_targets.ReleaseTargetError):
                release_targets.get_target(self.root, target)

    def test_archive_names_keep_plain_semver_and_historical_linux_spelling(self):
        linux = release_targets.get_target(self.root, "x86_64-unknown-linux-gnu")
        windows = release_targets.get_target(self.root, "x86_64-pc-windows-msvc")
        self.assertEqual(release_targets.artifact_filename(linux, "1.0.0"),
                         "identity-1.0.0-linux-x86_64-gnu.tar.gz")
        self.assertEqual(release_targets.artifact_filename(windows, "1.2.3-rc.1+build.7"),
                         "identity-1.2.3-rc.1+build.7-windows-x86_64-msvc.zip")
        for version in ("v1.0.0", "../1.0.0", "1.0.0/x", "1.0.0\\x", "", None):
            with self.subTest(version=version), self.assertRaises(release_targets.ReleaseTargetError):
                release_targets.artifact_filename(linux, version)
        linux["id"] = "../output"
        with self.assertRaises(release_targets.ReleaseTargetError):
            release_targets.artifact_filename(linux, "1.0.0")

    def test_primary_matrix_has_documented_standard_runners_and_no_support_claims(self):
        matrix = release_targets.workflow_matrix(self.root)
        rows = matrix["include"]
        self.assertEqual(len(rows), 4)
        self.assertEqual({row["target"]: row["runner"] for row in rows}, {
            "aarch64-apple-darwin": "macos-15",
            "x86_64-apple-darwin": "macos-15-intel",
            "x86_64-unknown-linux-gnu": "ubuntu-24.04",
            "x86_64-pc-windows-msvc": "windows-2025",
        })
        self.assertEqual([row["target"] for row in rows], sorted(row["target"] for row in rows))
        for row in rows:
            self.assertEqual(set(row), {"target", "runner", "target_id", "archive_format", "binary_name"})
        for cohort in ("expansion", "all", [], None):
            with self.subTest(cohort=cohort), self.assertRaises(release_targets.ReleaseTargetError):
                release_targets.workflow_matrix(self.root, cohort)

    def test_actual_cli_validates_and_emits_only_expected_matrix_json(self):
        command = [sys.executable, str(SCRIPTS / "release_targets.py")]
        before = self.path.read_bytes()
        valid = subprocess.run(command + ["validate", "--repository-root", str(self.root)],
                               capture_output=True, text=True, check=False)
        self.assertEqual(valid.returncode, 0, valid.stderr)
        self.assertIn("8 planned rows", valid.stdout)
        matrix = subprocess.run(command + ["matrix", "--repository-root", str(self.root), "--cohort", "primary"],
                                capture_output=True, text=True, check=False)
        self.assertEqual(matrix.returncode, 0, matrix.stderr)
        self.assertEqual(json.loads(matrix.stdout), release_targets.workflow_matrix(self.root))
        blocked = subprocess.run(command + ["matrix", "--repository-root", str(self.root), "--cohort", "expansion"],
                                 capture_output=True, text=True, check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertEqual(blocked.stdout, "")
        self.assertEqual(self.path.read_bytes(), before)

    def test_linked_configuration_is_refused_when_host_supports_links(self):
        retained = self.path.with_name("retained.json")
        self.path.rename(retained)
        try:
            self.path.symlink_to(retained.name)
        except NotImplementedError:
            self.skipTest("host does not implement symlinks")
        except OSError as error:
            if error.errno in {errno.EPERM, errno.EACCES, errno.ENOSYS, getattr(errno, "ENOTSUP", errno.ENOSYS)} or getattr(error, "winerror", None) in {1, 50, 1314}:
                self.skipTest("host filesystem or permissions disallow test symlinks")
            raise
        before = retained.read_bytes()
        with self.assertRaises(release_targets.ReleaseTargetError):
            release_targets.load_targets(self.root)
        self.assertEqual(retained.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
