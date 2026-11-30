---
schema_version: "aether.repository-continuity/v1"
repository:
  id: "egohygiene/identity"
  visibility: "public"
  default_branch: "main"
  continuity_path: "CONTINUITY.md"
document:
  status: "active"
  updated_at: "2026-11-30T06:23:50Z"
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: "Prepare the explicit release-target contract as an unexecuted draft checkpoint."
  includes:
    - "Finite four-primary/four-expansion target plan and strict scheduling/naming reader."
    - "Proposed evidence-backed release contract and meaningful future tests."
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
    - "release/targets.json"
    - "release/targets.schema.json"
    - "scripts/release_targets.py"
    - "docs/releases/TARGETS.md"
work:
  objective: "Prepare the explicit release-target contract as an unexecuted draft checkpoint."
  success_conditions:
    - "Retain all eight planned rows with exact target/archive/executable/runner relationships."
    - "Separate scheduling and declared runtime requirements from observed qualification."
    - "Preserve existing version/admission authority and add executable regression sources without claiming execution."
  active_issue:
    provider: "github"
    id: "egohygiene/identity#98"
    url: "https://github.com/egohygiene/identity/issues/98"
  next:
    kind: "action"
    id: "execute-release-target-contract-checks"
    description: "On a working executor, run the target helper CLI, focused Python tests and selected JSON Schema checks; resolve failures before merge or qualification."
    readiness: "blocked"
    references:
      - "https://github.com/egohygiene/identity/issues/98"
      - "https://github.com/egohygiene/identity/issues/70"
    depends_on:
      - "working-execution-environment"
state:
  base:
    revision: "a2cba4d853ce93fe24a12a01cfc37cf7d741cf40"
    ref: "refs/heads/main"
    verified_at: "2026-11-30T06:23:50Z"
  candidate:
    branch: "codex/98-release-targets-20261130"
    revision: null
    pull_request: null
    handoff_state: "in-progress"
  live:
    status: "verified"
    observed_at: "2026-11-30T06:23:50Z"
    default_branch_revision: "a2cba4d853ce93fe24a12a01cfc37cf7d741cf40"
    issue_state: "open"
    pull_request_state: "not-applicable"
    notes: "Identity167-169 and Aether143-144 merged; Identity80/82/88 closed after exact-source acceptance reconciliation. Only Identity70/98/116 remain open. This new source checkpoint is an unexecuted draft; current root brand source and new human review times remain unselected."
  parallel_changes: []
review:
  status: "partial"
  reviewed_at: "2026-11-30T06:23:50Z"
  reviewed_by: "Codex"
  evidence:
    -
      command: "GitHub source/ref/merge and issue-state inspection"
      outcome: "passed"
      observed_at: "2026-11-30T06:23:50Z"
      notes: "Previous five PRs merged at exact reviewed heads. Main tree equals reviewed44daf; closed child criteria retain original execution sources and dates."
    -
      command: "Source inspection and JavaScript JSON/shape checks"
      outcome: "limited"
      observed_at: "2026-11-30T06:23:50Z"
      notes: "Independent static review found and corrected schema/reader minima parity in348ad963. JSON/shape/regex inspection is available; 13 supplied Python tests, CLI behavior and full JSON Schema conformance are unexecuted."
    -
      command: "python -m unittest discover -s tests -p test_release_targets.py; release_targets.py validate/matrix"
      outcome: "not-run"
      observed_at: "2026-11-30T06:23:50Z"
      notes: "Managed workspace failed startup with executor connection timeout. No Python, CLI, archive, native, workflow or hosted CI execution occurred for this checkpoint."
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

User/runtime and scoped instructions, live provider evidence and canonical source outrank this current snapshot. This draft grants no new approval or publication authority.

## Resume protocol

Read AGENTS, the release compatibility plan, ADR-0019 and proposed ADR-0036. Recheck actual branches/issues before resuming. Historical source-bound executions are not new runtime evidence.

## Current objective and success conditions

Prepare the finite release-target contract while preserving explicit unexecuted status and existing version/admission authority.

## State snapshot

Main is a2cba4d853ce93fe24a12a01cfc37cf7d741cf40. This candidate is codex/98-release-targets-20261130; containing revision and pre-PR reference are null. Previous PRs are merged; Identity70/98/116 remain open.

## Completed and material changes

release/targets.json and its distinct schema own planned platform rows; scripts/release_targets.py owns strict lookup, naming and scheduling. Tests are supplied but unexecuted. Proposed ADR-0036 records the draft format/platform choice without changing ADR-0019 or historical v1.0.0.

## Validation and review evidence

GitHub source/ref and issue inspection is available. JSON/source structural inspection is limited evidence. New Python, CLI, schema-engine, archive, native and workflow checks were not run because the execution environment failed startup. This is not ready for merge or platform qualification.

## Blockers, risks, unknowns, and deferred work

A working executor is required to validate the new code. All target rows remain planned, with unknown OS/libc minima. Actual brand-source choices, human review instants, broader native support, remote/release/publication and contrasting-consumer acceptance remain under their existing owners.

## Next dependency-ready work

Run the target CLI and focused tests on a working executor, fix failures and validate the complete eventual stack. Independent draft preparation may continue; #98 owns packaging and actual release acceptance, #70 final stabilization and #116 final reconciliation.

## Parallel changes and reconciliation

The next archive, target-inventory, bundle and workflow checkpoints consume this finite target API. Reconcile each parent's current continuity snapshot semantically before handoff. Root owns the draft stack and provider updates.

## Privacy and redaction

Public source identities, bounded outcomes and stable references only. No private transcript, credentials, environment values, personal facts or private machine paths are committed.

## Handoff update protocol

Refresh after actual checks and immediately before PR handoff. Use the twelve headings, selected contract/schema and fixed budgets. Current guidance: Aether maintain-repository-continuity1.2.0 at7abe9b59 via GitHub source; pinned decision2.1.0/Hygiene1.2.0 remain unchanged. No official EgoLint conformance is claimed.

## Compaction and supersession

Git and canonical work records retain history. Replace stale current-state prose, preserve exact evidence scopes and never convert drafts, missing execution or source proposals into approval.
