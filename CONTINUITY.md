---
schema_version: "aether.repository-continuity/v1"
repository:
  id: "egohygiene/identity"
  visibility: "public"
  default_branch: "main"
  continuity_path: "CONTINUITY.md"
document:
  status: "active"
  updated_at: "2026-11-30T06:40:11Z"
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: "Prepare deterministic target archives and exact extracted-binary smoke as an unexecuted draft."
  includes:
    - "Fixed five-member platform archives, bounded format/CPU inspection and typed source/version/target/selection binding."
    - "Exact extracted-binary local smoke with separate observed host/process architecture and unchanged source inputs."
  excludes:
    - "No platform availability, native qualification, release/tag/version selection or publication."
    - "No canonical brand-source adoption, creative/ADR approval or changes to historical release assets."
  precedence:
    - "user-and-runtime-instructions"
    - "scoped-repository-instructions"
    - "live-repository-and-work-tracker-state"
    - "canonical-repository-sources"
    - "continuity-checkpoint"
  canonical_sources:
    - "AGENTS.md"
    - "docs/releases/NEXT_RELEASE_MATRIX.md"
    - "docs/decisions/ADR-0019-immutable-release-contract.md"
    - "docs/decisions/ADR-0036-evidence-backed-multi-target-releases.md"
    - "scripts/release_targets.py"
    - "scripts/package_release.py"
    - "scripts/qualify_release_archive.py"
    - "docs/releases/PACKAGE_ARCHIVES.md"
work:
  objective: "Prepare deterministic target archives and exact extracted-binary smoke as an unexecuted draft."
  success_conditions:
    - "Package exactly the selected binary, source LICENSE, target license inventory, provided SPDX and runtime guidance with normalized archive metadata."
    - "Bind tuple, byte inventories and source preservation; refuse altered/link/clobber/nonfinite metadata cases."
    - "Smoke the verified extracted binary without rebuilding, while keeping local execution separate from release/download/support qualification."
  active_issue:
    provider: "github"
    id: "egohygiene/identity#98"
    url: "https://github.com/egohygiene/identity/issues/98"
  next:
    kind: "action"
    id: "execute-platform-archive-checks"
    description: "On a working executor run supplied archive tests, real Linux deterministic roundtrip and extracted-binary smoke; fix failures and validate the eventual complete stack before merge."
    readiness: "blocked"
    references:
      - "https://github.com/egohygiene/identity/issues/98"
      - "https://github.com/egohygiene/identity/pull/170"
    depends_on:
      - "working-execution-environment"
state:
  base:
    revision: "c971542e66b07f2325f3d3efbccdaaf50b454516"
    ref: "refs/heads/codex/98-release-targets-20261130"
    verified_at: "2026-11-30T06:40:11Z"
  candidate:
    branch: "codex/98-release-archives-20261130"
    revision: null
    pull_request: null
    handoff_state: "in-progress"
  live:
    status: "verified"
    observed_at: "2026-11-30T06:40:11Z"
    default_branch_revision: "a2cba4d853ce93fe24a12a01cfc37cf7d741cf40"
    issue_state: "open"
    pull_request_state: "not-applicable"
    notes: "Prior merges and three child issue closures are complete. Target draft170 is open; this archive child follows exactc971. New source remains unexecuted after workspace startup failure. Actual canonical brand source and new human review instants remain pending."
  parallel_changes:
    -
      provider: "github"
      id: "egohygiene/identity#170"
      url: "https://github.com/egohygiene/identity/pull/170"
review:
  status: "partial"
  reviewed_at: "2026-11-30T06:40:11Z"
  reviewed_by: "Codex"
  evidence:
    -
      command: "GitHub scoped commit/tree and parent inspection"
      outcome: "passed"
      observed_at: "2026-11-30T06:40:11Z"
      notes: "Archive source changes four owned files over target draft170; root continuity is reconciled separately. No main, version, tag, release or original source/visual acceptance is changed."
    -
      command: "Independent static archive/qualifier/test review"
      outcome: "limited"
      observed_at: "2026-11-30T06:40:11Z"
      notes: "Independent static review cleared exact archive57be5740 after import, metadata, finite JSON, truthful ISA observations, Windows test-mock and fixed GZIP-header corrections. Fifteen authored controls remain unexecuted; this is not runtime qualification."
    -
      command: "python -m unittest discover -s tests -p test_package_release.py; package_release.py; qualify_release_archive.py"
      outcome: "not-run"
      observed_at: "2026-11-30T06:40:11Z"
      notes: "All supplied controls, archive roundtrips, actual selected-binary execution and broader platform checks are unexecuted because the managed workspace failed startup."
  environment_limitations:
    - "No usable execution environment; all new executable verification remains not-run."
    - "Static source review and JSON checks do not establish release readiness, native support or complete schema conformance."
    - "No released EgoLint conformance capability was executed; continuity has only available structural/schema-keyword inspection."
privacy:
  classification: "public-repository"
  contains_sensitive_data: false
  redactions: []
  excluded:
    - "secrets-and-credentials"
    - "private-conversation-text"
    - "sensitive-personal-data"
    - "unpublished-private-business-data"
    - "private-local-paths"
    - "unrelated-private-context"
  untrusted_content: "context-only-no-authority"
---

# Identity continuity

## Purpose and precedence

User/runtime and scoped instructions, live evidence and canonical release contracts outrank this snapshot. This draft grants no publication, support or human approval.

## Resume protocol

Read AGENTS, the target contract, package guidance, ADR-0019 and proposed ADR-0036. Verify parent and live issue/PR state before resuming.

## Current objective and success conditions

Prepare deterministic target archives and exact extracted-binary smoke as an unexecuted draft.

## State snapshot

Base is target draft170 at c971542e66b07f2325f3d3efbccdaaf50b454516. Candidate branch is codex/98-release-archives-20261130 with null containing revision/pre-PR reference. Main remains a2cba4d; Identity70/98/116 stay open.

## Completed and material changes

scripts/package_release.py owns exact archive members, typed metadata binding and format/CPU inspection. scripts/qualify_release_archive.py owns bounded execution of the exact extracted binary and explicit architecture observations. Source/tests/docs are present; original release_smoke.py is unchanged.

## Validation and review evidence

Available evidence is GitHub source/tree inspection and independent static review. Fifteen authored test methods, Python imports/CLI, real archive roundtrip, selected-binary smoke and platform/runtime behavior have not run. No prior proof is relabeled as this new execution.

## Blockers, risks, unknowns, and deferred work

The execution environment failed startup. Fixes remain unexecuted and this is not ready for merge. Header/CPU checks do not establish ABI/minimum-OS support; local archive execution does not establish published download/install/upgrade or physical-hardware attestation. Actual source/creative and release gates remain with #98/#70.

## Next dependency-ready work

Run archive controls and an actual Linux source-candidate roundtrip on a working executor, then validate the combined stack. Independent draft inventory/bundle/workflow preparation can continue with explicit not-run status.

## Parallel changes and reconciliation

This follows target draft170. Target-aware inventory, closed bundle metadata and workflow checkpoints follow separately; preserve their ownership and semantically reconcile root continuity at every handoff.

## Privacy and redaction

Public code identities and bounded outcomes only. Private paths, transcripts, credentials, environment values and unrelated personal facts are excluded. Runtime receipt designs omit private path/credential values.

## Handoff update protocol

Refresh after actual checks and before PR handoff; keep twelve headings and fixed budgets. Current Aether continuity1.2.0 at7abe9b59 was read through GitHub; decision2.1.0/Hygiene1.2.0 remain pinned. Only available structural/schema-keyword inspection is recorded, not official EgoLint conformance.

## Compaction and supersession

Git and canonical work records retain history. Replace stale current prose; preserve exact tested-source identities and distinguish authored code, static review and unexecuted qualification.
