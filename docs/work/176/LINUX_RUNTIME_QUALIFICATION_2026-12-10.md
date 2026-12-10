# Current Linux source and installation qualification

Refs [#176](https://github.com/egohygiene/identity/issues/176). Functional source
`4dbff061aa3e49461108b62a33facdd6263322ea` follows the verified main
`538fe98bc0136812db25a04bcb8b8296dd2bf75b`. This is a local Linux x86_64
source-candidate checkpoint, not a published successor to the historical
`v1.0.0` release. The package version remains `1.0.0`.

## Repairs and observed behavior

The existing finite/deep JSON, token metadata, SVG string-resource confinement
and token projection repairs were already present on main. Current execution
qualifies those existing changes rather than recreating them. The published
[disposable audit recipe](PROBES.md) now runs against the exact candidate:
ordinary validation/generation/verification pass; finite/overflow/deep JSON and
invalid metadata refuse; CSS collisions refuse generation; quoted TypeScript
names are escaped; external SVG image references refuse raster output. All
thirteen probe cases preserve their prepared source. Refused output does not
establish an exhaustive image-parser or operating-system sandbox claim.

The runtime continuation addresses AUDIT-007:

- The two embedded source-preflight/initializer Python launches share a
  60-second total deadline, including blocked input delivery, and a 4 MiB limit
  on each captured output stream. Arguments, isolated `-I -S` execution and
  embedded trusted code are preserved. Consumer Python code never executes.
- Unix launches have their own process group; failure cleanup stops owned
  descendants and reaps the leader. Linux regressions cover a stalled input
  pipe, each oversized output pipe and a descendant retaining a pipe after
  leader exit. Windows descendant behavior is not newly qualified.
- Authoritative source reads admit regular files up to 16 MiB. Snapshot
  admission additionally limits distinct files to 4096 and total captured bytes
  to 64 MiB; repeated verification does not consume the budget again. Existing
  128-container JSON depth and finite-number rules remain. Rust source/model
  rereads and snapshot revalidation retain the per-file bound after preflight.
- Invalid admission preserves the consumer and creates no generated output.
  The initializer also refuses oversized interpreter output without forwarding
  it or creating a candidate. These are finite data/process limits, not OS-wide
  memory/CPU quotas or support for arbitrary executable interpreters.

A real cold managed installation found a second bug. Runtime-only tests near an
existing checkout passed, but the installed self-test failed at
`legacy-v0-validate` after the installer's temporary build checkout was removed.
The legacy loader used compile-time `CARGO_MANIFEST_DIR/profiles`. The candidate
now embeds the eight unchanged compiler-owned legacy JSON profiles. Their IDs,
versions and bytes remain canonical; the inventory guard detects a newly added
profile that was not bundled. No consumer profile source or approval changed.
The failed managed report remains its own subject; later success is not
retroactive qualification of that candidate.

## Exact validation boundaries

The current source has offline Rust release/all-feature tests, strict
all-target/all-feature Clippy, 451 Python tests (two explicit skips), generated
validator parity and focused source/runtime controls. The Python suite includes
mocked Docker refusal cases; its output is not an actual Docker qualification.
Rust ignored tests and untested platform/tool scopes remain explicit in the
[machine-readable summary](LINUX_RUNTIME_QUALIFICATION_2026-12-10.json).

Two independently prepared standalone installer ZIP apps from the first runtime
candidate were byte-identical. The final installer is prepared from the exact
final source and validates its committed inputs. Actual managed source builds
use fresh private source/Cargo directories and exact Rust 1.97.1, commit and
Git tree; those temporary build directories are removed before installed smoke.
The initial wrong-checkout/source selection was correctly refused before
installation; it is distinct from the later valid source builds.

Actual current Identity source and the contrasting Mantle consumer retain exact
Git/source/approval bindings. The existing native authoring/lifecycle proof
exercises repeat generation, incomplete candidate refusal, explicit import,
artifact/source drift refusal, captured-byte restoration and Python-independent
inspection/clean no-op recovery. The local loopback artifact proof additionally
checks digest/path/prefix refusal, distinct candidate replacement and exact
baseline output rollback. It does not authenticate an official download.

Final managed installation, standalone doctor/self-test, prefix rollback,
reactivation, drift refusal and uninstall results are recorded in the summary.
No result from the earlier failed managed candidate is relabeled as passed.

## Reproduce without changing an existing installation

Use a clean checkout at the exact functional revision above, an existing trusted
Python 3.11+, Git and the pinned Rust toolchain. Supply a new private prefix and
new output locations. No Node, browser, Task or shell-profile modification is
needed for installed CLI use.

```sh
python3 -I scripts/build_installer.py --repository-root . \
  --source-commit 4dbff061aa3e49461108b62a33facdd6263322ea \
  --output /review/new-identity-install.pyz
python3 /review/new-identity-install.pyz source --repository-root . \
  --source-commit 4dbff061aa3e49461108b62a33facdd6263322ea \
  --source-tree a7f24b58e104965ab26ac0f616c6a06aacbe7ab4 \
  --prefix /review/new-identity-prefix
/review/new-identity-prefix/bin/identity doctor --format json
/review/new-identity-prefix/bin/identity self-test \
  --output-directory /review/new-self-test
```

Inspect the genuine receipt before adopting the prefix. Rollback requires a
retained installation in that same owned prefix. Uninstall refuses changed or
unowned content; preserve and inspect it rather than deleting user edits.

## Remaining acceptance and decision impact

The actual user's native Mac trial, other target cohorts/minimum runtimes,
current dependency advisory reachability, official download/signing/attestation,
immutable successor publication and released-consumer acceptance remain under
#176/#98/#116. No new creative approval, historical ADR disposition, tag,
release, deployment, host preference or fleet rollout is implied. Earlier
native Intelligence/Compare and public Pages evidence remains unchanged.

ADR not required: these fixes implement the existing local-source, immutable
release and installed-runtime boundaries. Reference accepted ADR-0012,
ADR-0008 and ADR-0019, proposed ADR-0033/ADR-0037, and the existing
[dependency policy](../../DEPENDENCY_POLICY.md); their human lifecycle states
are preserved. The pinned Aether decision-impact skill was loaded from its
reviewed `dc8a16851f452763ef4f7fbe4bf057d4500b1921` source. Continuity records
current evidence without adopting an official released conformance claim.
