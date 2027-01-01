# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Boundary controls for proposed release packages; foreign headers are fixtures.

These tests do not qualify a native platform, a published archive or a compiler.
"""
from __future__ import annotations

import copy
import gzip
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock
import zipfile

from scripts import package_release as package
from scripts import qualify_release_archive as smoke
from scripts.release_targets import get_target

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.2.3"
SOURCE = "a" * 40


def target(triple="x86_64-unknown-linux-gnu"):
    return get_target(ROOT, triple)


def executable(row):
    """Synthetic format/architecture fixture, deliberately not executable."""
    if row["os"] == "linux":
        data = bytearray(64)
        data[:7] = b"\x7fELF\x02\x01\x01"
        data[16:18] = (2).to_bytes(2, "little")
        data[18:20] = (62 if row["architecture"] == "x86_64" else 183).to_bytes(2, "little")
    elif row["os"] == "macos":
        data = bytearray(32)
        data[:4] = b"\xcf\xfa\xed\xfe"
        data[4:8] = (0x01000007 if row["architecture"] == "x86_64" else 0x0100000C).to_bytes(4, "little")
        data[12:16] = (2).to_bytes(4, "little")
    else:
        data = bytearray(64 + 24 + 240)
        data[:2] = b"MZ"
        data[60:64] = (64).to_bytes(4, "little")
        data[64:68] = b"PE\0\0"
        data[68:70] = (0x8664 if row["architecture"] == "x86_64" else 0xAA64).to_bytes(2, "little")
        data[84:86] = (240).to_bytes(2, "little")
        data[88:90] = b"\x0b\x02"
    return bytes(data)


def inventory(row, commit=SOURCE):
    return package.json_bytes({
        "schema": "identity.target-license-inventory/v1",
        "releaseVersion": VERSION, "sourceCommit": commit, "rustTarget": row["rustTarget"],
        "scope": "cargo-metadata-normal-build-closure",
        "packages": [{"name": "fixture", "version": "1.0.0", "source": "workspace", "license": "MIT"}],
        "missingLicenseDeclarations": [],
    })


def sbom():
    return package.json_bytes({"spdxVersion": "SPDX-2.3", "SPDXID": "SPDXRef-DOCUMENT",
                               "documentNamespace": "https://example.invalid/fixture-sbom"})


def members(row):
    return package._metadata_members(row, VERSION, SOURCE, executable(row),
                                     b"MIT fixture license\n", inventory(row), sbom())


def tar_with(entries):
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for info, data in entries:
            archive.addfile(info, io.BytesIO(data) if data is not None else None)
    compressed = io.BytesIO()
    with gzip.GzipFile(fileobj=compressed, mode="wb", filename="", mtime=0, compresslevel=9) as stream:
        stream.write(output.getvalue())
    return compressed.getvalue()


class PackageReleaseTests(unittest.TestCase):
    def test_header_inspection_distinguishes_primary_formats_and_cpus(self):
        cases = [
            ("x86_64-unknown-linux-gnu", "elf64"),
            ("aarch64-apple-darwin", "mach-o64"),
            ("x86_64-apple-darwin", "mach-o64"),
            ("x86_64-pc-windows-msvc", "pe32+"),
        ]
        for triple, format_name in cases:
            row = target(triple)
            with self.subTest(target=triple):
                self.assertEqual(package.inspect_executable(executable(row), row),
                                 {"format": format_name, "architecture": row["architecture"]})
                with self.assertRaises(package.PackageError):
                    package.inspect_executable(executable(row)[:16], row)
        with self.assertRaises(package.PackageError):
            package.inspect_executable(executable(target("aarch64-apple-darwin")),
                                       target("x86_64-apple-darwin"))
        with self.assertRaises(package.PackageError):
            package.inspect_executable(executable(target()), target("x86_64-pc-windows-msvc"))

    def test_scripts_support_namespace_and_direct_cli_imports(self):
        environment = {key: value for key, value in os.environ.items()
                       if key not in {"PYTHONPATH", "PYTHONHOME"}}
        with tempfile.TemporaryDirectory() as temporary:
            code = (
                "import sys;sys.path.insert(0,sys.argv[1]);"
                "from scripts import package_release,qualify_release_archive;"
                "assert package_release.SCHEMA=='identity.target-package/v1'"
            )
            imported = subprocess.run([sys.executable, "-I", "-c", code, str(ROOT)],
                                      cwd=temporary, env=environment, capture_output=True, timeout=30)
            self.assertEqual(imported.returncode, 0, imported.stderr)
            for filename in ("package_release.py", "qualify_release_archive.py"):
                completed = subprocess.run([sys.executable, str(ROOT / "scripts" / filename), "--help"],
                                           cwd=temporary, env=environment, capture_output=True, timeout=30)
                self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_tar_and_zip_repeat_bytes_and_roundtrip_exact_inventory(self):
        for triple in ("x86_64-unknown-linux-gnu", "x86_64-pc-windows-msvc"):
            row = target(triple)
            files = members(row)
            first = package.archive_bytes(files, row)
            second = package.archive_bytes(dict(reversed(list(files.items()))), row)
            expected = package.member_inventory(files, row)
            with self.subTest(target=triple):
                self.assertEqual(first, second)
                self.assertEqual(package.verified_members(first, row, expected), files)
                self.assertEqual(package.verify_archive(first, row, expected), expected)

    def test_tar_rejects_links_traversal_extra_duplicate_and_metadata_drift(self):
        row = target()
        files = members(row)
        expected = package.member_inventory(files, row)
        normal = []
        for name, data in sorted(files.items()):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = expected[name]["mode"]
            normal.append((info, data))
        mutations = []
        bad = copy.deepcopy(normal); bad[0][0].name = "../escape"; mutations.append(bad)
        bad = copy.deepcopy(normal); bad[0][0].uid = 123; mutations.append(bad)
        bad = copy.deepcopy(normal); bad[0][0].mtime = 1; mutations.append(bad)
        bad = copy.deepcopy(normal); bad[0][0].mode = 0o777; mutations.append(bad)
        bad = copy.deepcopy(normal); bad[0][0].type = tarfile.SYMTYPE; bad[0][0].linkname = "outside"; mutations.append(bad)
        mutations.extend([normal[:-1], normal + [normal[0]]])
        for index, entries in enumerate(mutations):
            with self.subTest(case=index), self.assertRaises(package.PackageError):
                package.verify_archive(tar_with(entries), row, expected)

    def test_zip_rejects_unsafe_names_links_duplicate_and_nonfixed_metadata(self):
        row = target("x86_64-pc-windows-msvc")
        files = members(row)
        expected = package.member_inventory(files, row)
        for kind in ("traversal", "symlink", "duplicate", "timestamp", "mode", "extra"):
            output = io.BytesIO()
            with zipfile.ZipFile(output, "w") as archive:
                for index, (name, data) in enumerate(sorted(files.items())):
                    info = zipfile.ZipInfo("../escape" if index == 0 and kind == "traversal" else name,
                                           date_time=(2000, 1, 1, 0, 0, 0) if index == 0 and kind == "timestamp" else (1980, 1, 1, 0, 0, 0))
                    info.create_system = 3
                    mode = expected[name]["mode"]
                    if index == 0 and kind == "mode":
                        mode = 0o777
                    info.external_attr = ((stat.S_IFLNK if index == 0 and kind == "symlink" else stat.S_IFREG) | mode) << 16
                    if index == 0 and kind == "extra":
                        info.comment = b"undeclared metadata"
                    archive.writestr(info, data)
                    if index == 0 and kind == "duplicate":
                        archive.writestr(info, data)
            with self.subTest(kind=kind), self.assertRaises(package.PackageError):
                package.verify_archive(output.getvalue(), row, expected)

    def test_inventory_tuple_missing_licenses_and_spdx_are_enforced(self):
        row = target()
        original = json.loads(inventory(row))
        for key, wrong in [("sourceCommit", "b" * 40), ("releaseVersion", "9.9.9"),
                           ("rustTarget", "aarch64-apple-darwin"), ("scope", "linked-runtime")]:
            changed = {**original, key: wrong}
            with self.subTest(key=key), self.assertRaises(package.PackageError):
                package._metadata_members(row, VERSION, SOURCE, executable(row), b"MIT\n",
                                          package.json_bytes(changed), sbom())
        for missing in [["fixture@1.0.0"], None]:
            with self.assertRaises(package.PackageError):
                package._metadata_members(row, VERSION, SOURCE, executable(row), b"MIT\n",
                                          package.json_bytes({**original, "missingLicenseDeclarations": missing}), sbom())
        with self.assertRaises(package.PackageError):
            package._metadata_members(row, VERSION, SOURCE, executable(row), b"MIT\n",
                                      inventory(row), b'{"spdxVersion":"SPDX-2.3"}')
        for placeholder in ("NOASSERTION", " NONE ", " NOASSERTION "):
            changed = copy.deepcopy(original)
            changed["packages"][0]["license"] = placeholder
            with self.subTest(placeholder=placeholder), self.assertRaises(package.PackageError):
                package._metadata_members(row, VERSION, SOURCE, executable(row), b"MIT\n",
                                          package.json_bytes(changed), sbom())
        with self.assertRaises(package.PackageError):
            package.parse_json(b'{"schema":"first","schema":"second"}')

    def test_boolean_sizes_and_wrong_expected_modes_do_not_pass(self):
        row = target()
        files = members(row)
        data = package.archive_bytes(files, row)
        expected = package.member_inventory(files, row)
        for field, value in (("bytes", True), ("mode", True), ("mode", 0o777), ("sha256", "F" * 64)):
            changed = copy.deepcopy(expected)
            changed["LICENSE"][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(package.PackageError):
                package.verify_archive(data, row, changed)

    def test_malformed_compression_outer_header_and_expanded_bound_fail(self):
        row = target()
        files = members(row)
        expected = package.member_inventory(files, row)
        good = package.archive_bytes(files, row)
        corrupt = package.GZIP_HEADER + b"\xff\xff\xff" + b"\x00" * 8
        for data in (good[:-7], corrupt):
            with self.subTest(data=len(data)), self.assertRaises(package.PackageError):
                package.verify_archive(data, row, expected)
        for offset, value in ((4, 1), (3, 8)):
            changed = bytearray(good)
            changed[offset] = value  # Coherent outer mtime/filename-flag drift.
            with self.subTest(offset=offset), mock.patch.object(package.gzip, "GzipFile") as decoder:
                with self.assertRaises(package.PackageError):
                    package.verify_archive(bytes(changed), row, expected)
                decoder.assert_not_called()
        with mock.patch.object(package, "MAX_EXPANDED", 8), self.assertRaises(package.PackageError):
            package.verify_archive(good, row, expected)

    def test_frozen_identity_excludes_observational_main_but_rejects_mismatch(self):
        selected = {"tag": "v" + VERSION, "tag_object_sha": "b" * 40,
                    "commit_sha": SOURCE, "version": VERSION, "main_sha": "c" * 40}
        result = package.selection_identity(selected, SOURCE, VERSION)
        self.assertNotIn("main_sha", result)
        self.assertEqual(result["tag_object_sha"], "b" * 40)
        with self.assertRaises(package.PackageError):
            package.selection_identity({**selected, "commit_sha": "d" * 40}, SOURCE, VERSION)

    def test_regular_inputs_refuse_links_and_special_files_without_blocking(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            file = root / "input"
            file.write_bytes(b"original")
            self.assertEqual(package.regular_bytes(file), b"original")
            if hasattr(os, "symlink"):
                alias = root / "alias"
                try:
                    alias.symlink_to(file)
                except (OSError, NotImplementedError):
                    pass  # Generic file checks above remain active on non-link hosts.
                else:
                    with self.assertRaises(package.PackageError):
                        package.regular_bytes(alias)
            if hasattr(os, "mkfifo"):
                fifo = root / "fifo"
                os.mkfifo(fifo)
                with self.assertRaises(package.PackageError):
                    package.regular_bytes(fifo)

    @unittest.skipUnless(shutil.which("git"), "source-binding fixture requires Git")
    def test_full_package_roundtrip_no_clobber_and_source_binding(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            root = work / "source"; root.mkdir()
            (root / "renderer").mkdir(); (root / "release").mkdir()
            (root / "Cargo.toml").write_text('[package]\nname="identity"\nversion="' + VERSION + '"\n')
            (root / "renderer/package.json").write_text(json.dumps({"version": VERSION}))
            (root / "release/targets.json").write_bytes((ROOT / "release/targets.json").read_bytes())
            (root / "LICENSE").write_bytes(b"MIT fixture license\n")
            def git(*args):
                result = subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True)
                return result.stdout.strip()
            git("init", "--quiet"); git("add", ".")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "--quiet", "-m", "fixture")
            commit = git("rev-parse", "HEAD")
            row = target()
            binary = work / "binary"; binary.write_bytes(executable(row))
            license_file = work / "licenses.json"; license_file.write_bytes(inventory(row, commit))
            sbom_file = work / "sbom.json"; sbom_file.write_bytes(sbom())
            first = work / "one"
            receipt = package.package_release(root, binary, row["rustTarget"], VERSION, commit,
                                              license_file, sbom_file, first)
            _, loaded, _, _ = package.load_package(root, first)
            self.assertEqual(loaded, receipt)
            for field in ("runtime-bool", "binary-size"):
                altered = copy.deepcopy(receipt)
                if field == "runtime-bool":
                    altered["runtime"]["pythonBundled"] = 0
                else:
                    altered["binary"]["bytes"] = float(altered["binary"]["bytes"])
                (first / package.RECEIPT_NAME).write_bytes(package.json_bytes(altered))
                with self.subTest(field=field), self.assertRaises(package.PackageError):
                    package.load_package(root, first)
            (first / package.RECEIPT_NAME).write_bytes(package.json_bytes(receipt))
            self.assertEqual(receipt["claims"]["nativeExecution"], "not-run")
            with self.assertRaises(package.PackageError):
                package.package_release(root, binary, row["rustTarget"], VERSION, commit,
                                        license_file, sbom_file, first)
            with self.assertRaises(package.PackageError):
                package.package_release(root, binary, row["rustTarget"], VERSION, "d" * 40,
                                        license_file, sbom_file, work / "wrong-source")
            self.assertFalse((work / "wrong-source").exists())
            self.assertEqual(binary.read_bytes(), executable(row))
            self.assertEqual(git("status", "--porcelain", "--untracked-files=no"), "")

            original_archive_bytes = package.archive_bytes
            cargo = root / "Cargo.toml"
            original_cargo = cargo.read_bytes()
            for mutation in ("tracked-source", "head"):
                def mutate_during_archive(files, selected_target):
                    data = original_archive_bytes(files, selected_target)
                    if mutation == "tracked-source":
                        cargo.write_bytes(original_cargo + b"\n# source changed during packaging\n")
                    else:
                        git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                            "commit", "--allow-empty", "--quiet", "-m", "source moved during packaging")
                    return data

                destination = work / ("source-drift-" + mutation)
                with self.subTest(source_mutation=mutation), \
                     mock.patch.object(package, "archive_bytes", side_effect=mutate_during_archive), \
                     self.assertRaises(package.PackageError):
                    package.package_release(root, binary, row["rustTarget"], VERSION, commit,
                                            license_file, sbom_file, destination)
                self.assertFalse(destination.exists())
                cargo.write_bytes(original_cargo)

    def test_smoke_rejects_mismatched_or_translated_host_before_execution(self):
        with mock.patch.object(smoke.platform, "system", return_value="Darwin"), \
             mock.patch.object(smoke.platform, "machine", return_value="x86_64"), \
             mock.patch.object(smoke, "_probe", side_effect=[
                 subprocess.CompletedProcess([], 0, b"1\n", b""),
                 subprocess.CompletedProcess([], 0, b"1\n", b""),
             ]):
            with self.assertRaises(package.PackageError):
                smoke.host_observation(target("x86_64-apple-darwin"))
        with mock.patch.object(smoke.platform, "system", return_value="Linux"):
            with self.assertRaises(package.PackageError):
                smoke.host_observation(target("x86_64-pc-windows-msvc"))

    def test_intel_mac_missing_arm_key_requires_positive_native_evidence(self):
        missing = subprocess.CompletedProcess([], 1, b"", b"sysctl: unknown oid")
        denied = subprocess.CompletedProcess([], 1, b"", b"operation not permitted")

        def ok(value):
            return subprocess.CompletedProcess([], 0, value, b"")

        def observe(*probes, cpu="x86_64"):
            with mock.patch.object(smoke.platform, "system", return_value="Darwin"), \
                 mock.patch.object(smoke.platform, "machine", return_value=cpu), \
                 mock.patch.object(smoke, "_probe", side_effect=probes):
                return smoke.host_observation(target("x86_64-apple-darwin"))

        native = [missing, ok(b"GenuineIntel\n"), ok(b"7\n"), missing]
        result = observe(*native)
        self.assertEqual(result["architectureSources"]["host"], "macos-sysctl-intel-vendor-cputype")
        self.assertEqual(observe(ok(b"0"), missing)["hostArchitecture"], "x86_64")
        for index, response in [(0, denied), (0, ok(b"invalid")), (1, ok(b"unknown")),
                                (2, ok(b"12")), (2, denied), (3, ok(b"1")), (3, denied)]:
            cases = native.copy()
            cases[index] = response
            with self.subTest(index=index, response=response), self.assertRaises(package.PackageError):
                observe(*cases)
        with self.assertRaises(package.PackageError):
            observe(*native, cpu="arm64")

    def test_linux_process_isa_is_read_independently_of_reported_kernel_arch(self):
        row = target()
        header = executable(row)
        with mock.patch("builtins.open", return_value=io.BytesIO(header)) as opened:
            self.assertEqual(smoke.linux_process_architecture(), "x86_64")
            opened.assert_called_once_with("/proc/self/exe", "rb")
        with mock.patch("builtins.open", return_value=io.BytesIO(b"unknown")), self.assertRaises(package.PackageError):
            smoke.linux_process_architecture()
        uname = mock.Mock(machine="x86_64")
        with mock.patch.object(smoke.platform, "system", return_value="Linux"), \
             mock.patch.object(smoke.os, "uname", return_value=uname, create=True), \
             mock.patch.object(smoke, "linux_process_architecture", return_value="aarch64"), \
             self.assertRaises(package.PackageError):
            smoke.host_observation(row)
        with mock.patch.object(smoke.platform, "system", return_value="Linux"), \
             mock.patch.object(smoke.platform, "machine", return_value="aarch64"), \
             mock.patch.object(smoke.os, "uname", return_value=uname, create=True), \
             mock.patch.object(smoke, "linux_process_architecture", return_value="x86_64"):
            observed = smoke.host_observation(row)
            self.assertEqual(observed["processArchitecture"], "x86_64")
            self.assertEqual(observed["hostArchitecture"], "x86_64")
            self.assertEqual(observed["architectureSources"]["process"], "linux-proc-self-exe-elf64")
            self.assertIs(observed["physicalHardwareAttested"], False)

    def test_nonfinite_json_metadata_is_not_admitted(self):
        for constant in ("NaN", "Infinity", "-Infinity", "1e9999", "-1e9999"):
            for document in ('{"value":' + constant + '}', '{"outer":[{"value":' + constant + '}]}'):
                with self.subTest(document=document), self.assertRaises(package.PackageError):
                    package.parse_json(document.encode())
        depth = sys.getrecursionlimit() + 20
        with self.assertRaises(package.PackageError):
            package.parse_json(b'{"outer":' * depth + b"0" + b"}" * depth)

    def test_json_depth_budget_preserves_quoted_brackets_and_finite_values(self):
        value = {"text": '\\"' + "{[" * (package.MAX_JSON_DEPTH + 1), "number": 1.25}
        self.assertEqual(package.parse_json(json.dumps(value).encode()), value)
        nested = b'{"outer":' + b"[" * (package.MAX_JSON_DEPTH - 1) + b"0" + b"]" * (package.MAX_JSON_DEPTH - 1) + b"}"
        self.assertIsInstance(package.parse_json(nested), dict)
        with self.assertRaises(package.PackageError):
            package.parse_json(b'{"outer":' + b"[" * package.MAX_JSON_DEPTH + b"0" + b"]" * package.MAX_JSON_DEPTH + b"}")
        with self.assertRaises(package.PackageError):
            package.parse_json(b" " * (package.MAX_METADATA + 1))

    def test_smoke_bounds_and_hash_binds_selected_binary(self):
        row = target()
        data = executable(row)
        with tempfile.TemporaryDirectory() as temporary:
            binary = Path(temporary) / "identity"; binary.write_bytes(data)
            commands = []
            with mock.patch.object(smoke.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, b"help\n", b"")) as run:
                smoke.run_selected(binary, package.sha256(data), "help", ["--help"], Path(temporary), commands, timeout=17)
                self.assertEqual(run.call_args.kwargs["timeout"], 17)
                self.assertEqual(run.call_args.args[0][0], str(binary))
            with mock.patch.object(smoke.subprocess, "run") as run, self.assertRaises(package.PackageError):
                smoke.run_selected(binary, "0" * 64, "help", ["--help"], Path(temporary), [])
            run.assert_not_called()
            self.assertEqual(commands[0]["exitCode"], 0)


if __name__ == "__main__":
    unittest.main()
