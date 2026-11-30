# Multi-target release workflow

This is prepared workflow source under [#98](https://github.com/egohygiene/identity/issues/98),
not a new release or a passing platform matrix. The November 30 executor failed
to start; Python, Bash, YAML parser, Syft, native build/install and hosted workflow
checks were **not run** for this checkpoint. The proposed
[ADR-0036](../decisions/ADR-0036-evidence-backed-multi-target-releases.md) retains
null approval, while [ADR-0019](../decisions/ADR-0019-immutable-release-contract.md)
continues to govern immutable paired versions and publication.

## One selection through the entire graph

The existing source-install and renderer gates remain. Tag-only release jobs
then follow this order:

1. `select-release` runs the existing remote annotated-tag admission and freezes
   its JSON plus the primary matrix from [target data](../../release/targets.json).
2. `package-targets` consumes that selection, explicitly builds its Rust target,
   creates a resolved license inventory and separately scoped source/build SPDX
   inventory, packages the archive and exercises the actual extracted binary.
3. `aggregate-release-assets` requires every expected target directory and bound
   receipt, assembles the exact manifest/checksums/compatibility output, rechecks
   actual bytes and remote selection, and attests the verified checksum subjects.
4. `publish-release` verifies the downloaded bundle, reads only its explicit NUL
   asset list, rechecks the frozen selection, and invokes GitHub with an argument
   array. There is no publication asset glob.

Selection files, inventory inputs, package directories and aggregate outputs live
under fresh job-owned `RUNNER_TEMP` prefixes. The canonical repository `release/`
contains target configuration/schema and is never an asset upload root.

Matrix job outputs never choose the release tag object. All jobs receive it
from the single selection job. The existing optional `--expected-tag-object`
check remains, and `verify_release_admission.py --selection FILE` additionally
compares the supplied tag, tag object, commit and version with actual admission
before success output. Malformed, duplicate, unexpected, oversized, symbolically linked and
mixed selections fail. Optional `main_sha` records an observation; current
remote main may advance while the selected release remains its ancestor.

The target build step explicitly fetches the committed lockfile with
`cargo fetch --locked` before the target build and offline metadata inventory.
A native build alone may not cache every locked package manifest needed by
Cargo metadata. Fetch failure stops before build; the inventory does not fall
back online or change its graph scope.

The original action pins, permissions boundary, token wiring, tag-only
publication and stable/prerelease classifier are retained. New packaging work
does not create or move a tag, choose the next version, dispatch a hosted
workflow, replace historical v1.0.0 assets, approve an ADR or adopt brand source.

## Artifact and evidence boundaries

Target archives and receipts bind exact source, version, target and input
hashes. The target-native helper exercises the extracted artifact without
rebuilding through the host-default Cargo path. Source/workspace SBOM scope,
resolved target build dependencies and native/local archive observations remain
distinct; neither inventory is automatically a complete binary/runtime SBOM.

The selected native runner labels are scheduling inputs. They do not establish
a minimum supported OS/libc or physical hardware provenance. Observed host,
architecture/translation and executable format checks govern local execution;
published download/install, upgrade/rollback and support evidence stay separate.

The aggregate download pattern uses the existing action's Minimatch brace
support to collect Linux/macOS/Windows candidate directories. The bundle
verifier then rejects a missing, extra, duplicate or mixed target set; the
pattern itself is not acceptance. A selection artifact and browser evidence
have separate names and are outside the target set.

The existing attestation pin supports `subject-checksums`. It receives the
strictly verified `SHA256SUMS`, covering its exact declared subjects without a
wildcard. The checksum file excludes itself to avoid a self-hash cycle.
Publication rereads/verifies the exact payload and fails on an empty asset list.
Candidate bundle mode cannot supply a publication list. In real release mode,
exporting that list additionally requires passing, source/archive/binary-bound
local-archive smoke records for all four primary targets. The same export gate
runs before attestation, bundle upload and publication; preparation-only bundles
may remain inspectable without that evidence.

These checks assume the owned runner and serialized artifact directories are
trusted. Remote admission observes a ref at each call; it cannot make the later
GitHub API publication atomic with that observation. Do not weaken this boundary
into a signature, physical-native, minimum-platform or race-free guarantee.

## Checks to run when execution is restored

Run the focused release modules and workflow parser before release selection:

```bash
python -m unittest discover -s tests -p 'test_release_admission.py' -v
python -m unittest discover -s tests -p 'test_release_workflow.py' -v
python -m unittest discover -s tests -p 'test_release_targets.py' -v
python -m unittest discover -s tests -p 'test_package_release.py' -v
python -m unittest discover -s tests -p 'test_release_inventory.py' -v
python -m unittest discover -s tests -p 'test_release_bundle.py' -v
python scripts/verify_docs.py
```

The checked-in workflow tests exercise its actual literal Bash with command
doubles. They must verify failure propagation, selection binding, explicit
target/archive arguments, closed publication argv and prerelease behavior.
They do not execute real builds, attestation or publication. Admission tests use
disposable real local Git remotes, including changed tag annotations and an
advancing valid main branch. The new optional selection check preserves the
existing no-selection API/output behavior.

Finally qualify the actual produced archives and selected support cohorts, then
the published bytes and consumer upgrade/rollback paths. Keep #70/#98 open
through their actual acceptance, and reconcile #116 last.
