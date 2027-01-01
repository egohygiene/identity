# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Exercise checked-in release Bash with local doubles; never publish or build."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest


WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release.yml"


def run_block(name: str) -> str:
    """Read a selected literal scalar, not an approximation of arbitrary YAML."""
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    step = "      - name: " + name
    if lines.count(step) != 1:
        raise AssertionError(f"expected one workflow step named {name!r}")
    start = lines.index(step) + 1
    while start < len(lines) and lines[start] != "        run: |":
        if lines[start].strip() and not lines[start].startswith("        "):
            raise AssertionError("selected step must use a literal run block")
        start += 1
    block = []
    for line in lines[start + 1:]:
        if line.strip() and not line.startswith("          "):
            break
        block.append(line)
    if not block:
        raise AssertionError("selected run block is empty")
    return textwrap.dedent("\n".join(block))


def publication_run_block() -> str:
    return run_block("Create GitHub release from the annotated tag")


def job_blocks() -> dict[str, str]:
    content = WORKFLOW.read_text(encoding="utf-8").split("\njobs:\n", 1)[1]
    positions = list(re.finditer(r"^  ([a-z][a-z0-9-]*):\s*$", content, re.MULTILINE))
    return {
        match[1]: content[match.start():positions[index + 1].start()
                          if index + 1 < len(positions) else len(content)]
        for index, match in enumerate(positions)
    }


class ReleaseWorkflowShapeTests(unittest.TestCase):
    def test_source_gate_reports_each_native_exit_code(self) -> None:
        gate = job_blocks()["release-gate"]
        for command in ("cargo fmt", "cargo clippy", "cargo test", "python -m unittest discover",
                        "python scripts/validate_identity.py", "python scripts/verify_extraction.py"):
            with self.subTest(command=command):
                self.assertRegex(gate, r"(?m)^        run: " + re.escape(command) + r"(?: |$)")
        self.assertNotIn("continue-on-error: true", gate)

    def test_fixed_selection_orders_complete_matrix_and_publication(self) -> None:
        jobs = job_blocks()
        self.assertNotIn("package-linux", jobs)
        for name in ("select-release", "package-targets", "aggregate-release-assets", "publish-release"):
            self.assertRegex(jobs[name], r"(?m)^    if: github\.ref_type == 'tag'$")
        self.assertIn("      - release-gate\n      - validate-renderer\n", jobs["select-release"])
        self.assertIn("    needs: select-release\n", jobs["package-targets"])
        self.assertIn("      - select-release\n      - package-targets\n", jobs["aggregate-release-assets"])
        self.assertIn("      - select-release\n      - aggregate-release-assets\n", jobs["publish-release"])
        self.assertNotRegex(jobs["package-targets"], r"(?m)^    outputs:")
        for name in ("package-targets", "aggregate-release-assets", "publish-release"):
            self.assertIn("needs.select-release.outputs.release_tag_object", jobs[name])
            self.assertNotIn("needs.package-targets.outputs", jobs[name])
        self.assertIn("matrix: ${{ fromJSON(needs.select-release.outputs.matrix) }}",
                      jobs["package-targets"])
        self.assertIn("GH_TOKEN: ${{ github.token }}", jobs["publish-release"])
        self.assertIn('subject-checksums: "${{ runner.temp }}/identity-release-assets/SHA256SUMS"',
                      jobs["aggregate-release-assets"])
        self.assertNotIn("subject-path:", jobs["aggregate-release-assets"])
        self.assertNotIn("release-assets/*", publication_run_block())


    def test_selection_upload_basename_matches_written_and_consumed_file(self) -> None:
        jobs = job_blocks()
        names = re.findall(
            r'(?m)^          path: "\$\{\{ runner\.temp \}\}/([^"]+)"$',
            jobs["select-release"],
        )
        self.assertEqual(len(names), 1)
        basename = names[0]
        self.assertNotIn("/", basename)
        self.assertIn('> "${RUNNER_TEMP}/' + basename + '"',
                      run_block("Freeze release selection and target matrix"))
        consumers = re.findall(r'--selection "([^"]+)"', WORKFLOW.read_text(encoding="utf-8"))
        self.assertTrue(consumers)
        self.assertEqual(set(consumers), {"${RUNNER_TEMP}/identity-release-selection/" + basename})

    def test_existing_pins_and_independent_frozen_binding_are_preserved(self) -> None:
        content = WORKFLOW.read_text(encoding="utf-8")
        expected = {
            "actions/checkout": {"3d3c42e5aac5ba805825da76410c181273ba90b1"},
            "actions/setup-python": {"ece7cb06caefa5fff74198d8649806c4678c61a1"},
            "actions/upload-artifact": {"ea165f8d65b6e75b540449e92b4886f43607fa02",
                                        "043fb46d1a93c77aae656e7c1c64a875d1fc6a0a"},
            "actions/download-artifact": {"634f93cb2916e3fdff6788551b99b062d0335ce0"},
            "anchore/sbom-action": {"65f438523a6c695224053b36fa18a54cb7026ea3"},
            "actions/attest-build-provenance": {"977bb373ede98d70efdf65b84cb5f73e068dcc2a"},
            "step-security/harden-runner": {"05e31511f85b41b11d1cf0ef85d0992719546e2c"},
            "actions/setup-node": {"249970729cb0ef3589644e2896645e5dc5ba9c38"},
        }
        uses = re.findall(r"(?m)^\s+uses: ([^@\s]+)@([^\s]+)$", content)
        for action, pin in uses:
            self.assertIn(pin, expected[action], action)
        for name in (
            "Admit the frozen selection before target build",
            "Recheck the frozen selection before target upload",
            "Admit the frozen selection before aggregation",
            "Verify payload and frozen identity before attestation",
            "Verify payload and frozen identity before bundle upload",
            "Create GitHub release from the annotated tag",
        ):
            with self.subTest(step=name):
                block = run_block(name)
                self.assertIn('--expected-commit "${GITHUB_SHA}"', block)
                self.assertIn('--expected-tag-object "${EXPECTED_TAG_OBJECT}"', block)
                self.assertIn('--selection "${RUNNER_TEMP}/identity-release-selection/identity-release-selection.json"', block)
        self.assertNotIn("cargo", run_block("Exercise the actual extracted archive binary"))
        for name in ("Verify payload and frozen identity before attestation",
                     "Verify payload and frozen identity before bundle upload",
                     "Create GitHub release from the annotated tag"):
            with self.subTest(export_gate=name):
                self.assertIn("--asset-list", run_block(name))



@unittest.skipUnless(os.name == "posix" and shutil.which("bash"),
                     "POSIX Bash command doubles do not qualify native platform execution")
class ReleaseWorkflowTests(unittest.TestCase):
    def prepare(self, root: Path, tag: str = "v1.0.0-rc.1", **changes: str) -> dict[str, str]:
        commands = root / "bin"
        commands.mkdir()
        (root / "runner-temp").mkdir()
        for directory in ("identity-release-assets", "identity-release-selection"):
            (root / "runner-temp" / directory).mkdir()
        paths = [root / "runner-temp" / "identity-release-assets" / name
                 for name in ("example archive.tar.gz", "example-µ.zip")]
        for path in paths:
            path.write_bytes(b"local fixture artifact")
        frozen = {"tag": tag, "tag_object_sha": "b" * 40, "commit_sha": "a" * 40,
                  "main_sha": "a" * 40, "version": tag[1:]}
        fixture = root / "admission-fixture.json"
        fixture.write_text(json.dumps(frozen) + "\n", encoding="utf-8")
        (root / "runner-temp" / "identity-release-selection" / "identity-release-selection.json").write_bytes(fixture.read_bytes())
        python = r'''#!/usr/bin/env bash
set -euo pipefail
script="$1"
shift
previous=""
for argument in "$@"; do
  if [[ "$previous" == --selection && ! -f "$argument" ]]; then
    printf "selection file is missing: %s\n" "$argument" >&2
    exit 98
  fi
  previous="$argument"
done
case "$script" in
  scripts/verify_release_admission.py)
    printf "%s\0" "$script" "$@" > "$ADMISSION_ARGUMENTS_FILE"
    printf "admission\n" >> "$CALL_ORDER_FILE"
    if [[ "$ADMISSION_EXIT" != 0 ]]; then exit "$ADMISSION_EXIT"; fi
    previous=""
    for argument in "$@"; do
      if [[ "$previous" == --github-output ]]; then
        printf "tag_object_sha=%s\n" "$EXPECTED_TAG_OBJECT" >> "$argument"
      fi
      previous="$argument"
    done
    cat "$ADMISSION_JSON_FILE"
    ;;
  scripts/release_targets.py)
    printf "%s\0" "$script" "$@" > "$MATRIX_ARGUMENTS_FILE"
    printf "matrix\n" >> "$CALL_ORDER_FILE"
    if [[ "$MATRIX_EXIT" != 0 ]]; then exit "$MATRIX_EXIT"; fi
    printf '%s\n' '{"include":[{"target":"x86_64-unknown-linux-gnu","runner":"ubuntu-24.04","target_id":"linux-x86_64-gnu","archive_format":"tar.gz","binary_name":"identity"}]}'
    ;;
  scripts/release_bundle.py)
    printf "%s\0" "$script" "$@" > "$BUNDLE_ARGUMENTS_FILE"
    printf "bundle\n" >> "$CALL_ORDER_FILE"
    if [[ "$BUNDLE_EXIT" != 0 ]]; then exit "$BUNDLE_EXIT"; fi
    previous=""
    for argument in "$@"; do
      if [[ "$previous" == --asset-list ]]; then
        : > "$argument"
        if [[ "${TRUNCATED_ASSET_LIST:-0}" == 1 ]]; then
          printf "%s\0%s" "$ASSET_ONE" "$ASSET_TWO" > "$argument"
        elif [[ "$EMPTY_ASSET_LIST" != 1 ]]; then
          printf "%s\0" "$ASSET_ONE" "$ASSET_TWO" > "$argument"
        fi
      fi
      previous="$argument"
    done
    ;;
  scripts/verify_release.py)
    printf "%s\0" "$script" "$@" > "$METADATA_ARGUMENTS_FILE"
    printf "metadata\n" >> "$CALL_ORDER_FILE"
    exit "$METADATA_EXIT"
    ;;
  scripts/release_inventory.py)
    printf "%s\0" "$script" "$@" > "$INVENTORY_ARGUMENTS_FILE"
    printf "inventory\n" >> "$CALL_ORDER_FILE"
    ;;
  scripts/package_release.py)
    printf "%s\0" "$script" "$@" > "$PACKAGE_ARGUMENTS_FILE"
    printf "package\n" >> "$CALL_ORDER_FILE"
    ;;
  scripts/qualify_release_archive.py)
    printf "%s\0" "$script" "$@" > "$SMOKE_ARGUMENTS_FILE"
    printf "smoke\n" >> "$CALL_ORDER_FILE"
    ;;
  *) exit 99 ;;
esac
'''
        for name in ("python", "python3"):
            executable = commands / name
            executable.write_text(python, encoding="utf-8")
            executable.chmod(0o755)
        for name, variable in (("gh", "GH_ARGUMENTS_FILE"), ("cargo", "CARGO_ARGUMENTS_FILE")):
            executable = commands / name
            extra = ""
            if name == "cargo":
                extra = ('printf "%s\\0" "$@" >> "$CARGO_HISTORY_FILE"\n'
                         'printf "\\n" >> "$CARGO_HISTORY_FILE"\n'
                         'if [[ "$1" == fetch ]]; then exit "$CARGO_FETCH_EXIT"; fi\n')
            executable.write_text(
                '#!/usr/bin/env bash\nset -euo pipefail\nprintf "%s\\0" "$@" > "$' + variable
                + '"\nprintf "' + name + '\\n" >> "$CALL_ORDER_FILE"\n' + extra,
                encoding="utf-8",
            )
            executable.chmod(0o755)
        environment = {
            **os.environ, "PATH": str(commands) + os.pathsep + os.environ.get("PATH", ""),
            "GITHUB_REF_NAME": tag, "GITHUB_SHA": "a" * 40,
            "GITHUB_OUTPUT": str(root / "github-output"),
            "EXPECTED_TAG_OBJECT": "b" * 40, "RUNNER_TEMP": str(root / "runner-temp"),
            "RELEASE_COMMIT": "a" * 40, "RELEASE_VERSION": tag[1:],
            "RELEASE_TARGET": "x86_64-unknown-linux-gnu", "BINARY_NAME": "identity",
            "ADMISSION_EXIT": "0", "MATRIX_EXIT": "0", "BUNDLE_EXIT": "0", "METADATA_EXIT": "0",
            "EMPTY_ASSET_LIST": "0", "CARGO_FETCH_EXIT": "0",
            "CARGO_HISTORY_FILE": str(root / "cargo-history"), "ADMISSION_JSON_FILE": str(fixture),
            "ASSET_ONE": str(paths[0]), "ASSET_TWO": str(paths[1]),
            "CALL_ORDER_FILE": str(root / "call-order"),
        }
        for name in ("ADMISSION", "MATRIX", "BUNDLE", "GH", "METADATA", "CARGO", "INVENTORY",
                     "PACKAGE", "SMOKE"):
            environment[name + "_ARGUMENTS_FILE"] = str(root / (name.lower() + "-arguments"))
        environment.update(changes)
        return environment

    def run_step(self, root: Path, name: str, environment: dict[str, str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", "--noprofile", "--norc", "-c", run_block(name)],
            cwd=root, env=environment, capture_output=True, text=True, check=False,
        )

    def arguments(self, root: Path, command: str) -> list[str]:
        return [part.decode() for part in (root / (command + "-arguments")).read_bytes().split(b"\0")[:-1]]

    def test_actual_publication_block_preserves_semver_and_explicit_asset_argv(self) -> None:
        for tag, prerelease in (
            ("v1.0.0", False), ("v1.0.0+linux-x64", False), ("v1.0.0+build.7", False),
            ("v1.0.0-rc.1", True), ("v1.0.0-rc.1+linux-x64", True),
            ("v1.0.0-alpha-beta+build.7", True),
        ):
            with self.subTest(tag=tag), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                env = self.prepare(root, tag)
                completed = self.run_step(root, "Create GitHub release from the annotated tag", env)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                expected = ["release", "create", tag, "--verify-tag", "--title",
                            f"Identity {tag}", "--generate-notes"]
                if prerelease:
                    expected.append("--prerelease")
                expected.extend([env["ASSET_ONE"], env["ASSET_TWO"]])
                self.assertEqual(self.arguments(root, "gh"), expected)
                self.assertEqual((root / "call-order").read_text(), "bundle\nadmission\ngh\n")
                self.assertEqual(self.arguments(root, "admission"), [
                    "scripts/verify_release_admission.py", "--repository-root", ".",
                    "--tag", tag, "--expected-commit", "a" * 40,
                    "--expected-tag-object", "b" * 40,
                    "--selection", str(root / "runner-temp" / "identity-release-selection" / "identity-release-selection.json"),
                ])

    def test_failed_bundle_or_admission_prevents_actual_publication(self) -> None:
        for field, value, order in (
            ("BUNDLE_EXIT", "9", "bundle\n"),
            ("ADMISSION_EXIT", "7", "bundle\nadmission\n"),
        ):
            with self.subTest(failure=field), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                env = self.prepare(root, **{field: value})
                completed = self.run_step(root, "Create GitHub release from the annotated tag", env)
                self.assertEqual(completed.returncode, int(value), completed.stderr)
                self.assertEqual((root / "call-order").read_text(), order)
                self.assertFalse((root / "gh-arguments").exists())

    def test_incomplete_verified_asset_list_never_publishes_a_partial_set(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            env = self.prepare(root, TRUNCATED_ASSET_LIST="1")
            completed = self.run_step(root, "Create GitHub release from the annotated tag", env)
            self.assertEqual(completed.returncode, 1, completed.stderr)
            self.assertIn("asset list is truncated", completed.stderr)
            self.assertEqual((root / "call-order").read_text(), "bundle\n")
            self.assertFalse((root / "gh-arguments").exists())

    def test_empty_verified_asset_list_never_calls_admission_or_publication(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            env = self.prepare(root, EMPTY_ASSET_LIST="1")
            completed = self.run_step(root, "Create GitHub release from the annotated tag", env)
            self.assertEqual(completed.returncode, 1, completed.stderr)
            self.assertIn("asset list is empty", completed.stderr)
            self.assertEqual((root / "call-order").read_text(), "bundle\n")
            self.assertFalse((root / "gh-arguments").exists())

    def test_selection_freezes_one_identity_and_primary_matrix(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            env = self.prepare(root)
            completed = self.run_step(root, "Freeze release selection and target matrix", env)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual((root / "runner-temp" / "identity-release-selection.json").read_bytes(),
                             Path(env["ADMISSION_JSON_FILE"]).read_bytes())
            outputs = (root / "github-output").read_text()
            self.assertIn("tag_object_sha=" + "b" * 40 + "\n", outputs)
            self.assertIn("version=1.0.0-rc.1\n", outputs)
            self.assertIn("commit=" + "a" * 40 + "\n", outputs)
            matrix = next(line.split("=", 1)[1] for line in outputs.splitlines()
                          if line.startswith("matrix="))
            self.assertEqual(json.loads(matrix)["include"][0]["target"], env["RELEASE_TARGET"])
            self.assertEqual((root / "call-order").read_text(), "admission\nmatrix\n")

    def test_failed_selection_or_matrix_command_propagates(self) -> None:
        for field, value in (("ADMISSION_EXIT", "8"), ("MATRIX_EXIT", "6")):
            with self.subTest(failure=field), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                env = self.prepare(root, **{field: value})
                completed = self.run_step(root, "Freeze release selection and target matrix", env)
                self.assertEqual(completed.returncode, int(value), completed.stderr)
                if field == "ADMISSION_EXIT":
                    self.assertFalse((root / "matrix-arguments").exists())
                    self.assertFalse((root / "github-output").exists())
                else:
                    self.assertNotIn("matrix=", (root / "github-output").read_text())

    def test_bad_release_metadata_stops_before_cargo(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            env = self.prepare(root, METADATA_EXIT="5")
            completed = self.run_step(root, "Verify exact release metadata and build the selected target", env)
            self.assertEqual(completed.returncode, 5, completed.stderr)
            self.assertEqual((root / "call-order").read_text(), "metadata\n")
            self.assertFalse((root / "cargo-arguments").exists())


    def test_failed_locked_fetch_stops_before_target_build(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            env = self.prepare(root, CARGO_FETCH_EXIT="6")
            completed = self.run_step(root, "Verify exact release metadata and build the selected target", env)
            self.assertEqual(completed.returncode, 6, completed.stderr)
            self.assertEqual((root / "call-order").read_text(), "metadata\ncargo\n")
            self.assertEqual((root / "cargo-history").read_bytes(), b"fetch\0--locked\0\n")
            self.assertEqual(self.arguments(root, "cargo"), ["fetch", "--locked"])

    def test_target_build_inventory_package_and_smoke_use_selected_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            env = self.prepare(root)
            for name in (
                "Verify exact release metadata and build the selected target",
                "Generate target-resolved dependency license inventory",
                "Package the verified selected-target inputs",
                "Exercise the actual extracted archive binary",
            ):
                completed = self.run_step(root, name, env)
                self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual(self.arguments(root, "cargo"),
                             ["build", "--locked", "--release", "--target", env["RELEASE_TARGET"]])
            self.assertTrue((root / "cargo-history").read_bytes().startswith(b"fetch\0--locked\0\n"))
            self.assertEqual(self.arguments(root, "inventory"), [
                "scripts/release_inventory.py", "--repository-root", ".",
                "--target", env["RELEASE_TARGET"], "--source-commit", env["RELEASE_COMMIT"],
                "--output", str(root / "runner-temp" / "identity-release-inputs" / "license-inventory.json"),
            ])
            package = self.arguments(root, "package")
            self.assertIn("target/" + env["RELEASE_TARGET"] + "/release/identity", package)
            self.assertEqual(package[package.index("--source-commit") + 1], env["RELEASE_COMMIT"])
            self.assertEqual(package[package.index("--version") + 1], env["RELEASE_VERSION"])
            self.assertEqual(package[package.index("--selection") + 1],
                             str(root / "runner-temp" / "identity-release-selection" / "identity-release-selection.json"))
            self.assertEqual(self.arguments(root, "smoke"), [
                "scripts/qualify_release_archive.py", "--repository-root", ".",
                "--package-directory", str(root / "runner-temp" / "identity-target-package"),
                "--selection", str(root / "runner-temp" / "identity-release-selection" / "identity-release-selection.json"),
                "--output", str(root / "runner-temp" / "identity-target-package" / "local-archive-smoke.json"),
            ])

    def test_pre_attestation_and_upload_guards_propagate_failure(self) -> None:
        for name in ("Verify payload and frozen identity before attestation",
                     "Verify payload and frozen identity before bundle upload"):
            for field, value in (("BUNDLE_EXIT", "9"), ("ADMISSION_EXIT", "7")):
                with self.subTest(step=name, failure=field), tempfile.TemporaryDirectory() as temporary:
                    root = Path(temporary)
                    env = self.prepare(root, **{field: value})
                    completed = self.run_step(root, name, env)
                    self.assertEqual(completed.returncode, int(value), completed.stderr)
                    expected = "bundle\n" if field == "BUNDLE_EXIT" else "bundle\nadmission\n"
                    self.assertEqual((root / "call-order").read_text(), expected)


if __name__ == "__main__":
    unittest.main()
