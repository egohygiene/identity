# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Closed-payload and false-readiness regressions; synthetic headers are never run."""

from __future__ import annotations

import errno
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
from types import SimpleNamespace
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import package_release
import release_bundle as bundle
from release_targets import load_targets


def digest(data):
    return hashlib.sha256(data).hexdigest()


def executable_fixture(target):
    machine = 62 if target["architecture"] == "x86_64" else 183
    if target["os"] == "linux":
        data = bytearray(64)
        data[:16] = b"\x7fELF\x02\x01\x01" + b"\0" * 9
        struct.pack_into("<HHIQQQIHHHHHH", data, 16, 2, machine, 1, 0, 0, 0, 0, 64, 0, 0, 0, 0, 0)
        return bytes(data)
    if target["os"] == "macos":
        cpu = 0x01000007 if target["architecture"] == "x86_64" else 0x0100000C
        return struct.pack("<IIIIIIII", 0xFEEDFACF, cpu, 0, 2, 0, 0, 0, 0)
    data = bytearray(512)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 0x3C, 0x80)
    data[0x80:0x84] = b"PE\0\0"
    cpu = 0x8664 if target["architecture"] == "x86_64" else 0xAA64
    struct.pack_into("<HHIIIHH", data, 0x84, cpu, 0, 0, 0, 0, 0xF0, 0x22)
    struct.pack_into("<H", data, 0x98, 0x20B)
    return bytes(data)


class SelectionTests(unittest.TestCase):
    def test_candidate_cannot_impersonate_tag_and_observed_main_is_not_identity(self):
        identity = {"tag": "v1.0.0", "tag_object_sha": "b" * 40, "commit_sha": "a" * 40, "version": "1.0.0"}
        observed = {**identity, "main_sha": "c" * 40}
        self.assertEqual(bundle.normalize_selection(observed), identity)
        with self.assertRaises(bundle.BundleError):
            bundle.normalize_selection(observed, candidate=True)
        candidate = {**identity, "tag": None, "tag_object_sha": None}
        self.assertEqual(bundle.normalize_selection(candidate, candidate=True), candidate)
        with self.assertRaises(bundle.BundleError):
            bundle.normalize_selection(candidate)
        for key in ("commit_sha", "tag_object_sha"):
            bad = {**identity, key: "short"}
            with self.subTest(key=key), self.assertRaises(bundle.BundleError):
                bundle.normalize_selection(bad)

    def test_namespace_import_and_direct_cli_help_do_not_need_an_ambient_scripts_path(self):
        code = f"import sys; sys.path.insert(0, {str(ROOT)!r}); import scripts.release_bundle"
        imported = subprocess.run(
            [sys.executable, "-I", "-c", code], cwd=ROOT,
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(imported.returncode, 0, imported.stderr)
        environment = {**os.environ, "PYTHONPATH": "", "PYTHONNOUSERSITE": "1"}
        help_result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/release_bundle.py"), "--help"],
            cwd=ROOT.parent, env=environment,
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(help_result.returncode, 0, help_result.stderr)
        self.assertIn("assemble", help_result.stdout)

    def test_schema_scalar_patterns_reject_final_newlines_and_non_versions(self):
        schema = json.loads((ROOT / "release/artifact-manifest.schema.json").read_text(encoding="utf-8"))
        cases = (
            (schema["$defs"]["sha"]["pattern"], ("a" * 64,), ("a" * 64 + "\n", "short")),
            (schema["$defs"]["git"]["pattern"], ("b" * 40, "c" * 64), ("b" * 40 + "\n", "short")),
            (schema["$defs"]["selection"]["properties"]["version"]["pattern"],
             ("1.0.0", "1.0.0-rc.1+build.2"), ("not-semver", "1.0.0\n", "v1.0.0")),
            (schema["$defs"]["filename"]["pattern"],
             ("identity-1.0.0-linux-x86_64-gnu.tar.gz",), ("payload\n", "a/../b", "file:stream")),
        )
        for pattern, accepted, rejected in cases:
            for value in accepted:
                with self.subTest(value=value):
                    self.assertIsNotNone(re.search(pattern, value))
            for value in rejected:
                with self.subTest(value=value):
                    self.assertIsNone(re.search(pattern, value))

    def test_junction_directory_is_refused_before_inventory_read(self):
        observed = SimpleNamespace(st_mode=stat.S_IFDIR | 0o755, st_reparse_tag=0xA0000003)
        with mock.patch.object(Path, "lstat", return_value=observed), mock.patch.object(Path, "iterdir") as inventory:
            with self.assertRaisesRegex(bundle.BundleError, "junction"):
                bundle.directory_entries(Path("junction-fixture"))
            inventory.assert_not_called()

    def test_json_duplicate_keys_and_nonfinite_values_are_rejected(self):
        for data in (b'{"a":1,"a":2}', b'[]', '{"a":1}'.encode("utf-16")):
            with self.subTest(data=data), self.assertRaises(bundle.BundleError):
                bundle.parse_json(data, "fixture")
        for value in ("NaN", "Infinity", "-Infinity", "1e9999", "-1e9999"):
            for text in ('{"a":' + value + '}', '{"outer":[{"a":' + value + '}]}'):
                with self.subTest(text=text), self.assertRaisesRegex(bundle.BundleError, "non-finite"):
                    bundle.parse_json(text.encode("utf-8"), "fixture")
        self.assertEqual(
            bundle.parse_json(b'{"outer":[{"a":1.25},{"a":-1e308}]}', "fixture"),
            {"outer": [{"a": 1.25}, {"a": -1e308}]},
        )


@unittest.skipUnless(shutil.which("git"), "release source binding requires Git")
class BundleIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.work = Path(self.temporary.name)
        self.root = self.work / "source"
        self.root.mkdir()
        (self.root / "renderer").mkdir()
        (self.root / "release").mkdir()
        (self.root / "Cargo.toml").write_text('[package]\nname = "identity"\nversion = "1.0.0"\n', encoding="utf-8")
        (self.root / "renderer/package.json").write_text('{"version":"1.0.0"}\n', encoding="utf-8")
        shutil.copyfile(ROOT / "release/targets.json", self.root / "release/targets.json")
        shutil.copyfile(ROOT / "LICENSE", self.root / "LICENSE")
        self.hooks = self.work / "empty-hooks"
        self.hooks.mkdir()
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-qm", "local source fixture")
        self.commit = self.git("rev-parse", "HEAD").strip()
        self.selection = {"tag": "v1.0.0", "tag_object_sha": "b" * 40, "commit_sha": self.commit, "version": "1.0.0"}
        self.targets = [row for row in load_targets(self.root)["targets"] if row["cohort"] == "primary"]
        self.inputs = self.work / "inputs"
        self.inputs.mkdir()
        self.input_files = self.work / "package-inputs"
        self.input_files.mkdir()
        for target in self.targets:
            self.make_package(target)

    def git(self, *arguments):
        env = {
            **os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0", "GIT_AUTHOR_NAME": "Local fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid", "GIT_COMMITTER_NAME": "Local fixture",
            "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
        }
        result = subprocess.run(
            ["git", "-c", "commit.gpgSign=false", "-c", f"core.hooksPath={self.hooks}", "-C", str(self.root), *arguments],
            env=env, check=True, capture_output=True, text=True,
        )
        return result.stdout

    def make_package(self, target, *, candidate=False, destination=None):
        folder = self.input_files / target["id"]
        folder.mkdir(exist_ok=True)
        binary = folder / target["binaryName"]
        binary.write_bytes(executable_fixture(target))
        inventory = folder / "inventory.json"
        inventory.write_bytes(bundle.json_bytes({
            "schema": "identity.target-license-inventory/v1", "releaseVersion": "1.0.0",
            "sourceCommit": self.commit, "rustTarget": target["rustTarget"],
            "scope": "cargo-metadata-normal-build-closure",
            "packages": [{"name": "identity", "version": "1.0.0", "source": "workspace", "license": "MIT"}],
            "missingLicenseDeclarations": [],
        }))
        sbom = folder / "source-scan.spdx.json"
        sbom.write_bytes(bundle.json_bytes({
            "spdxVersion": "SPDX-2.3", "dataLicense": "CC0-1.0", "SPDXID": "SPDXRef-DOCUMENT",
            "name": "synthetic-source-scan", "documentNamespace": "https://example.invalid/spdx/fixture",
            "creationInfo": {"created": "1970-01-01T00:00:00Z", "creators": ["Tool: fixture"]},
            "packages": [],
        }))
        package_release.package_release(
            self.root, binary, target["rustTarget"], "1.0.0", self.commit,
            inventory, sbom, destination or self.inputs / target["id"],
            selection=None if candidate else self.selection,
        )

    def read_receipt(self, target=None):
        target = target or self.targets[0]
        return json.loads((self.inputs / target["id"] / "target-receipt.json").read_text())

    def mutate_receipt(self, mutate, target=None):
        target = target or self.targets[0]
        path = self.inputs / target["id"] / "target-receipt.json"
        value = json.loads(path.read_text())
        mutate(value)
        path.write_bytes(bundle.json_bytes(value))

    def assemble(self, name="bundle", **options):
        destination = self.work / name
        result = bundle.assemble_bundle(self.root, self.selection, self.inputs, destination, **options)
        return destination, result

    def smoke(self, target):
        receipt = self.read_receipt(target)
        mechanism = {"linux": "linux-kernel-process", "macos": "macos-sysctl", "windows": "windows-iswow64process2"}[target["os"]]
        generated = {"sha256": digest(b"synthetic-output-inventory"), "fileCount": 2}
        return {
            "schema": "identity.local-archive-smoke/v1", "releaseVersion": "1.0.0",
            "sourceCommit": self.commit, "rustTarget": target["rustTarget"], "targetId": target["id"],
            "selection": self.selection, "archiveSha256": receipt["archive"]["sha256"],
            "binarySha256": receipt["binary"]["sha256"], "status": "passed",
            "executionKind": "host-matching-local-archive",
            "host": {
                "system": target["os"],
                "processArchitecture": target["architecture"], "hostArchitecture": target["architecture"],
                "architectureSources": {
                    "linux": {"process": "linux-proc-self-exe-elf64", "host": "linux-uname"},
                    "macos": {"process": "macos-platform-machine", "host": "macos-sysctl-hw-optional-arm64"},
                    "windows": {"process": "windows-iswow64process2-process", "host": "windows-iswow64process2-native"},
                }[target["os"]],
                "translation": {"status": "not-detected", "mechanism": mechanism},
                "physicalHardwareAttested": False,
            },
            "commands": [
                {"name": name, "exitCode": 0, "stdoutSha256": digest(b"fixture stdout"), "stderrSha256": digest(b"")}
                for name in ("version", "help", "generate-one", "verify-one", "generate-two", "verify-two")
            ],
            "generation": {"first": generated, "second": generated.copy(), "equal": True},
            "preservation": {"archiveUnchanged": True, "binaryUnchanged": True, "fixtureUnchanged": True},
            "claims": {
                "localArchiveExecution": "passed", "downloadedInstall": "not-run",
                "upgradeRollback": "not-run", "published": "not-run",
            },
        }

    def test_repeatable_closed_payload_checksums_and_matrix_stay_unsupported(self):
        first, manifest = self.assemble("one")
        second, again = self.assemble("two")
        self.assertEqual(manifest, again)
        names = set(path.name for path in first.iterdir())
        self.assertEqual(names, set(manifest["files"]) | {bundle.MANIFEST, bundle.CHECKSUMS})
        self.assertNotIn(bundle.MANIFEST, manifest["files"])
        self.assertNotIn(bundle.CHECKSUMS, manifest["files"])
        expected_sums = "".join(
            f"{digest((first / name).read_bytes())}  {name}\n" for name in sorted(names - {bundle.CHECKSUMS})
        )
        self.assertEqual((first / bundle.CHECKSUMS).read_text(), expected_sums)
        self.assertEqual(
            {p.name: p.read_bytes() for p in first.iterdir()},
            {p.name: p.read_bytes() for p in second.iterdir()},
        )
        self.assertTrue(all(row["supported"] is False and row["availability"] == "not-published" for row in manifest["targets"]))
        self.assertTrue(all(row["evidence"]["publication"] == "not-run" for row in manifest["targets"]))

    def test_missing_extra_and_duplicate_target_directories_fail_before_output(self):
        target = self.targets[0]
        original = self.inputs / target["id"]
        saved = self.work / "temporarily-missing"
        original.rename(saved)
        with self.assertRaises(bundle.BundleError):
            self.assemble("missing")
        saved.rename(original)
        (self.inputs / "unselected-target").mkdir()
        with self.assertRaises(bundle.BundleError):
            self.assemble("extra")
        (self.inputs / "unselected-target").rmdir()
        shutil.copytree(original, self.inputs / "duplicate-copy")
        with self.assertRaises(bundle.BundleError):
            self.assemble("duplicate")
        for name in ("missing", "extra", "duplicate"):
            self.assertFalse((self.work / name).exists())

    def test_mixed_receipt_source_version_selection_or_claims_are_rejected(self):
        target = self.targets[0]
        path = self.inputs / target["id"] / "target-receipt.json"
        original = path.read_bytes()
        cases = [
            lambda r: r.update(sourceCommit="c" * 40),
            lambda r: r.update(releaseVersion="2.0.0"),
            lambda r: r.update(selection={**self.selection, "tag_object_sha": "c" * 40}),
            lambda r: r["claims"].update(published="passed"),
            lambda r: r["claims"].update(nativeExecution="passed"),
            lambda r: r["runtime"].update(pythonBundled=0),
            lambda r: r.update(unexpected="not an implicit extension"),
        ]
        for index, mutate in enumerate(cases):
            path.write_bytes(original)
            self.mutate_receipt(mutate, target)
            with self.subTest(index=index), self.assertRaises(bundle.BundleError):
                self.assemble(f"refused-{index}")
            self.assertFalse((self.work / f"refused-{index}").exists())
        path.write_bytes(original)

    def test_changed_archive_and_extra_hidden_file_are_rejected(self):
        target = self.targets[0]
        receipt = self.read_receipt(target)
        archive = self.inputs / target["id"] / receipt["archive"]["filename"]
        original = archive.read_bytes()
        archive.write_bytes(original + b"changed")
        with self.assertRaises(bundle.BundleError):
            self.assemble("changed")
        archive.write_bytes(original)
        (self.inputs / target["id"] / ".unadvertised").write_text("unexpected")
        with self.assertRaises(bundle.BundleError):
            self.assemble("hidden")

    def test_coherent_archive_rewrite_cannot_replace_source_license_or_runtime_guidance(self):
        target = self.targets[0]
        receipt_path = self.inputs / target["id"] / "target-receipt.json"
        original_receipt = receipt_path.read_bytes()
        receipt = json.loads(original_receipt)
        archive_path = self.inputs / target["id"] / receipt["archive"]["filename"]
        original_archive = archive_path.read_bytes()
        members = {
            name: bundle._member_bytes(original_archive, target, name)
            for name in receipt["members"]
        }
        for member, message in (
            ("LICENSE", "selected source license"),
            ("README.txt", "selected source contract"),
        ):
            changed = {**members, member: members[member] + b"\ncoherent unexpected rewrite\n"}
            rewritten = package_release.archive_bytes(changed, target)
            altered = json.loads(original_receipt)
            altered["archive"].update(bundle.fingerprint(rewritten))
            altered["members"] = package_release.member_inventory(changed, target)
            archive_path.write_bytes(rewritten)
            receipt_path.write_bytes(bundle.json_bytes(altered))
            with self.subTest(member=member), self.assertRaisesRegex(bundle.BundleError, message):
                self.assemble("rewritten-" + member.replace(".", "-"))
        archive_path.write_bytes(original_archive)
        receipt_path.write_bytes(original_receipt)

    def test_present_empty_smoke_sidecar_is_invalid_and_not_silently_omitted(self):
        target = self.targets[0]
        (self.inputs / target["id"] / "local-archive-smoke.json").write_bytes(b"")
        with self.assertRaises(bundle.BundleError):
            self.assemble("empty-provided-smoke")
        self.assertFalse((self.work / "empty-provided-smoke").exists())

    def test_coherent_embedded_inventory_rewrite_cannot_publish_private_or_unresolved_data(self):
        target = self.targets[0]
        receipt_path = self.inputs / target["id"] / "target-receipt.json"
        original_receipt = receipt_path.read_bytes()
        receipt = json.loads(original_receipt)
        archive_path = self.inputs / target["id"] / receipt["archive"]["filename"]
        original_archive = archive_path.read_bytes()
        members = {
            name: bundle._member_bytes(original_archive, target, name)
            for name in receipt["members"]
        }
        cases = (
            {"source": "/Users/private"},
            {"source": "registry+https://fixture-token@example.invalid/index"},
            {"source": "git+https://example.invalid/repo?token=fixture"},
            {"license": " NONE "},
            {"license": "MIT OR NOASSERTION"},
            {"license": "MIT OR UNKNOWN"},
            {"license": "MIT OR LicenseRef-Custom"},
            {"license": "MIT OR DocumentRef-Custom:LicenseRef-Example"},
        )
        for index, fields in enumerate(cases):
            inventory = json.loads(members["LICENSE_INVENTORY.json"])
            inventory["packages"][0].update(fields)
            changed = {**members, "LICENSE_INVENTORY.json": bundle.json_bytes(inventory)}
            rewritten = package_release.archive_bytes(changed, target)
            altered = json.loads(original_receipt)
            altered["archive"].update(bundle.fingerprint(rewritten))
            altered["members"] = package_release.member_inventory(changed, target)
            archive_path.write_bytes(rewritten)
            receipt_path.write_bytes(bundle.json_bytes(altered))
            with self.subTest(fields=fields), self.assertRaisesRegex(bundle.BundleError, "target inventory"):
                self.assemble(f"unresolved-inventory-{index}")
            self.assertFalse((self.work / f"unresolved-inventory-{index}").exists())
        archive_path.write_bytes(original_archive)
        receipt_path.write_bytes(original_receipt)

    def test_rewritten_checksums_do_not_hide_fabricated_readiness_or_extra_payload(self):
        destination, manifest = self.assemble()
        manifest["targets"][0]["supported"] = True
        (destination / bundle.MANIFEST).write_bytes(bundle.json_bytes(manifest))
        self.rewrite_checksums(destination)
        with self.assertRaises(bundle.BundleError):
            bundle.verify_bundle(self.root, self.selection, destination)
        (destination / bundle.MANIFEST).write_bytes(bundle.json_bytes({**manifest, "targets": []}))
        self.rewrite_checksums(destination)
        with self.assertRaises(bundle.BundleError):
            bundle.verify_bundle(self.root, self.selection, destination)
        (destination / "extra.exe").write_bytes(b"not selected")
        self.rewrite_checksums(destination)
        with self.assertRaises(bundle.BundleError):
            bundle.verify_bundle(self.root, self.selection, destination)

    def rewrite_checksums(self, destination):
        names = sorted(path.name for path in destination.iterdir() if path.name != bundle.CHECKSUMS)
        (destination / bundle.CHECKSUMS).write_text(
            "".join(f"{digest((destination / name).read_bytes())}  {name}\n" for name in names), encoding="ascii"
        )

    def test_source_drift_and_clobber_preserve_existing_destination(self):
        existing = self.work / "existing"
        existing.mkdir()
        sentinel = existing / "sentinel"
        sentinel.write_bytes(b"preserve")
        with self.assertRaises(bundle.BundleError):
            bundle.assemble_bundle(self.root, self.selection, self.inputs, existing)
        self.assertEqual(sentinel.read_bytes(), b"preserve")
        (self.root / "Cargo.toml").write_text('[package]\nname="identity"\nversion="1.0.0"\n# changed\n')
        with self.assertRaises(bundle.BundleError):
            self.assemble("source-drift")
        self.assertFalse((self.work / "source-drift").exists())

    def test_intel_vendor_probe_is_accepted_only_for_an_intel_mac(self):
        for target in self.targets:
            if target["os"] != "macos":
                continue
            path = self.inputs / target["id"] / "local-archive-smoke.json"
            smoke = self.smoke(target)
            smoke["host"]["architectureSources"]["host"] = "macos-sysctl-intel-vendor-cputype"
            path.write_bytes(bundle.json_bytes(smoke))
            try:
                if target["architecture"] == "x86_64":
                    self.assemble("intel-host")
                else:
                    with self.assertRaises(bundle.BundleError):
                        self.assemble("wrong-intel-host")
            finally:
                path.unlink()

    def test_local_smoke_is_bound_and_does_not_claim_remote_or_complete_platform_support(self):
        target = self.targets[0]
        path = self.inputs / target["id"] / "local-archive-smoke.json"
        smoke = self.smoke(target)
        path.write_bytes(bundle.json_bytes(smoke))
        destination, manifest = self.assemble("with-smoke")
        selected = next(row for row in manifest["targets"] if row["targetId"] == target["id"])
        self.assertEqual(selected["evidence"]["localArchiveExecution"], "passed")
        self.assertEqual(selected["evidence"]["nativePlatformQualification"], "not-run")
        self.assertEqual(selected["evidence"]["downloadedInstall"], "not-run")
        self.assertIs(selected["supported"], False)
        original = path.read_bytes()
        cases = [
            lambda s: s.update(archiveSha256="0" * 64),
            lambda s: s["host"].update(physicalHardwareAttested=True),
            lambda s: s["host"]["translation"].update(status="unknown"),
            lambda s: s["host"]["architectureSources"].update(process="kernel-is-not-process"),
            lambda s: s["commands"][0].update(exitCode=1),
            lambda s: s["preservation"].update(archiveUnchanged=1),
            lambda s: s["claims"].update(downloadedInstall="passed"),
        ]
        for index, mutate in enumerate(cases):
            value = json.loads(original)
            mutate(value)
            path.write_bytes(bundle.json_bytes(value))
            with self.subTest(index=index), self.assertRaises(bundle.BundleError):
                self.assemble(f"bad-smoke-{index}")
        path.write_bytes(original)
        self.assertEqual(len(bundle.verify_bundle(self.root, self.selection, destination)), 12)

    def test_asset_list_is_explicit_absolute_new_and_never_inside_bundle(self):
        for target in self.targets:
            (self.inputs / target["id"] / "local-archive-smoke.json").write_bytes(bundle.json_bytes(self.smoke(target)))
        destination, _ = self.assemble()
        paths = bundle.verify_bundle(self.root, self.selection, destination)
        output = self.work / "private-assets.list"
        bundle.export_asset_list(self.root, self.selection, destination, output)
        actual = output.read_bytes().split(b"\0")[:-1]
        self.assertEqual(actual, [os.fsencode(str(path)) for path in paths])
        self.assertTrue(all(Path(os.fsdecode(value)).is_absolute() for value in actual))
        with self.assertRaises(bundle.BundleError):
            bundle.export_asset_list(self.root, self.selection, destination, output)
        with self.assertRaises(bundle.BundleError):
            bundle.export_asset_list(self.root, self.selection, destination, destination / "private-assets.list")

    def test_publication_export_requires_each_bound_successful_local_archive_smoke(self):
        prepared, _ = self.assemble("headers-only")
        self.assertTrue(bundle.verify_bundle(self.root, self.selection, prepared))
        absent = self.work / "headers-only-assets"
        with self.assertRaisesRegex(bundle.BundleError, "all selected local archive smoke"):
            bundle.export_asset_list(self.root, self.selection, prepared, absent)
        self.assertFalse(absent.exists())
        for target in self.targets:
            (self.inputs / target["id"] / "local-archive-smoke.json").write_bytes(bundle.json_bytes(self.smoke(target)))
        missing = self.inputs / self.targets[-1]["id"] / "local-archive-smoke.json"
        retained = missing.read_bytes()
        missing.unlink()
        partial, _ = self.assemble("one-smoke-missing")
        self.assertTrue(bundle.verify_bundle(self.root, self.selection, partial))
        no_partial_list = self.work / "partial-assets"
        with self.assertRaisesRegex(bundle.BundleError, "all selected local archive smoke"):
            bundle.export_asset_list(self.root, self.selection, partial, no_partial_list)
        self.assertFalse(no_partial_list.exists())
        missing.write_bytes(retained)
        complete, manifest = self.assemble("complete-smoke")
        sidecar = next(row["localArchiveSmokeFile"] for row in manifest["targets"] if row["localArchiveSmokeFile"])
        proof = complete / sidecar
        original = proof.read_bytes()
        for index, fields in enumerate(({"status": "failed"}, {"sourceCommit": "c" * 40})):
            value = json.loads(original)
            value.update(fields)
            proof.write_bytes(bundle.json_bytes(value))
            self.rewrite_checksums(complete)
            no_bad_list = self.work / f"bad-proof-assets-{index}"
            with self.subTest(fields=fields), self.assertRaisesRegex(bundle.BundleError, "local archive smoke"):
                bundle.export_asset_list(self.root, self.selection, complete, no_bad_list)
            self.assertFalse(no_bad_list.exists())
        proof.write_bytes(original)
        self.rewrite_checksums(complete)

    def test_candidate_subset_is_explicit_and_cannot_emit_publication_asset_arguments(self):
        target = self.targets[0]
        inputs = self.work / "candidate-inputs"
        inputs.mkdir()
        self.make_package(target, candidate=True, destination=inputs / target["id"])
        selection = {**self.selection, "tag": None, "tag_object_sha": None}
        chosen = [target["rustTarget"]]
        output = self.work / "candidate-bundle"
        bundle.assemble_bundle(self.root, selection, inputs, output, candidate=True, rust_targets=chosen)
        bundle.verify_bundle(self.root, selection, output, candidate=True, rust_targets=chosen)
        with self.assertRaises(bundle.BundleError):
            bundle.verify_bundle(self.root, selection, output, candidate=True)
        selected = self.work / "candidate-selection.json"
        selected.write_bytes(bundle.json_bytes(selection))
        asset_list = self.work / "must-not-exist"
        with self.assertRaises(bundle.BundleError):
            bundle.main([
                "verify", "--repository-root", str(self.root), "--selection", str(selected),
                "--bundle", str(output), "--candidate", "--target", target["rustTarget"],
                "--asset-list", str(asset_list),
            ])
        self.assertFalse(asset_list.exists())

    def test_symlink_input_or_bundle_member_is_refused(self):
        target = self.targets[0]
        receipt = self.read_receipt(target)
        archive = self.inputs / target["id"] / receipt["archive"]["filename"]
        moved = self.work / "real-archive"
        archive.rename(moved)
        try:
            archive.symlink_to(moved)
        except NotImplementedError:
            self.skipTest("host does not implement test symlinks")
        except OSError as error:
            if error.errno in {errno.EPERM, errno.EACCES, errno.ENOSYS, getattr(errno, "ENOTSUP", errno.ENOSYS)} or getattr(error, "winerror", None) in {1, 50, 1314}:
                self.skipTest("host does not permit test symlinks")
            raise
        with self.assertRaises((bundle.BundleError, OSError)):
            self.assemble("linked-input")
        archive.unlink()
        moved.rename(archive)
        destination, _ = self.assemble("unlinked-input")
        member = destination / receipt["archive"]["filename"]
        member.unlink()
        member.symlink_to(archive)
        with self.assertRaises((bundle.BundleError, OSError)):
            bundle.verify_bundle(self.root, self.selection, destination)


if __name__ == "__main__":
    unittest.main()
