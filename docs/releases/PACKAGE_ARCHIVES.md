# Proposed target archives and local archive smoke

Status: **draft implementation; execution not run, 2026-11-30**. The managed
workspace failed before shell availability. The Python modules, archive
roundtrips, supplied tests and native smoke in this checkpoint have **not**
been executed. Static review and remote Git object preservation are narrower
evidence. Do not turn these authored commands into a green compatibility cell.

This extends [ADR-0019](../decisions/ADR-0019-immutable-release-contract.md) and
the proposed multi-target release decision without changing either disposition.
[Target definitions](TARGETS.md) remain distinct from project output profiles.
No version, tag, canonical branding source, native support or publication is
selected by these helpers. Historical v1.0.0 artifacts remain unchanged.

## Package inputs and outputs

[scripts/package_release.py](../../scripts/package_release.py) takes one
explicitly selected binary, target license inventory and SPDX document. The
target must be known; version must match both Cargo and renderer; source must
match clean tracked HEAD. An optional selection file binds the existing four
release identity fields, while initial main observation is not frozen identity.
Reading that JSON does not authenticate remote refs: the workflow retains
actual annotated-tag admission immediately before consequential operations.

The output directory must be new under an existing parent. It contains exactly:

- The archive named by the target table and plain package version.
- A deterministic target-receipt.json using identity.target-package/v1.

The fixed archive inventory is the binary (identity or identity.exe),
LICENSE, LICENSE_INVENTORY.json, SBOM.spdx.json and README.txt.
The repository license and generated runtime/install guidance are part of the
payload. The target inventory must bind the exact releaseVersion,
sourceCommit and rustTarget, report the resolved normal/build closure and
have no missing declarations. The SPDX document remains a provided source/build
scan; packaging does not relabel it as exact target linked-runtime content.

Tar metadata uses numeric owner/group zero, empty owner names and mtime zero;
gzip has no filename and timestamp zero. ZIP uses fixed 1980 metadata and Unix
regular-file modes. The binary has mode 0755 and other members 0644 in both
formats. Member order is fixed. Verification checks the fixed outer gzip
header without recompressing the deflate stream. Repeatability is for identical provided bytes
and packaging/compression implementation; no reproducible compiled-binary or
universal cross-compressor claim follows.

Example command shape, after actual paired-version/source admission and an
explicit target build (the variables denote those reviewed inputs):

~~~sh
python scripts/package_release.py \
  --repository-root . \
  --target "$RUST_TARGET" \
  --version "$VERSION" \
  --source-commit "$SOURCE_COMMIT" \
  --binary "$SELECTED_BINARY" \
  --license-inventory "$TARGET_LICENSE_INVENTORY" \
  --sbom "$SOURCE_BUILD_SPDX" \
  --selection release-selection.json \
  --output-directory target-package
~~~

The receipt binds the source/version/target, optional frozen selection, runtime
requirements, archive and binary length/hash and exact member length/hash/mode.
ELF64, thin Mach-O64 and PE32+ headers establish only format and CPU agreement.
They do not establish a working executable, inferred ABI/minimum OS/libc,
native support, downloaded installation, upgrade or actual availability.

Inputs must be bounded regular leaves; symbolic-link/junction leaves, traversal,
special files and changed inputs fail. The explicitly supplied parent is
resolved, including ordinary system aliases such as macOS /var. This is a
trusted serialized developer operation, not a sandbox for a hostile concurrent
filesystem writer. The helper never overwrites an existing destination.
An I/O failure can leave its own newly created partial directory for inspection.

## Verify and execute the extracted binary

[qualify_release_archive.py](../../scripts/qualify_release_archive.py) verifies
the complete package and writes only its five known members into a fresh private
temporary prefix. It executes that exact extracted binary; it does not run Cargo
or substitute a host-default build. Version/help and two independent fixture
generation/verification pairs are bounded. Generated output digests/counts must
match, and source fixture, selected binary and package inputs must remain intact.

~~~sh
python scripts/qualify_release_archive.py \
  --repository-root . \
  --package-directory target-package \
  --selection release-selection.json \
  --output target-package/local-archive-smoke.json
~~~

The new output file must not already exist. This explicitly adds the third
known package-directory file local-archive-smoke.json, using
identity.local-archive-smoke/v1. Package receipt claims remain immutable.

The six command names are version, help, generate-one, verify-one,
generate-two, verify-two. Only zero exits, matching digests and preserved
inputs produce a passed receipt. Logs are represented by output hashes;
private temporary paths are not serialized.

Observed OS, process and host architecture must agree with the target. The
receipt records hostArchitecture and explicit architectureSources. Linux reads
a bounded ELF header from the current process's kernel-owned /proc/self/exe
view, separately from uname's host-reported architecture. macOS labels its
platform.machine value as process-reported and cross-checks hardware architecture
and Rosetta sysctls. Windows uses the process/native values of IsWow64Process2.
Unknown or observed translated contexts fail. These are bounded host-matching
observations, not independent physical hardware attestation or detection of
every possible hypervisor/emulator.

The smoke establishes local archive execution only. Published download,
clean installation, offline availability, upgrade/uninstall/rollback,
minimum-runtime qualification and release availability retain independent
evidence under the [release plan](NEXT_RELEASE_MATRIX.md).

Archive JSON metadata is limited to16MiB and64 nested object/array levels.
Duplicate keys, nonfinite constants and numeric exponents that overflow the
local finite-float representation are refused before package admission.
Quoted or escaped bracket characters do not consume the nesting budget.
