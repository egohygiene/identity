# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT

"""Unit tests for deterministic release-license inventory construction."""

from __future__ import annotations

import importlib.util
import copy
import errno
import json
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
RELEASE_INVENTORY = REPOSITORY_ROOT / "scripts" / "release_inventory.py"


def load_release_inventory_module():
    specification = importlib.util.spec_from_file_location("release_inventory", RELEASE_INVENTORY)
    assert specification is not None and specification.loader is not None
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


class ReleaseInventoryTests(unittest.TestCase):
    def test_inventory_sorts_packages_and_records_missing_licenses(self) -> None:
        release_inventory = load_release_inventory_module()
        result = release_inventory.inventory(
            {
                "packages": [
                    {
                        "name": "zebra",
                        "version": "1.0.0",
                        "source": "registry+https://example.invalid",
                        "license": None,
                    },
                    {
                        "name": "alpha",
                        "version": "2.0.0",
                        "source": None,
                        "license": "MIT",
                    },
                ]
            },
            release_version="1.0.0-rc.1",
        )

        self.assertEqual(result["schema"], "identity.license-inventory/v1")
        self.assertEqual([entry["name"] for entry in result["packages"]], ["alpha", "zebra"])
        self.assertEqual(result["missingLicenseDeclarations"], ["zebra@1.0.0"])
        self.assertEqual(result["packages"][1]["license"], "NOASSERTION")


class TargetReleaseInventoryTests(unittest.TestCase):
    target = "x86_64-unknown-linux-gnu"
    commit = "a" * 40
    root_id = "path+file:///private/source#identity@1.0.0"

    def metadata(self):
        def package(identifier, name, license="MIT", source="registry+https://example.invalid"):
            return {"id": identifier, "name": name, "version": "1.0.0",
                    "source": source, "license": license}
        def dependency(identifier, *kinds):
            return {"name": identifier, "pkg": identifier,
                    "dep_kinds": [{"kind": kind, "target": None} for kind in kinds]}
        return {
            "packages": [
                package(self.root_id, "identity", source=None),
                package("normal", "normal"),
                {**package("proc", "derive"), "targets": [{"kind": ["proc-macro"]}]},
                package("build", "builder"),
                package("build-child", "build-child"),
                package("mixed", "mixed"),
                package("dev", "test-only", license=None),
                package("unselected", "other-platform", license=None),
            ],
            "resolve": {"root": self.root_id, "nodes": [
                {"id": self.root_id, "deps": [
                    dependency("normal", None), dependency("proc", None),
                    dependency("build", "build"), dependency("mixed", "dev", None),
                    dependency("dev", "dev"),
                ]},
                {"id": "normal", "deps": []},
                {"id": "proc", "deps": []},
                {"id": "build", "deps": [dependency("build-child", None)]},
                {"id": "build-child", "deps": []},
                {"id": "mixed", "deps": []},
                {"id": "dev", "deps": []},
                {"id": "unselected", "deps": []},
            ]},
        }

    def result(self, metadata=None, **overrides):
        module = load_release_inventory_module()
        arguments = {"release_version": "1.0.0", "rust_target": self.target,
                     "source_commit": self.commit, **overrides}
        return module.target_inventory(self.metadata() if metadata is None else metadata,
                                       **arguments)

    def test_target_closure_keeps_normal_build_proc_and_mixed_but_excludes_dev_only(self):
        result = self.result()
        self.assertEqual(result["schema"], "identity.target-license-inventory/v1")
        self.assertEqual(result["rustTarget"], self.target)
        self.assertEqual(result["sourceCommit"], self.commit)
        self.assertEqual(result["scope"], "cargo-metadata-normal-build-closure")
        self.assertEqual(result["missingLicenseDeclarations"], [])
        self.assertEqual([package["name"] for package in result["packages"]],
                         ["build-child", "builder", "derive", "identity", "mixed", "normal"])
        self.assertEqual(next(p for p in result["packages"] if p["name"] == "identity")["source"],
                         "workspace")
        self.assertNotIn("/private/", json.dumps(result))
        self.assertNotIn("path+file:", json.dumps(result))

    def test_target_result_is_independent_of_metadata_and_edge_order(self):
        metadata = self.metadata()
        expected = self.result(metadata)
        metadata["packages"].reverse()
        metadata["resolve"]["nodes"].reverse()
        for node in metadata["resolve"]["nodes"]:
            node["deps"].reverse()
        self.assertEqual(self.result(metadata), expected)

    def test_selected_license_absence_or_unresolved_reference_fails(self):
        for license in [None, "", "  ", "NOASSERTION", "NONE", "unknown",
                        "MIT OR LicenseRef-unresolved", "DocumentRef-other:LicenseRef-local"]:
            metadata = self.metadata()
            metadata["packages"][1]["license"] = license
            with self.subTest(license=license), self.assertRaisesRegex(RuntimeError, "license"):
                self.result(metadata)

    def test_unselected_or_dev_only_unknown_licenses_do_not_pollute_target_inventory(self):
        metadata = self.metadata()
        metadata["packages"][-1]["license"] = "NOASSERTION"
        self.assertEqual(len(self.result(metadata)["packages"]), 6)

    def test_duplicate_and_dangling_graph_records_fail_closed(self):
        mutations = [
            lambda d: d["packages"].append(copy.deepcopy(d["packages"][0])),
            lambda d: d["resolve"]["nodes"].append(copy.deepcopy(d["resolve"]["nodes"][0])),
            lambda d: d["resolve"]["nodes"][0]["deps"][0].update(pkg="absent"),
            lambda d: d["resolve"]["nodes"].pop(1),
            lambda d: d["packages"].pop(1),
            lambda d: d["resolve"].update(root="absent"),
        ]
        for index, mutate in enumerate(mutations):
            metadata = self.metadata()
            mutate(metadata)
            with self.subTest(mutation=index), self.assertRaises(RuntimeError):
                self.result(metadata)

    def test_unclassified_or_unsupported_edges_are_not_assumed_normal(self):
        for kinds in [None, [], [{}], [{"kind": "future-kind"}], ["build"]]:
            metadata = self.metadata()
            metadata["resolve"]["nodes"][0]["deps"][0]["dep_kinds"] = kinds
            with self.subTest(kinds=kinds), self.assertRaises(RuntimeError):
                self.result(metadata)

    def test_metadata_root_and_source_binding_requirements_are_explicit(self):
        cases = [[], {"packages": []}, {"packages": [{}], "resolve": None}]
        for metadata in cases:
            with self.subTest(metadata=metadata), self.assertRaises(RuntimeError):
                self.result(metadata)
        for overrides in [{"source_commit": "short"}, {"source_commit": None},
                          {"source_commit": "A" * 40}, {"rust_target": "not-a-triple!"},
                          {"rust_target": None}]:
            with self.subTest(overrides=overrides), self.assertRaises(RuntimeError):
                self.result(**overrides)
        metadata = self.metadata()
        metadata["packages"][0]["version"] = "2.0.0"
        with self.assertRaisesRegex(RuntimeError, "workspace Identity version"):
            self.result(metadata)

    def test_ambiguous_normalized_path_package_identity_is_rejected(self):
        metadata = self.metadata()
        metadata["packages"][1].update(name="identity", source=None)
        with self.assertRaisesRegex(RuntimeError, "ambiguous"):
            self.result(metadata)

    def test_graph_budgets_fail_before_unbounded_traversal(self):
        module = load_release_inventory_module()
        with mock.patch.object(module, "MAX_PACKAGES", 1):
            with self.assertRaisesRegex(RuntimeError, "excessive"):
                module.target_inventory(self.metadata(), release_version="1.0.0",
                                        rust_target=self.target, source_commit=self.commit)
        with mock.patch.object(module, "MAX_DEPENDENCY_EDGES", 1):
            with self.assertRaisesRegex(RuntimeError, "budget"):
                module.target_inventory(self.metadata(), release_version="1.0.0",
                                        rust_target=self.target, source_commit=self.commit)

    def test_target_cargo_command_filters_offline_while_legacy_command_is_unchanged(self):
        module = load_release_inventory_module()
        completed = subprocess.CompletedProcess([], 0, stdout=json.dumps(self.metadata()), stderr="")
        with mock.patch.object(module.subprocess, "run", return_value=completed) as run:
            module.cargo_metadata(Path("."))
            self.assertEqual(run.call_args.args[0],
                             ["cargo", "metadata", "--locked", "--format-version", "1"])
            self.assertNotIn("timeout", run.call_args.kwargs)
            module.cargo_metadata(Path("."), rust_target=self.target)
            self.assertEqual(run.call_args.args[0], [
                "cargo", "metadata", "--locked", "--format-version", "1",
                "--offline", "--filter-platform", self.target])
            self.assertEqual(run.call_args.kwargs["timeout"], 120)

    def repository_modules(self):
        targets = types.ModuleType("release_targets")
        targets.get_target = lambda root, target: {"rustTarget": target}
        versions = types.ModuleType("verify_release")
        versions.package_version = lambda root: "1.0.0"
        versions.renderer_version = lambda root: "1.0.0"
        return {"release_targets": targets, "verify_release": versions}

    def test_source_is_rechecked_after_metadata_and_dirty_source_prevents_cargo(self):
        module = load_release_inventory_module()
        calls = []
        def git(root, *arguments):
            calls.append(arguments)
            return self.commit if arguments[0] == "rev-parse" else ""
        with mock.patch.dict(sys.modules, self.repository_modules()), \
             mock.patch.object(module, "_git_source", side_effect=git), \
             mock.patch.object(module, "cargo_metadata", return_value=self.metadata()) as cargo:
            result = module.target_repository_inventory(
                Path("."), rust_target=self.target, source_commit=self.commit)
            self.assertEqual(result["sourceCommit"], self.commit)
            self.assertEqual([call[0] for call in calls],
                             ["rev-parse", "status", "rev-parse", "status"])
            cargo.assert_called_once_with(Path("."), rust_target=self.target)

        def dirty_git(root, *arguments):
            return self.commit if arguments[0] == "rev-parse" else " M Cargo.lock"
        with mock.patch.dict(sys.modules, self.repository_modules()), \
             mock.patch.object(module, "_git_source", side_effect=dirty_git), \
             mock.patch.object(module, "cargo_metadata") as cargo:
            with self.assertRaisesRegex(RuntimeError, "unchanged tracked"):
                module.target_repository_inventory(
                    Path("."), rust_target=self.target, source_commit=self.commit)
            cargo.assert_not_called()

        heads = iter([self.commit, "b" * 40])
        def changed_git(root, *arguments):
            return next(heads) if arguments[0] == "rev-parse" else ""
        with mock.patch.dict(sys.modules, self.repository_modules()), \
             mock.patch.object(module, "_git_source", side_effect=changed_git), \
             mock.patch.object(module, "cargo_metadata", return_value=self.metadata()):
            with self.assertRaisesRegex(RuntimeError, "expected commit"):
                module.target_repository_inventory(
                    Path("."), rust_target=self.target, source_commit=self.commit)

    def test_unpaired_versions_fail_before_cargo(self):
        module = load_release_inventory_module()
        modules = self.repository_modules()
        modules["verify_release"].renderer_version = lambda root: "2.0.0"
        git = lambda root, *arguments: self.commit if arguments[0] == "rev-parse" else ""
        with mock.patch.dict(sys.modules, modules), \
             mock.patch.object(module, "_git_source", side_effect=git), \
             mock.patch.object(module, "cargo_metadata") as cargo:
            with self.assertRaisesRegex(RuntimeError, "paired"):
                module.target_repository_inventory(
                    Path("."), rust_target=self.target, source_commit=self.commit)
            cargo.assert_not_called()

    def test_new_target_output_is_deterministic_and_never_clobbers_existing_file(self):
        module = load_release_inventory_module()
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary).resolve() / "new" / "licenses.json"
            module.write_target_inventory(output, self.result())
            expected = (json.dumps(self.result(), indent=2, sort_keys=True) + "\n").encode()
            self.assertEqual(output.read_bytes(), expected)
            with self.assertRaisesRegex(RuntimeError, "already exists"):
                module.write_target_inventory(output, {"replacement": True})
            self.assertEqual(output.read_bytes(), expected)

    def test_target_output_refuses_links_without_touching_targets(self):
        module = load_release_inventory_module()
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary).resolve()
            retained = parent / "retained"
            retained.mkdir()
            link = parent / "alias"
            try:
                link.symlink_to(retained, target_is_directory=True)
            except NotImplementedError:
                self.skipTest("host does not implement symbolic links")
            except OSError as error:
                if error.errno in {errno.EPERM, errno.EACCES, errno.ENOSYS,
                                   getattr(errno, "ENOTSUP", errno.ENOSYS)} or \
                   getattr(error, "winerror", None) in {1, 50, 1314}:
                    self.skipTest("host does not permit test symbolic links")
                raise
            with self.assertRaisesRegex(RuntimeError, "links or reparse"):
                module.write_target_inventory(link / "licenses.json", self.result())
            self.assertEqual(list(retained.iterdir()), [])

    def test_reparse_point_attributes_fail_before_output_on_any_test_host(self):
        module = load_release_inventory_module()
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary).resolve()
            output = parent / "licenses.json"
            original_lstat = Path.lstat
            def attributes(path, *arguments, **options):
                if path == parent:
                    return types.SimpleNamespace(
                        st_mode=module.stat.S_IFDIR, st_file_attributes=1024)
                return original_lstat(path, *arguments, **options)
            with mock.patch.object(module.stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024,
                                   create=True), mock.patch.object(Path, "lstat", attributes):
                with self.assertRaisesRegex(RuntimeError, "links or reparse"):
                    module.write_target_inventory(output, self.result())
            self.assertFalse(output.exists())

    def test_target_records_refuse_local_or_credential_bearing_source_urls(self):
        for value in ["git+file:///private/repository", "path+/private/repository",
                      "registry+https://secret@example.invalid/index",
                      "git+https://example.invalid/repository?token=private",
                      "registry+https://example.invalid/index?token=private",
                      "not-a-remote-source"]:
            metadata = self.metadata()
            metadata["packages"][1]["source"] = value
            with self.subTest(source=value), self.assertRaisesRegex(RuntimeError, "source"):
                self.result(metadata)
        metadata = self.metadata()
        metadata["packages"][1]["source"] = (
            "git+https://example.invalid/repository?rev=abcdef#" + "b" * 40)
        self.assertIn("git+https://", self.result(metadata)["packages"][-1]["source"])

    def test_namespace_mode_uses_relative_version_target_imports_without_admission(self):
        module = load_release_inventory_module()
        modules = self.repository_modules()
        modules = {"scripts." + key: value for key, value in modules.items()}
        namespace = types.ModuleType("scripts")
        namespace.__path__ = []
        modules["scripts"] = namespace
        modules["scripts.verify_release_admission"] = None
        modules["verify_release_admission"] = None
        git = lambda root, *arguments: self.commit if arguments[0] == "rev-parse" else ""
        with mock.patch.object(module, "__package__", "scripts"), \
             mock.patch.dict(sys.modules, modules), \
             mock.patch.object(module, "_git_source", side_effect=git), \
             mock.patch.object(module, "cargo_metadata", return_value=self.metadata()):
            self.assertEqual(module.target_repository_inventory(
                Path("."), rust_target=self.target, source_commit=self.commit)["rustTarget"],
                self.target)

    def test_local_git_reader_uses_bounded_argv_and_disables_replacement_objects(self):
        module = load_release_inventory_module()
        completed = subprocess.CompletedProcess([], 0, stdout=self.commit + "\n", stderr="")
        with mock.patch.object(module.subprocess, "run", return_value=completed) as run:
            root = Path("repository")
            self.assertEqual(module._git_source(root, "rev-parse", "--verify",
                                                "HEAD^{commit}"), self.commit)
            self.assertEqual(run.call_args.args[0],
                             ["git", "-C", str(root), "rev-parse", "--verify", "HEAD^{commit}"])
            self.assertEqual(run.call_args.kwargs["timeout"], 60)
            self.assertEqual(run.call_args.kwargs["env"]["GIT_NO_REPLACE_OBJECTS"], "1")
            self.assertEqual(run.call_args.kwargs["env"]["GIT_TERMINAL_PROMPT"], "0")

    def test_selected_original_source_is_typed_before_workspace_normalization(self):
        for value in [False, 0, "", [], {}, "workspace"]:
            metadata = self.metadata()
            metadata["packages"][1]["source"] = value
            with self.subTest(source=value), self.assertRaisesRegex(RuntimeError, "source"):
                self.result(metadata)
        metadata = self.metadata()
        del metadata["packages"][1]["source"]
        with self.assertRaisesRegex(RuntimeError, "declared source"):
            self.result(metadata)
        metadata = self.metadata()
        metadata["packages"][1]["source"] = None
        result = self.result(metadata)
        self.assertEqual(next(p for p in result["packages"] if p["name"] == "normal")["source"],
                         "workspace")


if __name__ == "__main__":
    unittest.main()
