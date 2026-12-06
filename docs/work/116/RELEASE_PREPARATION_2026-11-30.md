# Release preparation sprint — 2026-11-30

## Executed qualification — December 6, 2026

PRs #170 through #173 are merged in dependency order; #174 is the current
qualified candidate. The earlier failed-startup limitation below is historical.
Local execution at clean source `d0c2805b94c71545202e7bcc681d6d98ac78471e`
passes 119 Rust tests (four independently invoked process workers are ignored
as standalone cases), 350 Python checks (348 passes/two existing skips), and
424 renderer tests. The pinned native Task 3.45.3 avoids npm-launcher
interception by command-test doubles; no test assertions were weakened.

All 88 focused release tests and 16 archive controls pass. Real Git regression
controls repair archive source/HEAD changes before output reservation; bundle
parsing rejects nested positive/negative exponent overflow. The matching
helpers were backported to their owning PRs before merge. Original action,
font, approved PNG, schema and Rust/product source remain unchanged.

The exact qualified Docker browser profile passes nine positive cases, an
intended visual rejection and restored pass without skips/retries. Host-only
visual mismatch remains diagnostic font-environment evidence. Actual Kern
PNG downloads, rights/alt/keyboard, narrow layout and static reduced-motion
checks pass without changing approvals.

A real Linux debug source candidate produces two byte-identical archives and
passes six commands through the exact extracted binary. Two 14-file output
trees match. Real Syft source SPDX and conservative target Cargo metadata are
recorded separately from linked-binary licensing. This is local candidate
evidence, not an official new release or other-native-platform qualification.

Current parent integration preserves all tested product/helper bytes. Hosted
Actions are skipped. All support rows remain planned; historical v1.0.0 is
immutable. Root brand-source packet selection, actual new release-backed
publication and Mantle adoption remain independent #98 acceptance.

## Historical preparation record — November 30, 2026

The five previous drafts are merged in parent order: Identity #167, #168 and
#169; Aether #143 and #144. Identity main is
`a2cba4d853ce93fe24a12a01cfc37cf7d741cf40`; Aether main is
`7abe9b59d3eb98c42a3ce54cf4cfc7b55474e139`.

Identity #80, #82 and #88 are closed after independent acceptance
reconciliation. Merged Identity main and reviewed leaf44daf have the same
Git tree `c601fd4090a35d571baf263c0ff7f00d31eab31d`; retained November22-23
executions keep their original sources/dates. No new execution was inferred
from merge. Only #70, #98 and #116 remain open; Aether #38 remains open.

## New draft stack

Review parents before children. This is source preparation, not merge-ready
qualification. Every checkpoint includes current continuity, test source and
an explicit blocked validation action.

1. **Target contract** — [draft #170](https://github.com/egohygiene/identity/pull/170).
2. **Deterministic archives and extracted-binary smoke** — [draft #171](https://github.com/egohygiene/identity/pull/171).
3. **Target-aware license metadata** — [draft #172](https://github.com/egohygiene/identity/pull/172).
4. **Closed bundle manifest, checksums and compatibility** — [draft #173](https://github.com/egohygiene/identity/pull/173).
5. **Multi-target workflow and frozen admission** — [draft branch](https://github.com/egohygiene/identity/tree/codex/98-release-workflow-20261130).

The machine-readable target plan has four primary scheduling rows (Apple
Silicon/Intel macOS, Linux GNU x64 and Windows MSVC x64) and four conditional
ARM64/musl expansion rows. All remain planned; minimum OS/libc values are
unknown. Runtime Python3.11+ applies to v1 initialization/source preflight and
is not bundled.

Archives contain the exact binary, source LICENSE, target inventory, provided
SPDX and runtime guidance. A separate qualifier selects the verified extracted
binary without rebuilding. Inventory uses the target-filtered normal/build
graph while retaining proc/build dependencies and excluding dev-only edges;
the historical full-lockfile report and Syft scan remain distinct.

The bundle binds exact source/version/target/selection/file inventories and
generates the human matrix and checksums from the same data. Preparation can
report missing smoke evidence. Publication argv requires all four primary
bound archive-smoke receipts; candidates cannot export it. Known VM/native
observations are not a new physical-hardware-attestation gate.

The workflow freezes one admitted identity before its matrix. Each target,
aggregation and publication binds the same tag object, source and version.
Initial observed main is not a frozen equality gate: later valid main advance
retains the existing ancestry semantics. Final outputs use fresh runner-temp
paths and a closed file list, preserving canonical `release/` config. No
publication wildcard or arbitrary completing-row output selects the release.

## What was actually checked

Available checks are GitHub object/ref/blob/tree/parent scope verification,
source review by independent agents, and orchestration JavaScript JSON,
field/regex/reference/lexical checks. These are limited checks, not Python
parsing, Bash/YAML execution, full JSON Schema conformance or official EgoLint.

Source reviews found and repaired schema/reader drift, namespace import
context, metadata type/placeholder guards, malformed source normalization,
process/host observation labels, portable test mocks, GZIP profile drift,
selection-file naming and publication binding. Test source accompanies the
changes, but no passing runtime result is claimed.

## Execution limitation

The selected managed workspace failed startup with an executor connection
recovery timeout. All new Python/tests/CLI/Cargo metadata/archive roundtrips,
selected-binary smoke, workflow parsing/command doubles, native support and
hosted CI checks are **NOT RUN**. The source was saved through GitHub's atomic
tree/commit/ref tools on new draft branches; main stayed unchanged after the
authorized merges. No tag, release, deployment or hosted workflow dispatch
occurred. No replacement machine or private diagnostic logs were requested.

## Resume and validate before merge

Use a working executor and the final draft leaf. First inspect applicable
instructions and current provider state, then run the focused release tests
and actual helper CLI paths:

```sh
python scripts/release_targets.py validate --repository-root .
python scripts/release_targets.py matrix --repository-root . --cohort primary
python -m unittest discover -s tests -p 'test_release_*.py' -v
python -m unittest discover -s tests -p 'test_package_release.py' -v
python scripts/verify_docs.py
python scripts/build_identity_validator.py --check
python scripts/verify_extraction.py
```

These are planned commands, not results. The archive test module also contains
the qualifier controls; there is no separate qualifier test module.
 Include the archive test module separately from
the `test_release_*.py` discovery pattern. Run the existing documentation,
validator-bundle, extraction and required frontend checks as appropriate.
Do not infer execution from source review.

Exercise a real Linux source-candidate archive roundtrip and the exact
extracted binary. Test target metadata from a prepared locked Cargo cache.
Validate complete/missing/extra/mixed bundles and the actual workflow command
blocks against their authored command doubles. Record the exact revision,
OS/image/toolchain/runtime context, arguments, exit status and remaining gaps.
Fix demonstrated failures before broadening or repeating checks.

Then complete the final exact-candidate native/support cohort qualification,
actual Identity self-source/rights and public generation/download/publisher
acceptance, finite reviewed version/commit/artifact selection, real
release-backed download/site rollback and contrasting Mantle upgrade/drift/
rollback under existing #70/#98. Aether #38 retains companion remote
install/update/deprecation/rollback and observed-use/release proof. Reconcile
#116 last.

[Machine-readable checkpoint and limits](release-preparation-20261130/checks.json) accompany this handoff.

## Preserved boundaries

Historical v1.0.0 is immutable. No new version/tag, crates.io publication,
signer identity, organization-wide defaults, root canonical `.identity/`,
human review instant or creative approval was selected. Previously confirmed
brand facts remain recorded; the new concrete source packet remains
unselected. A clarification reply was not treated as approval.

Reference accepted ADR-0019 and proposed ADR-0036; the latter remains proposed
with null approval and in-progress implementation. Source/tests/metadata do not
accept an ADR or establish publisher identity. Existing neighboring policy,
publication and fleet-adoption owners retain their boundaries.
