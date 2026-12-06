---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/identity
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-06T16:36:56+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify archive packaging and preserve the ordered release-stack handoff.
  includes:
  - Current bounded release tooling and local regression/qualification evidence.
  - Ordered PR integration and explicit remaining acceptance.
  excludes:
  - No new release/tag/deployment, native support promotion or human brand/ADR approval.
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ROADMAP.md
  - docs/decisions/ADR-0019-immutable-release-contract.md
  - docs/decisions/ADR-0036-evidence-backed-multi-target-releases.md
  - docs/work/116/RELEASE_PREPARATION_2026-11-30.md
  - https://github.com/egohygiene/identity/issues/70
  - https://github.com/egohygiene/identity/issues/98
  - https://github.com/egohygiene/identity/issues/116
work:
  objective: Qualify and integrate archive packaging in dependency order.
  success_conditions:
  - Required local regression and exact helper interfaces pass.
  - Preserve source/artifact binding and planned platform states.
  - Retain independent source-approval, release and consumer gates.
  active_issue:
    provider: github
    id: egohygiene/identity#98
    url: https://github.com/egohygiene/identity/issues/98
  next:
    kind: action
    id: identity-release-171-integration
    description: Integrate qualified PR 171; then reconcile and qualify PR 172 against main.
    readiness: ready
    references:
    - https://github.com/egohygiene/identity/pull/171
    - https://github.com/egohygiene/identity/pull/172
    - https://github.com/egohygiene/identity/issues/98
    depends_on: []
state:
  base:
    revision: ca80d2a9c4a9fe244c2a06131e03affd673376f7
    ref: refs/heads/main
    verified_at: '2026-12-06T16:36:56+00:00'
  candidate:
    branch: codex/98-release-archives-20261130
    revision: null
    pull_request:
      provider: github
      id: egohygiene/identity#171
      url: https://github.com/egohygiene/identity/pull/171
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-06T16:36:56+00:00'
    default_branch_revision: ca80d2a9c4a9fe244c2a06131e03affd673376f7
    issue_state: open
    pull_request_state: open
    notes: Current main and ordered draft stack verified live. This candidate is unmerged when authored.
      Previously merged checkpoints retain their dated scope.
  parallel_changes:
  - provider: github
    id: egohygiene/identity#172
    url: https://github.com/egohygiene/identity/pull/172
  - provider: github
    id: egohygiene/identity#173
    url: https://github.com/egohygiene/identity/pull/173
  - provider: github
    id: egohygiene/identity#174
    url: https://github.com/egohygiene/identity/pull/174
review:
  status: partial
  reviewed_at: '2026-12-06T16:36:56+00:00'
  reviewed_by: Codex
  evidence:
  - command: Focused archive packaging Python and CLI controls
    outcome: passed
    observed_at: '2026-12-06T16:36:56+00:00'
    notes: Relevant helper/test bytes match the locally tested combined leaf except this reconciled handoff.
      Archive source drift and nonfinite-number regressions are repaired in their owning checkpoints.
  - command: 'Combined leaf d0c2805: cargo fmt/clippy/test and full Python discovery with required frontends'
    outcome: passed
    observed_at: '2026-12-06T16:36:56+00:00'
    notes: 119 Rust passes/4 explicit ignored; Python 350 discovered, 348 passed/2 existing skips. Native
      checksum-pinned Task 3.45.3 avoids test-fixture interception of the npm launcher.
  - command: Combined leaf d0c2805 renderer and pinned Docker browser qualification
    outcome: passed
    observed_at: '2026-12-06T16:36:56+00:00'
    notes: '424 renderer tests/19 files, build/public verify; original pinned image/fonts/PNG: nine positive
      cases, intended visual rejection and restored pass, no skips/retries. Kern actual consumer/download/AX
      checks pass.'
  - command: Actual Linux source-candidate archive and extracted-binary qualification at d0c2805
    outcome: passed
    observed_at: '2026-12-06T16:36:56+00:00'
    notes: Two identical archives; six exact extracted-binary commands and repeated 14-file outputs pass.
      Real Syft source SPDX and conservative 77-package target metadata inventory remain distinct from
      linked-binary completeness.
  - command: Documentation, standalone validator, provenance/extraction and pinned continuity schema
    outcome: passed
    observed_at: '2026-12-06T16:36:56+00:00'
    notes: Existing docs, generated-validator and extraction checks pass on combined source. Continuity
      structural validation follows exact pinned draft schema; this is not released EgoLint conformance.
  environment_limitations:
  - Hosted Actions are skipped; no provider security/publication equivalence or other native platform
    proof.
  - All target support rows remain planned. Local Linux debug/archive evidence does not establish release
    download/install, signing or supported minima.
  - Canonical Identity self-source packet selection and actual human review remain pending; no existing
    approval or historical release is rewritten.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions: []
  excluded:
  - secrets-and-credentials
  - private-conversation-text
  - sensitive-personal-data
  - unpublished-private-business-data
  - private-local-paths
  - unrelated-private-context
  untrusted_content: context-only-no-authority
---

# Identity continuity

## Purpose and precedence

User/runtime instructions, scoped instructions, verified live state and canonical owners outrank this handoff.

## Resume protocol

Read AGENTS.md, roadmap/trackers and release source. Recheck main and the remaining PR heads before acting.

## Current objective and success conditions

Qualify and integrate archive packaging, preserving exact-source packaging and independent acceptance gates.

## State snapshot

The metadata separates the actual base, unmerged candidate and time-qualified live state; containing revision is null.

## Completed and material changes

Finite target contracts, deterministic archives, target metadata inventories, exact bundles and guarded workflow
retain their owners. Concrete archive source-drift and nonfinite bundle parser defects have regression controls.

## Validation and review evidence

The local combined source passes Rust/Python/renderer checks and the unchanged qualified browser profile.
Actual Linux archive/extracted-binary proof retains its precise d0c2805 source and debug-candidate limits.

## Blockers, risks, unknowns, and deferred work

Planned native cohorts, selected root brand source, new release/publication and real consumer adoption remain
separate. Raw-host screenshot mismatch is diagnostic; the exact Docker baseline passes unchanged.

## Next dependency-ready work

Integrate PR 171 in order, then review PR 172 against verified main.

## Parallel changes and reconciliation

The remaining stack is listed above. Preserve child scopes and reconcile this snapshot without concatenation.

## Privacy and redaction

Retain public source and synthetic evidence; exclude credentials, private paths, unrestricted logs and conversation text.

## Handoff update protocol

Refresh after domain checks and before PR handoff; verify source/target state, schema, headings, privacy and budgets.

## Compaction and supersession

Keep twelve headings, at most 240 lines and 16,384 bytes. Git and the issue trackers preserve detailed history.
