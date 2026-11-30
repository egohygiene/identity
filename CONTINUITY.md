---
schema_version: "aether.repository-continuity/v1"
repository:
  id: "egohygiene/identity"
  visibility: "public"
  default_branch: "main"
  continuity_path: "CONTINUITY.md"
document:
  status: "active"
  updated_at: "2026-11-30T06:42:38Z"
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: "Prepare target-aware resolved build-graph license inventory without changing the legacy default contract."
  includes:
    - "Explicit Rust-target/source-bound metadata mode, with normal/build dependency closure and dev-only exclusion."
    - "Legacy default report preservation, no private Cargo path IDs, and meaningful future target/source/license regressions."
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
    - "scripts/release_inventory.py"
    - "docs/releases/LICENSE_INVENTORY.md"
work:
  objective: "Prepare target-aware resolved build-graph license inventory without changing the legacy default contract."
  success_conditions:
    - "Preserve the original inventory/version routines and default Cargo command."
    - "Bind explicit target metadata to paired versions and clean tracked HEAD before and after the read."
    - "Project only the classified normal/build graph, reject unresolved licenses and malformed original sources, and emit no private Cargo IDs."
  active_issue:
    provider: "github"
    id: "egohygiene/identity#98"
    url: "https://github.com/egohygiene/identity/issues/98"
  next:
    kind: "action"
    id: "execute-target-inventory-checks"
    description: "Run the supplied inventory tests, package/direct imports and actual locked/offline target metadata on a working executor; validate the eventual complete stack before merge."
    readiness: "blocked"
    references:
      - "https://github.com/egohygiene/identity/issues/98"
      - "https://github.com/egohygiene/identity/pull/171"
    depends_on:
      - "working-execution-environment"
state:
  base:
    revision: "2bbbce49e37cc7dbc90ccdac1734ec1c13d7f54c"
    ref: "refs/heads/codex/98-release-archives-20261130"
    verified_at: "2026-11-30T06:42:38Z"
  candidate:
    branch: "codex/98-target-license-inventory-20261130"
    revision: null
    pull_request: null
    handoff_state: "in-progress"
  live:
    status: "verified"
    observed_at: "2026-11-30T06:42:38Z"
    default_branch_revision: "a2cba4d853ce93fe24a12a01cfc37cf7d741cf40"
    issue_state: "open"
    pull_request_state: "not-applicable"
    notes: "Identity167-169 and Aether143-144 merged; three Identity child issues closed. Drafts170 and171 are open; this target-inventory child follows exact2bbb. Only Identity70/98/116 remain open. New code is unexecuted after workspace startup failure."
  parallel_changes:
    -
      provider: "github"
      id: "egohygiene/identity#170"
      url: "https://github.com/egohygiene/identity/pull/170"
    -
      provider: "github"
      id: "egohygiene/identity#171"
      url: "https://github.com/egohygiene/identity/pull/171"
review:
  status: "partial"
  reviewed_at: "2026-11-30T06:42:38Z"
  reviewed_by: "Codex"
  evidence:
    -
      command: "GitHub source/tree and exact legacy-routine comparison"
      outcome: "passed"
      observed_at: "2026-11-30T06:42:38Z"
      notes: "Three owned script/test/document blobs over archive parent2bbb. Original inventory()/cargo_version() and default metadata argv are unchanged."
    -
      command: "Independent static target-inventory review"
      outcome: "limited"
      observed_at: "2026-11-30T06:42:38Z"
      notes: "Graph, import, source/version and licensing scope inspected. Falsey/malformed original-source normalization guard corrected before legacy conversion. Twenty supplied test methods are coherent by inspection only."
    -
      command: "python -m unittest discover -s tests -p test_release_inventory.py; actual target metadata/CLI"
      outcome: "not-run"
      observed_at: "2026-11-30T06:42:38Z"
      notes: "Python imports/tests, Cargo graph reads, target inventory output and native integration were not executed because the managed workspace failed startup."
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

User/runtime and scoped instructions, live provider evidence and canonical sources outrank this snapshot. This draft grants no publication, licensing or support approval.

## Resume protocol

Read AGENTS, target/inventory guidance, ADR-0019 and proposed ADR-0036; verify parents and live tracker state. Preserve exact legacy behavior and separate SPDX ownership.

## Current objective and success conditions

Prepare target-aware resolved build-graph license inventory without changing the legacy default contract.

## State snapshot

Base is archive draft171 at 2bbbce49e37cc7dbc90ccdac1734ec1c13d7f54c. Candidate branch is codex/98-target-license-inventory-20261130; containing revision/pre-PR reference are null. Main is a2cba4d; #70/#98/#116 remain open.

## Completed and material changes

scripts/release_inventory.py owns the explicit target/source mode and distinct target-license schema. It traverses filtered normal/build graph edges while retaining proc/build dependencies, preserves the old default, and omits Cargo path IDs. The SPDX scan remains separately provided by the existing Syft workflow action.

## Validation and review evidence

GitHub blob/tree and legacy-text comparison plus independent static review are available. Twenty authored controls, actual Cargo metadata, imports/CLI and integration behavior were not run. Source/metadata scope is not a claim about linked binary contents, exact host compilation units or legal sufficiency.

## Blockers, risks, unknowns, and deferred work

Execution remains blocked by workspace startup failure. Target mode needs prepared locked metadata caches; no online fallback or rewritten lock is inferred. Static review does not qualify licensing completeness, native support or release artifacts. Actual brand-source and broader release/consumer acceptance remain open.

## Next dependency-ready work

Run inventory tests and actual locked/offline metadata on an available executor, correct failures, then verify the full archive/bundle/workflow combination. Independent remaining draft preparation may continue with not-run status.

## Parallel changes and reconciliation

This follows target170 and archive171. Bundle and workflow checkpoints consume the explicit target report; root coordinates their receipt APIs and continuity. Keep selected target metadata distinct from full-lockfile inventory and SPDX scan scope.

## Privacy and redaction

Public source IDs and normalized package declarations only. Private paths, Cargo path IDs, credentials, environment values, private transcripts and unrelated personal context are excluded.

## Handoff update protocol

Refresh after actual checks and before PR handoff. Retain exact parent, twelve headings and budgets; reference ADR-0019 and proposed ADR-0036 without lifecycle changes. Available continuity schema-keyword inspection is limited, not official EgoLint or executable conformance.

## Compaction and supersession

Git and canonical records retain history. Replace stale current state; preserve the distinction between prepared source, static review and actual execution.
