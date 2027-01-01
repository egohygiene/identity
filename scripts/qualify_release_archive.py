#!/usr/bin/env python3
# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Execute the explicitly verified archive binary on a matching local host.

No build, network download, system installation or consumer pin mutation occurs.
A passed local archive smoke is not broad native support or physical-hardware
attestation. Only trusted selected release-candidate binaries may be executed.
"""
from __future__ import annotations

import argparse
import ctypes
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

try:
    from scripts import package_release as package
    from scripts.release_smoke import tree_digest
except ModuleNotFoundError:
    import package_release as package
    from release_smoke import tree_digest

SCHEMA = "identity.local-archive-smoke/v1"
COMMAND_NAMES = ("version", "help", "generate-one", "verify-one", "generate-two", "verify-two")
CLAIMS = {"localArchiveExecution": "passed", "downloadedInstall": "not-run",
          "upgradeRollback": "not-run", "published": "not-run"}


def architecture(value: str) -> str:
    values = {"x86_64": "x86_64", "amd64": "x86_64", "arm64": "aarch64", "aarch64": "aarch64"}
    result = values.get(value.lower())
    if result is None:
        raise package.PackageError("host architecture is unknown to this qualification profile")
    return result


def _probe(arguments: list[str]) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(arguments, check=False, capture_output=True, timeout=15,
                              env={**os.environ, "LC_ALL": "C"})
    except (OSError, subprocess.TimeoutExpired) as error:
        raise package.PackageError("host translation probe was unavailable") from error


def linux_process_architecture() -> str:
    """Inspect the current executable's ISA, not a second uname-derived value.

    /proc/self/exe is a fixed kernel-owned process view, intentionally followed;
    no caller-selected path is substituted. Only its first 64 bytes are read.
    This observation is not proof of physical hardware or absence of emulation.
    """
    try:
        with open("/proc/self/exe", "rb") as executable:
            header = executable.read(64)
    except OSError as error:
        raise package.PackageError("Linux process executable ISA is unavailable") from error
    if len(header) != 64 or header[:7] != b"\x7fELF\x02\x01\x01":
        raise package.PackageError("Linux process executable is not known ELF64")
    result = {62: "x86_64", 183: "aarch64"}.get(int.from_bytes(header[18:20], "little"))
    if result is None:
        raise package.PackageError("Linux process executable ISA is unknown")
    return result


def host_observation(target: dict) -> dict:
    system = {"Linux": "linux", "Darwin": "macos", "Windows": "windows"}.get(platform.system())
    if system != target["os"]:
        raise package.PackageError("archive target operating system does not match this host")
    if system == "linux":
        process_arch = linux_process_architecture()
        host_arch = architecture(os.uname().machine)
        sources = {"process": "linux-proc-self-exe-elf64", "host": "linux-uname"}
        mechanism = "linux-kernel-process"
    elif system == "macos":
        # This is explicitly process-reported architecture, cross-checked with
        # the native-architecture and translation sysctl observations below.
        process_arch = architecture(platform.machine())
        hardware = _probe(["sysctl", "-n", "hw.optional.arm64"])
        source = "macos-sysctl-hw-optional-arm64"
        if hardware.returncode == 0 and hardware.stdout.strip() in {b"0", b"1"}:
            host_arch = "aarch64" if hardware.stdout.strip() == b"1" else "x86_64"
        elif (hardware.returncode != 0 and b"unknown oid" in hardware.stderr.lower()
              and process_arch == "x86_64"):
            # Intel Darwin can omit the ARM capability key altogether. Require
            # positive, independent CPU evidence before checking translation.
            vendor = _probe(["sysctl", "-n", "machdep.cpu.vendor"])
            cpu = _probe(["sysctl", "-n", "hw.cputype"])
            if (vendor.returncode or vendor.stdout.strip() != b"GenuineIntel"
                    or cpu.returncode or cpu.stdout.strip() not in {b"7", b"16777223"}):
                raise package.PackageError("Intel Mac vendor and CPU type could not be confirmed")
            host_arch = "x86_64"
            source = "macos-sysctl-intel-vendor-cputype"
        else:
            raise package.PackageError("macOS host architecture could not be observed")
        translated = _probe(["sysctl", "-n", "sysctl.proc_translated"])
        if translated.returncode == 0:
            if translated.stdout.strip() not in {b"0", b"1"}:
                raise package.PackageError("macOS translation observation is unknown")
            if translated.stdout.strip() == b"1":
                raise package.PackageError("translated Rosetta execution is not host-matching evidence")
        elif b"unknown oid" not in translated.stderr.lower():
            raise package.PackageError("macOS translation probe failed")
        # An absent proc_translated key is accepted only when the independent
        # host architecture and process-reported architecture also match.
        sources = {"process": "macos-platform-machine", "host": source}
        mechanism = "macos-sysctl"
    else:
        try:
            from ctypes import wintypes
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.GetCurrentProcess.argtypes = []
            kernel.GetCurrentProcess.restype = wintypes.HANDLE
            kernel.IsWow64Process2.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.USHORT),
                                             ctypes.POINTER(wintypes.USHORT)]
            kernel.IsWow64Process2.restype = wintypes.BOOL
            process_machine = wintypes.USHORT()
            native_machine = wintypes.USHORT()
            if not kernel.IsWow64Process2(kernel.GetCurrentProcess(), ctypes.byref(process_machine),
                                         ctypes.byref(native_machine)):
                raise package.PackageError("Windows host/process architecture probe failed")
            machine_names = {0x8664: "x86_64", 0xAA64: "aarch64"}
            host_arch = machine_names.get(native_machine.value)
            process_arch = host_arch if process_machine.value == 0 else machine_names.get(process_machine.value)
            if host_arch is None or process_arch is None or process_machine.value != 0:
                raise package.PackageError("Windows translated or unknown process architecture")
        except (AttributeError, OSError) as error:
            raise package.PackageError("Windows architecture probe was unavailable") from error
        sources = {"process": "windows-iswow64process2-process", "host": "windows-iswow64process2-native"}
        mechanism = "windows-iswow64process2"
    if process_arch != host_arch or host_arch != target["architecture"]:
        raise package.PackageError("host/process/declared architectures do not all match")
    return {"system": system, "processArchitecture": process_arch, "hostArchitecture": host_arch,
            "architectureSources": sources,
            "translation": {"status": "not-detected", "mechanism": mechanism},
            "physicalHardwareAttested": False}


def run_selected(binary: Path, expected_binary: str, name: str, arguments: list[str],
                 cwd: Path, commands: list[dict], *, timeout: int = 120) -> bytes:
    if name not in COMMAND_NAMES:
        raise package.PackageError("unsupported qualification command")
    if package.sha256(package.regular_bytes(binary, package.MAX_BINARY)) != expected_binary:
        raise package.PackageError("extracted binary changed before execution")
    try:
        result = subprocess.run([str(binary), *arguments], cwd=cwd, check=False,
                                capture_output=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise package.PackageError("selected archive command could not complete within its bound") from error
    commands.append({"name": name, "exitCode": result.returncode,
                     "stdoutSha256": package.sha256(result.stdout),
                     "stderrSha256": package.sha256(result.stderr)})
    if result.returncode:
        raise package.PackageError("selected archive command failed")
    if package.sha256(package.regular_bytes(binary, package.MAX_BINARY)) != expected_binary:
        raise package.PackageError("extracted binary changed during execution")
    return result.stdout


def fixture_digest(root: Path) -> tuple[str, int]:
    for path in root.rglob("*"):
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise package.PackageError("qualification fixture contains a link")
        if not path.is_dir():
            package.regular_bytes(path)
    return tree_digest(root)


def qualify_archive(repository_root: Path, package_directory: Path, output: Path,
                    selection: dict | None = None) -> dict:
    root = Path(repository_root).resolve(strict=True)
    output = Path(output)
    if ".." in output.parts:
        raise package.PackageError("output must not contain parent traversal")
    output = output.parent.resolve(strict=True) / output.name
    if output.exists() or output.is_symlink() or getattr(output, "is_junction", lambda: False)():
        raise package.PackageError("qualification output must be new")
    target, receipt, archive, members = package.load_package(root, package_directory, selection)
    host = host_observation(target)
    fixture = root / "tests" / "fixtures" / "v1" / "valid" / "minimal"
    if not fixture.is_dir() or fixture.is_symlink():
        raise package.PackageError("canonical minimal qualification fixture is unavailable")
    original_fixture = fixture_digest(fixture)
    commands = []
    generated = []
    with tempfile.TemporaryDirectory(prefix="identity-archive-smoke-") as temporary:
        work = Path(temporary)
        extracted = work / "package"
        extracted.mkdir(mode=0o700)
        for name, data in sorted(members.items()):
            path = extracted / name  # Only the verified five fixed names, no extractall.
            with path.open("xb") as destination:
                destination.write(data)
            path.chmod(receipt["members"][name]["mode"])
        binary = extracted / target["binaryName"]
        expected_binary = receipt["binary"]["sha256"]
        version = run_selected(binary, expected_binary, "version", ["--version"], work, commands, timeout=30)
        if version.decode("utf-8").strip() != "identity " + receipt["releaseVersion"]:
            raise package.PackageError("extracted executable version does not match selected source")
        if not run_selected(binary, expected_binary, "help", ["--help"], work, commands, timeout=30).strip():
            raise package.PackageError("extracted executable help was empty")
        for ordinal in ("one", "two"):
            consumer = work / ("consumer-" + ordinal)
            shutil.copytree(fixture, consumer)
            run_selected(binary, expected_binary, "generate-" + ordinal,
                         ["v1-generate", "--repository-root", str(consumer)], consumer, commands)
            run_selected(binary, expected_binary, "verify-" + ordinal,
                         ["v1-verify", "--repository-root", str(consumer)], consumer, commands)
            destination = consumer / "assets" / "identity"
            if not destination.is_dir():
                raise package.PackageError("selected executable did not produce assets/identity")
            digest, count = tree_digest(destination)
            if count <= 0:
                raise package.PackageError("selected executable produced no generated files")
            generated.append({"sha256": digest, "fileCount": count})
        if generated[0] != generated[1]:
            raise package.PackageError("two fresh selected-binary generations differ")
    if fixture_digest(fixture) != original_fixture:
        raise package.PackageError("canonical fixture changed during qualification")
    _, after, after_archive, _ = package.load_package(root, package_directory, selection)
    if after != receipt or after_archive != archive:
        raise package.PackageError("package inputs changed during qualification")
    result = {
        "schema": SCHEMA, "releaseVersion": receipt["releaseVersion"], "sourceCommit": receipt["sourceCommit"],
        "rustTarget": receipt["rustTarget"], "targetId": receipt["targetId"], "selection": receipt["selection"],
        "archiveSha256": receipt["archive"]["sha256"], "binarySha256": receipt["binary"]["sha256"],
        "status": "passed", "executionKind": "host-matching-local-archive", "host": host,
        "commands": commands, "generation": {"first": generated[0], "second": generated[1], "equal": True},
        "preservation": {"archiveUnchanged": True, "binaryUnchanged": True, "fixtureUnchanged": True},
        "claims": dict(CLAIMS),
    }
    with output.open("xb") as destination:
        destination.write(package.json_bytes(result))
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path("."))
    parser.add_argument("--package-directory", type=Path, required=True)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    selected = package.parse_json(package.regular_bytes(args.selection)) if args.selection else None
    receipt = qualify_archive(args.repository_root, args.package_directory, args.output, selected)
    print("local archive smoke passed: " + receipt["rustTarget"])
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (package.PackageError, OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"local archive smoke failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
