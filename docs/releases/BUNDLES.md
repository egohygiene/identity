# Closed release bundle preparation

This draft implementation belongs to existing #98/#70 and references accepted
ADR-0019 plus proposed ADR-0036. It changes no version, immutable tag, release
asset, publication account, canonical project source or approval lifecycle.

## Inputs and selection

The source is an exact clean tracked checkout whose Cargo and renderer versions
match the selected plain version. Selection uses the existing admission identity:
tag, tag_object_sha, commit_sha and version. An optional main_sha is an
observation; it does not become an immutable identity constraint. A moving main
can continue to contain the unchanged selected commit.

A release payload must contain exactly the four configured primary targets.
The input parent contains one actual directory per targetId. Each contains only
the target archive and target-receipt.json, with an optional separately produced
local-archive-smoke.json. File and directory links, extra/missing targets or files,
duplicates, unsafe names, mixed source/version/tag identities and changed hashes
fail. Known NTFS junction directories are refused before their inventory is read.
Per-target archives are rechecked against their exact five-member
inventory, executable format/CPU, source-owned license/runtime guidance and
embedded target-license/SPDX metadata. Embedded inventory sources and unresolved
license tokens follow the same pure target-inventory policy; bytes are preserved,
not silently rewritten. A present empty smoke sidecar is invalid.

The builder consumes a supplied admission selection; its integrity and source
checks do not authenticate a remote tag, compilation or a host command record. The workflow must
independently call verify_release_admission.py before and after the relevant
operations, comparing the frozen selection. No mutable local tag is substituted.

## Commands

Preparation after genuine release admission:

    python scripts/release_bundle.py assemble --repository-root . \
      --selection selection.json --inputs target-artifacts --output release-assets

Independent exact-payload verification:

    python scripts/release_bundle.py verify --repository-root . \
      --selection selection.json --bundle release-assets

Preparation verification may honestly retain absent local smoke. To create a
publication argument list, every selected primary target must additionally have
its valid bound successful local-archive smoke record. This checks the existing
selected-binary workflow gate; it does not claim complete platform, minimum-OS,
downloaded-install or publication qualification. Create the new private list
outside the bundle:

    python scripts/release_bundle.py verify --repository-root . \
      --selection selection.json --bundle release-assets \
      --asset-list release-assets.paths

The argument file contains NUL-delimited absolute verified asset paths.
The calling shell must require verifier success before reading that file.
No glob expansion or process-substitution exit status supplies the asset set.
The helper never invokes gh, creates a tag or publishes anything.

For explicitly unpublished preparation, supply a selection with null tag and
tag_object_sha and add --candidate. An optional repeated --target selects a
bounded explicit candidate subset; verification must repeat that same selection.
Candidate mode cannot emit a publication argument list.

## Output and checksum cycle

The flat new output directory contains the declared target archives, renamed
per-target receipt/smoke sidecars, COMPATIBILITY.md, release-manifest.json and
SHA256SUMS. The manifest files map covers ordinary payload and the generated
matrix, excluding itself and SHA256SUMS. SHA256SUMS covers every selected output,
including the manifest and matrix, excluding only itself. There is no recursive
self-hash. JSON Schema describes strict scalar/structural boundaries. Dynamic
source/tag equality and cross-file relationships remain authoritative helper
checks; the schema alone does not establish those facts. Exact canonical regeneration rejects missing, extra or changed files,
manifest/claim tampering and rewritten checksum attempts.

Individual archive and JSON limits follow the shared package verifier (currently
290 MiB and 16 MiB); aggregate input data is bounded to 512 MiB. This is a private serialized preparation workflow, not a guarantee
against a hostile concurrently mutating filesystem.

## Compatibility means evidence

The human matrix is generated from the same validated data as the manifest.
Archive preparation, executable format/CPU inspection and optional matching-host
local-archive execution have separate cells. Full native-platform support,
minimum OS/libc, published downloaded installation, upgrade/rollback and
availability remain separate qualification results.

Every row remains supported=false and not-published in this preparation format.
Static target configuration remains planned. A local smoke receipt cannot turn
publication or support green, and candidate source cannot impersonate an
admitted release. Later release-backed qualification and availability records
can bind this immutable preparation manifest to actual publication/download and
platform results; this helper does not fabricate those later observations.
SPDX is a provided source/build scan. Cargo's normal/build dependency closure
inventory is a separate explicitly target-bound artifact.

## Validation status for this draft

The execution environment failed before local tools became available. Authored
Python tests, import/syntax execution, archive roundtrips, native execution and
workflow execution are not-run in this checkpoint. Only the recorded source,
JSON and static integrity checks may be claimed. A later qualified sweep must
run the authored regressions and real produced artifacts before release.
