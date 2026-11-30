---
schema: egohygiene.architecture-decision/v1
id: ADR-0036
title: Prepare finite multi-target release artifacts with evidence-backed compatibility
status: proposed
date: "2026-11-30"
decision_scope: repository
visibility: public
owners: [egohygiene/identity]
issue: https://github.com/egohygiene/identity/issues/98
pull_request: null
related: [ADR-0019]
supersedes: []
superseded_by: []
affected_repositories: [egohygiene/identity]
affected_contracts: []
implementation_status: in_progress
evidence:
  - type: documentation
    url: https://github.com/egohygiene/identity/blob/a2cba4d853ce93fe24a12a01cfc37cf7d741cf40/docs/releases/NEXT_RELEASE_MATRIX.md
    description: Existing next-release plan proposes broad binary cohorts and evidence-backed compatibility; every new row remains planned.
  - type: documentation
    url: https://github.com/egohygiene/identity/blob/a2cba4d853ce93fe24a12a01cfc37cf7d741cf40/docs/decisions/ADR-0019-immutable-release-contract.md
    description: Accepted immutable release and independent publication boundary; historical Linux artifact guarantees remain unchanged.
approval: null
exceptions: []
---

# ADR-0036: Prepare finite multi-target release artifacts with evidence-backed compatibility

## Context

ADR-0019 preserves immutable paired-version releases, Linux binary artifacts,
checksums, licensing, SBOM and provenance, while distinguishing native
source-install checks from prebuilt availability. The owner-requested
next-release plan adds primary Apple Silicon/Intel macOS, Linux GNU and Windows
x64 binary cohorts, with conditional ARM64/musl expansion. The existing release
workflow packages Linux only. A passing source test, configured runner or
checksum cannot establish another cohort's availability.

## Decision

Propose one repository-owned finite release target plan, separate from canonical
project output-profile targets. Keep deterministic archive naming, executable
identity and scoped runtime requirements explicit. New target rows begin planned;
unknown supported minima remain unknown.

Prepare target artifacts and compatibility metadata as additive release
projections. Bind eventual packages to the actual selected source, paired
version, Rust target and artifact inventory/digests. Preserve one admitted
annotated-tag selection across packaging, attestation, aggregation and
publication. Candidate preparation does not invent that selection.

Generate compatibility claims from source/artifact-bound build, native
execution, downloaded install, runtime, upgrade/uninstall/rollback and
publication evidence. No static plan, skipped scenario or build-only success
may supply a supported/green row. Keep CLI, Python prerequisites, agent skills,
site deployment and external package-channel availability distinct.

## Alternatives considered and rejected

- Keep independent hand-authored workflow and download tables: this permits
  target and availability claims to drift from the actual artifact inventory.
- Treat native source checks or runner labels as prebuilt support: neither
  proves the produced or downloaded binary and required lifecycle behavior.
- Rewrite historical v1.0.0 artifacts or ADR-0019: retain their existing immutable
  meaning and prepare a separately reviewed later selection.

## Consequences and tradeoffs

A finite plan and shared readers make target/format mismatches reviewable and
allow deterministic packaging without publishing. Separate evidence increases
qualification work and leaves honest planned/blocked rows where execution or
delivery is unavailable. Standard runner labels remain scheduling intent, not
minimum-OS or native-hardware proof. This proposal registers no organization-wide
contract and transfers no owner or publication authority.

## Implementation and evidence links

The existing [next-release plan](../releases/NEXT_RELEASE_MATRIX.md) owns the
requested scope. The [target guidance](../releases/TARGETS.md), repository target
data/schema and reader prepare its finite planning interface. Actual validation,
platform execution, artifacts and publication remain separate evidence; the
record's proposed disposition supplies none of them.

## Replacement or exit strategy

Omit the new preparation path to retain the historical release workflow and
artifacts. Evolve future target or format selections through reviewed source
changes, retaining exact prior release manifests and checksums. Never move a tag
or replace assets under an existing version.

## Follow-up work

Under #98/#70, complete deterministic archives, scoped license/SBOM inventory,
closed artifact aggregation, compatibility rendering and thin workflow
integration. Then qualify the actual selected native/install/runtime cohorts and
immutable release/download/publication/rollback path. Real self-source and a
contrasting consumer remain #98; reconcile #116 last. No acceptance, tag, signing,
deployment or owner review timestamp is supplied by this draft.
