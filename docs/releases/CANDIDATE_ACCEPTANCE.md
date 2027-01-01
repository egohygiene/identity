# Source candidate acceptance before a new release

This guide separates a useful local Mac trial from a supported public release.
The [December 6 engineering closeout](../work/116/ENGINEERING_CLOSEOUT_2026-12-06.md)
is the executed baseline. The
[December 7 review](../work/98/SOURCE_APPROVAL_2026-12-07.md) covers the
selected source packet. The [browser pack](../identity/browser-pack.md)
adds derived web and PWA outputs. The [December 24 Linux rehearsal](../work/176/ADOPTION_READINESS_2026-12-24.md)
tested the resulting source on one host. Repeat the checks for the actual
candidate and each proposed shipping target.

Historical `v1.0.0` stays unchanged. Cargo and renderer still declare
`1.0.0`; the proposed successor `v1.1.0` is not selected. Distinguish
same-version candidates by full source commit and binary/archive digests,
rather than reporting them as a published semantic-version upgrade.

## First useful Mac trial

Select a reviewed full source commit and a fresh user-owned installation
prefix. Check the actual host architecture and whether the shell, Python and
binary run natively; translated execution is separate diagnostic evidence.
Prebuilt users do not need a Rust compiler, Node, Task or a browser.
A locked source install needs the repository's pinned Rust toolchain.
The embedded v1 initializer and source preflight need Python 3.11+, with no
extra Python packages. Check the interpreter actually selected, including
`IDENTITY_PYTHON` when used.

Record the exact candidate pin, OS version, process/hardware architecture,
Python version and selected executable hash. Exercise help/version, explicit
v1 candidate initialization, generation and read-only verification in a
disposable consumer. Preserve unrelated files, existing v0/v1 source and
generated-state ownership. The [initializer guide](../consumers/V1_INITIALIZATION.md)
describes requests, non-clobber behavior and manual review/adoption;
`init` remains the legacy v0 command.

A satisfactory first trial means the user's actual machine can install the
selected candidate and complete that disposable journey with clear diagnostics,
without changing real project source. Missing runtime, conflicting destination
or malformed request must fail with actionable recovery and no silent repair.
Retain the report and review it before selecting the final release candidate.
This result qualifies only the observed Mac/source/commands. It does not
qualify the other Mac architecture, Windows, a Linux ABI, official downloads,
signing/notarization, minimum supported OS, or every recovery scenario.

## Real Identity source round trip

For a focused regression check from the repository root, run

~~~sh
cargo test --locked --test v1_consumer identity_self_kit_matches_the_checkout_and_refuses_drift
~~~

For a trusted installed binary, run the same isolated probe directly with
the selected Python 3.11+ interpreter and an absolute executable path.

~~~sh
python3 -I -B tests/probes/identity_self_kit.py "$IDENTITY_CANDIDATE_BINARY"
~~~

The probe validates the actual checkout, generates two independent copies,
checks all selected bytes and exercises drift refusal and restoration.
It also checks the eight local download targets. Browser navigation, a real
release download and the live site require separate evidence.

For a release record, use the manual checks below as well.
Set `IDENTITY_CANDIDATE_PYTHON` to the trusted Python 3.11+ executable selected
for this trial, and export `IDENTITY_PYTHON` to that same value for the native
CLI commands. Standalone helpers use the explicitly invoked interpreter; they
do not themselves consult the CLI's `IDENTITY_PYTHON` override.

1. Compare the exact root source to the [application inventory](../work/98/source-application-20261207.json).
   At the January audit, only `.identity/brief.md` and
   `.identity/targets/profiles.json` differed from the applied December 7
   tree. Review the [web/PWA change](../identity/browser-pack-verification.json)
   separately. Check masters, rights and approvals against the original
   subjects, and reconcile any further change before proceeding.
   Create two fresh disposable consumers from the same canonical source and
   existing legacy assets. Inventory those legacy files before generation.
2. Run the authoritative standalone validator with `--snapshot` against each
   consumer, then use one exact selected native binary:

   ~~~sh
   "$IDENTITY_CANDIDATE_PYTHON" scripts/validate_identity.py \
     --repository-root "$IDENTITY_CONSUMER_ONE" --format json --snapshot
   "$IDENTITY_CANDIDATE_BINARY" v1-generate \
     --repository-root "$IDENTITY_CONSUMER_ONE"
   "$IDENTITY_CANDIDATE_BINARY" v1-verify \
     --repository-root "$IDENTITY_CONSUMER_ONE"
   ~~~

   Repeat for the second fresh consumer. Compare complete generated inventories
   and bytes, while proving canonical source and every pre-existing legacy
   file remain unchanged. Do not invent `replace-unmanaged:` or
   `replace-drifted:` approvals to bypass a collision.
3. In a separate disposable copy, change one generated file. Require
   `v1-verify` to fail and preserve both the changed output and canonical
   source. Restore the captured generated bytes and require a clean verify.
4. Check the two reviewed core SVG masters, their descriptors and accessible
   names. The current model also advertises three web favicons and three
   PWA icons. Follow all eight rendered links under the selected base path.
   For each, compare the downloaded bytes to the target hash in the compiler
   manifest and the model's `sourceSha256` to the originating SVG. A PNG
   has its own output digest. Check media types, filenames, dimensions and
   favicon legibility. Preserve optional omissions, Kern's separate package
   and the original approval records.

Record actual source/binary identities, commands, exits, complete output
digests and scope. Place generated source artifacts or publisher configuration
in a reviewable change only after this proof succeeds. The canonical root
application alone does not prove a complete public Brand Kit.

## Build an unpublished native archive

Use a clean tracked checkout at the exact selected full commit. Choose only
the actual matching target: `aarch64-apple-darwin` for native Apple Silicon or
`x86_64-apple-darwin` for native Intel. A Linux build does not prove either.
Obtain the actual source/build SPDX scan with the reviewed Syft tooling;
a hand-authored SPDX stub is not scan evidence.

The following variables denote actual selected values and new output paths.
Keep package/inventory outputs outside canonical `release/` configuration.

~~~sh
"$IDENTITY_CANDIDATE_PYTHON" scripts/verify_release.py --repository-root .
cargo fetch --locked
cargo build --locked --release --target "$IDENTITY_CANDIDATE_TARGET"
"$IDENTITY_CANDIDATE_PYTHON" scripts/release_inventory.py \
  --repository-root . --target "$IDENTITY_CANDIDATE_TARGET" \
  --source-commit "$IDENTITY_CANDIDATE_COMMIT" \
  --output "$IDENTITY_CANDIDATE_WORK/license-inventory.json"
"$IDENTITY_CANDIDATE_PYTHON" scripts/package_release.py \
  --repository-root . --target "$IDENTITY_CANDIDATE_TARGET" \
  --version "$IDENTITY_CANDIDATE_VERSION" \
  --source-commit "$IDENTITY_CANDIDATE_COMMIT" \
  --binary "$IDENTITY_CANDIDATE_BINARY" \
  --license-inventory "$IDENTITY_CANDIDATE_WORK/license-inventory.json" \
  --sbom "$IDENTITY_CANDIDATE_SPDX" \
  --output-directory "$IDENTITY_CANDIDATE_PACKAGE"
"$IDENTITY_CANDIDATE_PYTHON" scripts/qualify_release_archive.py \
  --repository-root . --package-directory "$IDENTITY_CANDIDATE_PACKAGE" \
  --output "$IDENTITY_CANDIDATE_PACKAGE/local-archive-smoke.json"
~~~

For this unpublished route, omit `--selection` from packaging and smoke.
Both receipts then have null release selection. Archive smoke executes the
exact extracted binary without rebuilding and compares two generated trees.
It establishes matching-host archive execution, not official downloaded
installation or a minimum-OS compatibility guarantee.

For a bounded candidate bundle, use a four-key selection with
`tag: null`, `tag_object_sha: null`, the actual full `commit_sha` and
the actual paired package `version`. Put the target package under its
configured target-ID directory in a new input parent. Repeat the same explicit
target on both commands:

~~~sh
"$IDENTITY_CANDIDATE_PYTHON" scripts/release_bundle.py assemble --candidate \
  --repository-root . --selection "$IDENTITY_CANDIDATE_SELECTION" \
  --target "$IDENTITY_CANDIDATE_TARGET" \
  --inputs "$IDENTITY_CANDIDATE_INPUTS" --output "$IDENTITY_CANDIDATE_BUNDLE"
"$IDENTITY_CANDIDATE_PYTHON" scripts/release_bundle.py verify --candidate \
  --repository-root . --selection "$IDENTITY_CANDIDATE_SELECTION" \
  --target "$IDENTITY_CANDIDATE_TARGET" --bundle "$IDENTITY_CANDIDATE_BUNDLE"
~~~

Candidate mode cannot export a publication asset list. It must not invent an
annotated-tag object, dispatch the release workflow or reuse the historical
`v1.0.0` tag to represent newer bytes.

## Exit to the successor release

After source-changing fixes and the actual Mac trial, select the semver-compatible
successor and exact merged commit. Reconcile Cargo, renderer, changelog,
documentation and runtime policy before final qualification. The
[release process](RELEASE_PROCESS.md) and
[distribution plan](NEXT_RELEASE_MATRIX.md) retain the complete release gate.

The current release-mode bundle requires all four primary target packages and
their bound passing extracted-binary smoke receipts: Apple Silicon macOS,
Intel macOS, Linux x86-64 GNU and Windows x86-64 MSVC. Record actual ABI/minimum
OS/runtime evidence; do not infer it from runner labels. Expansion targets and
native package-manager channels remain separately conditional.
All static support rows remain planned until their own support evidence exists.

Only after the finite version/commit/tag/artifact review may the actual release
be published. Verify its downloaded bytes, integrity/authenticity, clean install,
upgrade/uninstall/rollback and availability. Then prove the real public
kit/site restore and released Mantle upgrade/drift/rollback under
[#98](https://github.com/egohygiene/identity/issues/98).
[#116](https://github.com/egohygiene/identity/issues/116) closes last.
Do not require those release-evidence issues to be closed before the release
work that satisfies them.

Decision impact: reference ADR-0012/0019 and proposed ADR-0035/0036. This guide
implements the existing source, approval and immutable-release boundaries;
it promotes no ADR or platform support state.
