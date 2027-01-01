# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Installer integrity/lifecycle controls; header fixtures are not native qualification."""
from __future__ import annotations

import io
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import stat
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

from scripts import install_identity as install
from scripts import build_installer as builder
from scripts import package_release as package
from scripts import release_bundle as bundle
from scripts.release_targets import artifact_filename, get_target, load_targets

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.2.3"
SOURCE = "a" * 40
SELECTION = {"tag": "v" + VERSION, "tag_object_sha": "b" * 40,
             "commit_sha": SOURCE, "version": VERSION}


def executable(row, suffix=b""):
    """Synthetic CPU/format header; it is never executed."""
    if row["os"] == "linux":
        data = bytearray(64)
        data[:7] = b"\x7fELF\x02\x01\x01"
        data[16:18] = (2).to_bytes(2, "little")
        data[18:20] = (62 if row["architecture"] == "x86_64" else 183).to_bytes(2, "little")
    elif row["os"] == "macos":
        data = bytearray(32)
        data[:4] = b"\xcf\xfa\xed\xfe"
        data[4:8] = (0x0100000C if row["architecture"] == "aarch64" else 0x01000007).to_bytes(4, "little")
        data[12:16] = (2).to_bytes(4, "little")
    else:
        data = bytearray(328)
        data[:2] = b"MZ"
        data[60:64] = (64).to_bytes(4, "little")
        data[64:68] = b"PE\0\0"
        data[68:70] = (0x8664).to_bytes(2, "little")
        data[84:86] = (240).to_bytes(2, "little")
        data[88:90] = b"\x0b\x02"
    return bytes(data) + suffix


def source_metadata(commit=SOURCE):
    return {"kind": "source", "version": VERSION, "sourceCommit": commit,
            "rustTarget": "x86_64-unknown-linux-gnu", "binaryName": "identity",
            "provenance": {"fixture": True, "published": False}}


def release_fixture():
    config = load_targets(ROOT)
    targets = [row for row in config["targets"] if row["cohort"] == "primary"]
    payloads = {}
    for row in targets:
        inventory = package.json_bytes({
            "schema": "identity.target-license-inventory/v1",
            "releaseVersion": VERSION, "sourceCommit": SOURCE, "rustTarget": row["rustTarget"],
            "scope": "cargo-metadata-normal-build-closure",
            "packages": [{"name": "fixture", "version": "1.0.0", "source": "workspace", "license": "MIT"}],
            "missingLicenseDeclarations": []})
        sbom = package.json_bytes({"spdxVersion": "SPDX-2.3", "SPDXID": "SPDXRef-DOCUMENT",
                                   "documentNamespace": "https://example.invalid/installer-fixture",
                                   "name": "installer-fixture", "dataLicense": "CC0-1.0"})
        members = package._metadata_members(row, VERSION, SOURCE, executable(row),
                                           (ROOT / "LICENSE").read_bytes(), inventory, sbom)
        archive = package.archive_bytes(members, row)
        inspected = package.inspect_executable(members[row["binaryName"]], row)
        receipt = {
            "schema": package.SCHEMA, "releaseVersion": VERSION, "sourceCommit": SOURCE,
            "rustTarget": row["rustTarget"], "targetId": row["id"], "selection": SELECTION,
            "archive": {"filename": artifact_filename(row, VERSION), "format": row["archiveFormat"],
                        "bytes": len(archive), "sha256": package.sha256(archive)},
            "binary": {"filename": row["binaryName"], **inspected,
                       "bytes": len(members[row["binaryName"]]), "sha256": package.sha256(members[row["binaryName"]])},
            "members": package.member_inventory(members, row), "runtime": row["runtime"],
            "sbomScope": "provided-source-build-scan", "claims": dict(bundle.PACKAGE_CLAIMS)}
        payloads[row["rustTarget"]] = (archive, package.json_bytes(receipt), None)
    return bundle._build_outputs(ROOT, SELECTION, config, targets, payloads, candidate=False)


@unittest.skipUnless(os.name == "posix", "POSIX prefix lifecycle adapter")
class PrefixTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="identity installer café ")
        self.addCleanup(self.temporary.cleanup)
        self.prefix = Path(self.temporary.name).resolve() / "owned pilot"
        self.row = get_target(ROOT, "x86_64-unknown-linux-gnu")
        self.host = mock.patch.object(install, "selected_host", return_value=(self.row, {"fixture": True}))
        self.host.start(); self.addCleanup(self.host.stop)
        self.probe = mock.patch.object(install, "probe_executable")
        self.probe.start(); self.addCleanup(self.probe.stop)

    def put(self, suffix=b"", commit=SOURCE):
        return install.install_members(self.prefix, {"identity": executable(self.row, suffix), "LICENSE": b"MIT fixture\n"},
                                       source_metadata(commit))

    def test_install_upgrade_rollback_and_uninstall_preserve_retained_bytes(self):
        first = self.put()
        first_bytes = (self.prefix / "bin" / "identity").read_bytes()
        second = self.put(b"second", "c" * 40)
        current, receipts = install.inspect_prefix(self.prefix)
        self.assertEqual(current, second["installation"])
        self.assertEqual(receipts[current]["previous"], first["installation"])
        self.assertEqual(install.rollback(self.prefix), first["installation"])
        self.assertEqual((self.prefix / "bin" / "identity").read_bytes(), first_bytes)
        self.assertEqual(install.rollback(self.prefix, second["installation"]), second["installation"])
        self.assertEqual(len(receipts), 2)
        install.uninstall(self.prefix)
        self.assertFalse(self.prefix.exists())

    def test_unowned_existing_directory_and_leaf_symlink_are_preserved(self):
        self.prefix.mkdir()
        (self.prefix / "notes.txt").write_text("keep me")
        with self.assertRaises(install.InstallError):
            self.put()
        self.assertEqual((self.prefix / "notes.txt").read_text(), "keep me")
        self.assertEqual({p.name for p in self.prefix.iterdir()}, {"notes.txt"})
        self.prefix.rename(self.prefix.with_name("unowned"))
        self.prefix.symlink_to(self.prefix.with_name("unowned"), target_is_directory=True)
        with self.assertRaises(install.InstallError):
            self.put()
        self.assertEqual((self.prefix / "notes.txt").read_text(), "keep me")

    def test_edit_and_extra_file_refuse_upgrade_rollback_and_uninstall(self):
        first = self.put()
        self.put(b"second", "c" * 40)
        changed = self.prefix / "versions" / first["installation"] / "LICENSE"
        changed.write_bytes(b"user edits\n")
        for operation in (lambda: self.put(b"third", "d" * 40),
                          lambda: install.rollback(self.prefix),
                          lambda: install.uninstall(self.prefix)):
            with self.assertRaises(install.InstallError):
                operation()
        self.assertEqual(changed.read_bytes(), b"user edits\n")
        changed.write_bytes(b"MIT fixture\n")
        added = self.prefix / "versions" / first["installation"] / "notes.txt"
        added.write_text("unowned")
        with self.assertRaises(install.InstallError):
            install.uninstall(self.prefix)
        self.assertEqual(added.read_text(), "unowned")

    def test_bad_pointer_and_linked_member_never_follow_for_mutation(self):
        first = self.put()
        outside = self.prefix.parent / "outside"
        outside.write_text("outside")
        binary = self.prefix / "versions" / first["installation"] / "identity"
        binary.unlink(); binary.symlink_to(outside)
        with self.assertRaises(package.PackageError):
            install.uninstall(self.prefix)
        self.assertEqual(outside.read_text(), "outside")
        binary.unlink(); binary.write_bytes(executable(self.row)); binary.chmod(0o755)
        current = self.prefix / "current"
        current.unlink(); current.symlink_to("../../outside")
        with self.assertRaises(install.InstallError):
            install.uninstall(self.prefix)
        self.assertEqual(outside.read_text(), "outside")

    def test_failed_execution_and_activation_keep_existing_install(self):
        first = self.put()
        for target in ("probe_executable", "activate"):
            with mock.patch.object(install, target, side_effect=install.InstallError("controlled failure")):
                with self.assertRaises(install.InstallError):
                    self.put(b"failed", "c" * 40)
            current, receipts = install.inspect_prefix(self.prefix)
            self.assertEqual(current, first["installation"])
            self.assertEqual(set(receipts), {first["installation"]})

    def test_failed_first_install_leaves_no_owned_prefix(self):
        with mock.patch.object(install, "probe_executable", side_effect=install.InstallError("controlled failure")):
            with self.assertRaises(install.InstallError):
                self.put()
        self.assertFalse(os.path.lexists(self.prefix))

    def test_lock_and_changed_directory_permissions_refuse_before_mutation(self):
        first = self.put()
        (self.prefix / ".lock").mkdir(mode=0o700)
        with self.assertRaises(install.InstallError):
            install.rollback(self.prefix)
        (self.prefix / ".lock").rmdir()
        (self.prefix / "versions").chmod(0o500)
        with self.assertRaises(install.InstallError):
            install.uninstall(self.prefix)
        (self.prefix / "versions").chmod(0o700)
        self.assertEqual(install.inspect_prefix(self.prefix)[0], first["installation"])

    def test_duplicate_candidate_requires_explicit_reactivation(self):
        first = self.put()
        with self.assertRaises(install.InstallError):
            self.put()
        self.assertEqual(install.inspect_prefix(self.prefix)[0], first["installation"])

    def test_foreign_target_refused_without_creating_prefix(self):
        metadata = source_metadata()
        metadata["rustTarget"] = "aarch64-apple-darwin"
        with self.assertRaises(install.InstallError):
            install.install_members(self.prefix, {"identity": executable(self.row), "LICENSE": b"MIT"}, metadata)
        self.assertFalse(self.prefix.exists())



    def test_nested_cache_preserves_existing_containers_and_compiler_report_siblings(self):
        repository = self.prefix.parent / "repository"; repository.mkdir()
        cache = repository / ".cache"; cache.mkdir(); cache.chmod(0o755)
        container = cache / "identity"; container.mkdir(); container.chmod(0o755)
        (container / "writer.lock").write_text("compiler-owned")
        (container / "transactions").mkdir()
        checks = container / "checks"; checks.mkdir()
        (checks / "report.json").write_text("keep")
        self.prefix = container / "pilot"
        self.put()
        install.uninstall(self.prefix)
        self.assertFalse(self.prefix.exists())
        self.assertEqual(stat.S_IMODE(cache.stat().st_mode), 0o755)
        self.assertEqual(stat.S_IMODE(container.stat().st_mode), 0o755)
        self.assertEqual((container / "writer.lock").read_text(), "compiler-owned")
        self.assertEqual((checks / "report.json").read_text(), "keep")
        self.assertTrue((container / "transactions").is_dir())

    def test_missing_parents_are_private_and_remain_after_uninstall_or_failed_probe(self):
        self.prefix = self.prefix.parent / "new-cache" / "identity" / "pilot"
        self.put()
        parents = (self.prefix.parent.parent, self.prefix.parent)
        for path in parents:
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o700)
        install.uninstall(self.prefix)
        self.assertTrue(all(path.is_dir() for path in parents))
        with mock.patch.object(install, "probe_executable", side_effect=install.InstallError("failure")):
            with self.assertRaises(install.InstallError):
                self.put()
        self.assertFalse(self.prefix.exists())
        self.assertTrue(all(path.is_dir() for path in parents))

    def test_parent_alias_preserves_existing_modes_and_file_ancestor_refuses(self):
        target = self.prefix.parent / "containers"; target.mkdir(); target.chmod(0o755)
        alias = self.prefix.parent / "alias"; alias.symlink_to(target, target_is_directory=True)
        self.prefix = alias / "new" / "pilot"
        self.put(); install.uninstall(self.prefix)
        self.assertTrue(alias.is_symlink())
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o755)
        self.assertTrue((target / "new").is_dir())
        file = target / "file"; file.write_text("keep")
        self.prefix = file / "nested" / "pilot"
        with self.assertRaises((install.InstallError, OSError)):
            self.put()
        self.assertEqual(file.read_text(), "keep")


class ConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="identity-config-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.cwd = self.root / "project"; self.cwd.mkdir()
        self.home = self.root / "home"; self.home.mkdir()

    def config(self, path, prefix):
        import json
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('schema = "identity.install-config/v1"\n[install]\nprefix = '
                        + json.dumps(prefix) + "\n", encoding="utf-8")
        return path

    def resolve(self, prefix=None, config=None, environment=None, cwd=None):
        return install.resolve_install_prefix(
            prefix, config, environment={} if environment is None else environment,
            cwd=self.cwd if cwd is None else cwd, home=self.home)

    def test_default_is_durable_xdg_data_and_ignores_relative_data_or_cache(self):
        self.assertEqual(self.resolve(), self.home / ".local" / "share" / "identity")
        data = self.root / "data"
        self.assertEqual(self.resolve(environment={"XDG_DATA_HOME": str(data)}), data / "identity")
        self.assertEqual(self.resolve(environment={"XDG_DATA_HOME": "relative",
                                                  "XDG_CACHE_HOME": str(self.root / "cache")}),
                         self.home / ".local" / "share" / "identity")
        self.assertFalse((self.home / ".local").exists())
        self.assertFalse(data.exists())

    def test_cli_and_environment_prefix_skip_unused_lower_config(self):
        selected = self.cwd / "cli"
        environment = {"IDENTITY_INSTALL_PREFIX": "environment",
                       "IDENTITY_INSTALL_CONFIG": "missing.toml"}
        with mock.patch.object(install, "read_install_config",
                               side_effect=AssertionError("unused config read")):
            self.assertEqual(self.resolve(selected, self.cwd / "missing.toml", environment), selected)
            self.assertEqual(self.resolve(environment=environment), self.cwd / "environment")

    def test_main_resolves_after_parse_and_higher_prefix_skips_selected_config(self):
        broken = self.cwd / "missing.toml"; selected = self.cwd / "selected"
        result = subprocess.CompletedProcess([], 0, b"", b"")
        for arguments, environment in (
                (["doctor", "--prefix", str(selected), "--config", str(broken)],
                 {"IDENTITY_INSTALL_PREFIX": "ignored", "IDENTITY_INSTALL_CONFIG": str(broken)}),
                (["doctor", "--config", str(broken)],
                 {"IDENTITY_INSTALL_PREFIX": str(selected), "IDENTITY_INSTALL_CONFIG": str(broken)})):
            with self.subTest(arguments=arguments), mock.patch.dict(os.environ, environment), \
                    mock.patch.object(install, "read_install_config",
                                      side_effect=AssertionError("unused config read")), \
                    mock.patch.object(install, "run_binary", return_value=result) as run, \
                    io.TextIOWrapper(io.BytesIO()) as stdout, io.TextIOWrapper(io.BytesIO()) as stderr, \
                    mock.patch.object(install.sys, "stdout", stdout), \
                    mock.patch.object(install.sys, "stderr", stderr):
                self.assertEqual(install.main(arguments), 0)
                run.assert_called_once_with(selected, ["doctor", "--format", "json"])

    def test_explicit_config_then_env_selector_then_xdg(self):
        explicit = self.config(self.root / "settings" / "explicit.toml", "../explicit-data")
        selector = self.config(self.root / "settings" / "selected.toml", "selected-data")
        xdg = self.root / "xdg"; self.config(xdg / "identity" / "install.toml", "xdg-data")
        environment = {"IDENTITY_INSTALL_CONFIG": str(selector), "XDG_CONFIG_HOME": str(xdg)}
        self.assertEqual(install.checked_path(self.resolve(config=explicit, environment=environment)),
                         self.root / "explicit-data")
        self.assertEqual(self.resolve(environment=environment), selector.parent / "selected-data")
        self.assertEqual(self.resolve(environment={"XDG_CONFIG_HOME": str(xdg)}),
                         xdg / "identity" / "xdg-data")

    def test_relative_config_uses_file_directory_and_env_prefix_uses_cwd(self):
        selected = self.config(self.cwd / "config" / "local.toml", "../.cache/identity/pilot")
        self.assertEqual(install.checked_path(self.resolve(config=Path("config/local.toml"))),
                         self.cwd / ".cache" / "identity" / "pilot")
        elsewhere = self.root / "elsewhere"; elsewhere.mkdir()
        self.assertEqual(install.checked_path(self.resolve(config=selected, cwd=elsewhere)),
                         self.cwd / ".cache" / "identity" / "pilot")
        self.assertEqual(self.resolve(environment={"IDENTITY_INSTALL_PREFIX": "relative"}),
                         self.cwd / "relative")

    def test_relative_xdg_config_is_ignored(self):
        self.config(self.cwd / "relative-config" / "identity" / "install.toml", "/do-not-read")
        selected = self.config(self.home / ".config" / "identity" / "install.toml", "home-data")
        self.assertEqual(self.resolve(environment={"XDG_CONFIG_HOME": "relative-config"}),
                         selected.parent / "home-data")

    def test_no_implicit_project_or_parent_config_discovery(self):
        self.config(self.cwd / "install.toml", "unexpected")
        self.config(self.cwd / ".config" / "identity" / "install.toml", "unexpected")
        self.assertEqual(self.resolve(), self.home / ".local" / "share" / "identity")
        self.assertEqual(self.resolve(config=self.cwd / "install.toml"), self.cwd / "unexpected")

    def test_missing_explicit_or_env_config_never_falls_back(self):
        self.config(self.home / ".config" / "identity" / "install.toml", "would-fallback")
        for kwargs in ({"config": self.cwd / "missing.toml"},
                       {"environment": {"IDENTITY_INSTALL_CONFIG": "missing.toml"}}):
            with self.subTest(kwargs=kwargs), self.assertRaises(install.InstallError):
                self.resolve(**kwargs)

    def test_empty_environment_is_ignored_but_blank_cli_and_prefix_refuse(self):
        self.assertEqual(self.resolve(environment={"IDENTITY_INSTALL_PREFIX": "",
                                                  "IDENTITY_INSTALL_CONFIG": ""}),
                         self.home / ".local" / "share" / "identity")
        for value in ("", "  ", "\n"):
            with self.subTest(value=value), self.assertRaises(install.argparse.ArgumentTypeError):
                install.cli_path(value)
        with self.assertRaises(install.InstallError):
            self.resolve(environment={"IDENTITY_INSTALL_PREFIX": "   "})

    def test_config_rejects_malformed_unknown_pins_types_and_oversized_content(self):
        path = self.cwd / "bad.toml"
        invalid = [
            'schema = "wrong"\n[install]\nprefix = "data"\n',
            'schema = "identity.install-config/v1"\n[install]\nprefix = true\n',
            'schema = "identity.install-config/v1"\n[install]\nprefix = " "\n',
            'schema = "identity.install-config/v1"\n[install]\nprefix = "data"\nsourceCommit = "untrusted"\n',
            'schema = "identity.install-config/v1"\n[runtime]\npython = "/tmp/execute"\n',
            "not valid TOML!", "#" + "x" * install.MAX_CONFIG,
        ]
        for value in invalid:
            path.write_text(value, encoding="utf-8")
            with self.subTest(value=value[:70]), self.assertRaises(install.InstallError):
                self.resolve(config=path)
        self.assertFalse((self.cwd / "data").exists())

    @unittest.skipUnless(os.name == "posix", "regular configuration leaf control")
    def test_linked_config_is_refused(self):
        target = self.config(self.root / "settings" / "target.toml", "data")
        alias = self.cwd / "linked.toml"; alias.symlink_to(target)
        with self.assertRaises(install.InstallError):
            self.resolve(config=alias)


class DownloadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = release_fixture()
        cls.row = get_target(ROOT, "x86_64-unknown-linux-gnu")

    def fetch(self, url, maximum):
        self.assertTrue(url.startswith(install.RELEASE_BASE + "/v" + VERSION + "/"))
        value = self.payload[url.rsplit("/", 1)[1]]
        self.assertLessEqual(len(value), maximum)
        return value

    def test_real_archive_manifest_receipt_and_checksum_bytes_verify(self):
        with mock.patch.object(install, "selected_host", return_value=(self.row, {})):
            members, metadata = install.released_members(VERSION, SOURCE, fetch=self.fetch)
        self.assertEqual(members["identity"], executable(self.row))
        self.assertEqual(metadata["kind"], "release")
        self.assertEqual(metadata["sourceCommit"], SOURCE)
        self.assertEqual(metadata["provenance"]["selection"], SELECTION)

    def test_prebuilt_verifier_needs_no_git_cargo_renderer_or_source_checkout(self):
        with tempfile.TemporaryDirectory() as temporary:
            consumer = Path(temporary)
            (consumer / "release").mkdir()
            shutil.copyfile(ROOT / "LICENSE", consumer / "LICENSE")
            shutil.copyfile(ROOT / "release" / "targets.json", consumer / "release" / "targets.json")
            with mock.patch.object(install, "selected_host", return_value=(self.row, {})), \
                    mock.patch.object(install.subprocess, "run", side_effect=AssertionError("prebuilt invoked an external tool")):
                members, _ = install.released_members(VERSION, SOURCE, root=consumer, fetch=self.fetch)
            self.assertEqual(members["identity"], executable(self.row))
            self.assertFalse((consumer / ".git").exists())
            self.assertFalse((consumer / "Cargo.toml").exists())

    def test_each_downloaded_bound_payload_rejects_tampering(self):
        names = ["release-manifest.json", artifact_filename(self.row, VERSION),
                 f"identity-{VERSION}-{self.row['id']}.receipt.json"]
        for name in names:
            def altered(url, maximum):
                data = self.fetch(url, maximum)
                return data + b" " if url.endswith("/" + name) else data
            with self.subTest(name=name), mock.patch.object(install, "selected_host", return_value=(self.row, {})):
                with self.assertRaises(install.InstallError):
                    install.released_members(VERSION, SOURCE, fetch=altered)

    def test_wrong_source_and_version_pin_fail(self):
        with mock.patch.object(install, "selected_host", return_value=(self.row, {})):
            with self.assertRaises(install.InstallError):
                install.released_members(VERSION, "c" * 40, fetch=self.fetch)
        for value in ("latest", "v1.2.3", "1.2.3\n"):
            with self.subTest(version=value), self.assertRaises(install.InstallError):
                install.released_members(value, SOURCE, fetch=self.fetch)

    def test_checksum_duplicates_traversal_nonascii_and_missing_newline_fail(self):
        for data in (b"", b"a" * 64 + b"  ../escape\n",
                     (b"a" * 64 + b"  safe\n") * 2,
                     b"a" * 64 + b"  safe", b"\xff"):
            with self.subTest(data=data[:10]), self.assertRaises(install.InstallError):
                install.checksum_inventory(data)

    def test_transport_requires_https_fixed_github_origin(self):
        for url in ("file:///tmp/archive", "http://github.com/asset", "https://evil.example/asset",
                    "https://user:password@github.com/asset"):
            with self.subTest(url=url), mock.patch.object(install, "urlopen") as opened:
                with self.assertRaises(install.InstallError):
                    install.fetch_https(url, 10)
                opened.assert_not_called()

    def test_transport_rejects_external_redirect_and_oversize(self):
        response = mock.MagicMock()
        response.__enter__.return_value = response
        for destination, data in (("https://evil.example/archive", b"ok"),
                                  ("https://release-assets.githubusercontent.com/archive", b"oversize")):
            response.geturl.return_value = destination
            response.read.return_value = data
            with self.subTest(destination=destination), mock.patch.object(install, "urlopen", return_value=response):
                with self.assertRaises(install.InstallError):
                    install.fetch_https("https://github.com/egohygiene/identity/releases/download/v1/a", 2)


class SourceTests(unittest.TestCase):
    def source_tar(self, name="file", kind=tarfile.REGTYPE, data=b"source"):
        output = io.BytesIO()
        with tarfile.open(fileobj=output, mode="w") as archive:
            entry = tarfile.TarInfo(name)
            entry.type = kind
            entry.size = len(data) if kind == tarfile.REGTYPE else 0
            entry.linkname = "outside" if kind != tarfile.REGTYPE else ""
            archive.addfile(entry, io.BytesIO(data) if kind == tarfile.REGTYPE else None)
        return output.getvalue()

    def test_source_unpack_refuses_links_and_parent_or_absolute_paths(self):
        with tempfile.TemporaryDirectory() as temporary:
            for name, kind in (("../escape", tarfile.REGTYPE), ("/escape", tarfile.REGTYPE),
                               ("safe", tarfile.SYMTYPE), ("safe", tarfile.LNKTYPE)):
                with self.subTest(name=name, kind=kind), self.assertRaises(install.InstallError):
                    install.unpack_source(self.source_tar(name, kind), Path(temporary))
            self.assertEqual(list(Path(temporary).iterdir()), [])

    @unittest.skipUnless(shutil.which("git"), "source snapshot control requires Git")
    def test_source_export_pins_commit_digest_and_ignores_untracked_configuration(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "tracked").write_text("reviewed source $Format:%H$")
            subprocess.run(["git", "-C", str(root), "add", "tracked"], check=True)
            subprocess.run(["git", "-C", str(root), "-c", "user.name=Fixture",
                            "-c", "user.email=fixture@example.invalid", "-c", "core.hooksPath=/dev/null",
                            "commit", "--no-gpg-sign", "-qm", "fixture"], check=True)
            commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"]).decode().strip()
            archive = subprocess.check_output(["git", "-C", str(root), "archive", "--format=tar", commit])
            expected = package.sha256(archive)
            tree = subprocess.check_output(["git", "-C", str(root), "rev-parse", commit + "^{tree}"]).decode().strip()
            (root / ".cargo").mkdir()
            (root / ".cargo" / "config.toml").write_text("untracked and never built")
            self.assertEqual(install.export_source(root, commit, tree, expected), archive)
            self.assertEqual(install.export_source(root, commit, tree), archive)
            attributes = root / ".git" / "info" / "attributes"
            for rule in ("tracked export-ignore\n", "tracked export-subst\n"):
                attributes.write_text(rule)
                # No optional archive digest: the Git tree/blob binding itself
                # must reject local export omission or substitution.
                with self.subTest(rule=rule), self.assertRaises(install.InstallError):
                    install.export_source(root, commit, tree)
            attributes.unlink()
            self.assertEqual(install.export_source(root, commit, tree), archive)
            with self.assertRaises(install.InstallError):
                install.export_source(root, commit, "0" * len(tree))
            with self.assertRaises(install.InstallError):
                install.export_source(root, commit, tree, "0" * 64)
            with self.assertRaises(install.InstallError):
                install.export_source(root, "0" * len(commit), tree, expected)
            (root / "tracked").write_text("changed")
            with self.assertRaises(install.InstallError):
                install.export_source(root, commit, tree, expected)


    def test_source_archive_requires_exact_git_blob_bytes_and_executable_bits(self):
        raw = b"source"
        oid = hashlib.sha1(b"blob 6\0source").hexdigest()
        expected = {"file": {"mode": "100644", "objectId": oid}}
        install.verify_source_archive(self.source_tar(), expected)
        for archive in (self.source_tar("different"), self.source_tar(data=b"edited"),
                        self.source_tar(kind=tarfile.SYMTYPE)):
            with self.assertRaises(install.InstallError):
                install.verify_source_archive(archive, expected)
        output = io.BytesIO()
        with tarfile.open(fileobj=output, mode="w") as archive:
            entry = tarfile.TarInfo("file")
            entry.size = len(raw); entry.mode = 0o755
            archive.addfile(entry, io.BytesIO(raw))
        with self.assertRaises(install.InstallError):
            install.verify_source_archive(output.getvalue(), expected)

    def test_malformed_or_truncated_source_tar_is_a_sanitized_install_error(self):
        expected = {"file": {"mode": "100644", "objectId": hashlib.sha1(b"blob 6\0source").hexdigest()}}
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary)
            for data in (b"", b"not a tar header", self.source_tar()[:514]):
                with self.subTest(length=len(data)):
                    with self.assertRaises(install.InstallError) as failure:
                        install.verify_source_archive(data, expected)
                    self.assertNotIn(str(destination), str(failure.exception))
                    with self.assertRaises(install.InstallError):
                        install.unpack_source(data, destination)
                    self.assertEqual(list(destination.iterdir()), [])
            # A valid empty tar has no payload to unpack, but cannot satisfy
            # a nonempty pinned source tree.
            with self.assertRaises(install.InstallError):
                install.verify_source_archive(b"\0" * 10240, expected)

    def test_tracked_inventory_rejects_link_submodule_duplicate_and_unknown_object_shape(self):
        good = b"100644 blob " + b"a" * 40 + b"\tfile\0"
        self.assertEqual(install.source_inventory(good, 40)["file"]["objectId"], "a" * 40)
        for data in (good + good, good.replace(b"100644", b"120000"),
                     good.replace(b"100644 blob", b"160000 commit"),
                     good.replace(b"\tfile", b"\t../file"), good[:-1]):
            with self.subTest(data=data[:20]), self.assertRaises(install.InstallError):
                install.source_inventory(data, 40)

    def test_actual_probe_requires_identity_version_and_successful_help(self):
        for output, returncode in ((b"other 1.2.3\n", 0), (b"", 0), (b"identity 1.2.3\n", 1)):
            with self.subTest(output=output, returncode=returncode), mock.patch.object(
                    install.subprocess, "run", return_value=subprocess.CompletedProcess([], returncode, output, b"")):
                with self.assertRaises(install.InstallError):
                    install.probe_executable(Path("/fixture"), VERSION)


@unittest.skipUnless(os.name == "posix", "POSIX target selection adapter")
class HostTests(unittest.TestCase):
    def test_both_mac_cpus_are_selected_and_translation_is_not_silently_accepted(self):
        for machine, triple in (("arm64", "aarch64-apple-darwin"), ("x86_64", "x86_64-apple-darwin")):
            with self.subTest(machine=machine), mock.patch.object(install.platform, "system", return_value="Darwin"), \
                    mock.patch.object(install.platform, "machine", return_value=machine), \
                    mock.patch.object(install, "host_observation", return_value={"fixture": True}):
                self.assertEqual(install.selected_host()[0]["rustTarget"], triple)
        with mock.patch.object(install.platform, "system", return_value="Darwin"), \
                mock.patch.object(install.platform, "machine", return_value="x86_64"), \
                mock.patch.object(install, "host_observation", side_effect=package.PackageError("Rosetta")):
            with self.assertRaisesRegex(install.InstallError, "native Terminal"):
                install.selected_host()

    def test_unknown_linux_libc_never_defaults_to_gnu(self):
        with mock.patch.object(install.platform, "system", return_value="Linux"), \
                mock.patch.object(install.platform, "machine", return_value="x86_64"), \
                mock.patch.object(install.platform, "libc_ver", return_value=("", "")):
            with self.assertRaisesRegex(install.InstallError, "libc"):
                install.selected_host()


@unittest.skipUnless(shutil.which("git"), "installer preparation fixture requires Git")
class StandaloneTests(unittest.TestCase):
    def fixture(self, parent):
        source = parent / "source"
        source.mkdir()
        for name in builder.INPUTS:
            destination = source / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, destination)
        (source / "Cargo.toml").write_text('[package]\nname = "identity"\nversion = "1.0.0"\n')
        (source / "renderer").mkdir()
        (source / "renderer" / "package.json").write_text('{"version":"1.0.0"}\n')
        subprocess.run(["git", "init", "-q", str(source)], check=True)
        subprocess.run(["git", "-C", str(source), "add", "."], check=True)
        subprocess.run(["git", "-C", str(source), "-c", "user.name=Fixture",
                        "-c", "user.email=fixture@example.invalid", "-c", "core.hooksPath=/dev/null",
                        "commit", "--no-gpg-sign", "-qm", "fixture"], check=True)
        commit = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"]).decode().strip()
        return source, commit

    def test_standalone_zipapp_runs_after_checkout_removed_without_external_tools(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            output = parent / "identity-installer.pyz"
            # TemporaryDirectory handles read-only Git objects on Windows.
            with tempfile.TemporaryDirectory(dir=parent) as checkout:
                source, commit = self.fixture(Path(checkout))
                receipt = builder.build_installer(source, commit, output)
                self.assertFalse(receipt["published"])
                self.assertNotIn("Cargo.toml", receipt["members"])
            environment = {key: value for key, value in os.environ.items()
                           if key not in {"PYTHONPATH", "PYTHONHOME"}}
            environment["PATH"] = str(parent / "no-external-tools")
            result = subprocess.run([sys.executable, "-I", str(output), "--help"], cwd=parent,
                                    env=environment, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(b"install", result.stdout)
            self.assertIn(b"rollback", result.stdout)
            self.assertFalse(source.exists())

    def test_zipapp_tampered_helper_is_rejected_before_commands(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            source, commit = self.fixture(parent)
            output = parent / "identity-installer.pyz"
            builder.build_installer(source, commit, output)
            import zipfile
            with zipfile.ZipFile(output) as archive:
                files = {name: archive.read(name) for name in archive.namelist()}
            files["scripts/install_identity.py"] += b"\n# tampered\n"
            altered = parent / "altered.pyz"
            with zipfile.ZipFile(altered, "w") as archive:
                for name, data in files.items():
                    archive.writestr(name, data)
            result = subprocess.run([sys.executable, "-I", str(altered), "--help"], cwd=parent,
                                    capture_output=True, timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"differs", result.stderr)

    def test_builder_repeats_archive_bytes_and_refuses_existing_output_or_dirty_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            source, commit = self.fixture(parent)
            one, two = parent / "one.pyz", parent / "two.pyz"
            builder.build_installer(source, commit, one)
            builder.build_installer(source, commit, two)
            self.assertEqual(one.read_bytes(), two.read_bytes())
            original = one.read_bytes()
            with self.assertRaises(package.PackageError):
                builder.build_installer(source, commit, one)
            self.assertEqual(one.read_bytes(), original)
            (source / "scripts" / "install_identity.py").write_text("changed")
            with self.assertRaises(package.PackageError):
                builder.build_installer(source, commit, parent / "dirty.pyz")


if __name__ == "__main__":
    unittest.main()
