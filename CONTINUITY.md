---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/identity
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-09T06:05:28.394423+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Prepare coherent current Identity Compare inputs and retain its native comparison evidence through the
    existing consumer publisher.
  includes:
  - 'Twelve current owner references: eight action calls, three explicit relay revision arguments and one source-binding
    field.'
  - A genuine historical native preview refusal/pass, unchanged source/default-branch guards and exact executable/runtime
    resource compatibility.
  - A separate successful-Compare-only ordinary upload of the two existing native comparison and retention receipt
    outputs; no whole-directory upload.
  excludes: &id001
  - Local immutable-owner and original-time historical preview qualification only; no current native source build,
    provider capture, publication, live Compare or restore result.
  - 'Recovery selection repair under Identity #98 and exact external ADR declarations remain separately owned preflight
    prerequisites.'
  - Existing approved identity assets, stable release, historical rollback records, manual baseline/source guards
    and human ADR dispositions are preserved.
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ARCHITECTURE.md
  - ROADMAP.md
  - docs/decisions/policy-reference.json
  - docs/decisions/ADR-0022-decisions-publication-composition.md
  - .github/workflows/publish-brand-kit.yml
  - docs/publication/INTELLIGENCE_CANDIDATE.md
  - docs/evidence/identity-intelligence-owner-alignment-2026-12-09.json
  - docs/evidence/identity-intelligence-comparison-retention-2026-12-09.json
work:
  objective: Remove mixed-owner refusal and retain native comparison proof without changing snapshot, baseline,
    release or Pages authority.
  success_conditions:
  - All current builder/Compare/provenance references select exact Relay ed6c596d461aa7b8da18d73f948e8e49f3d7e761.
  - Removing the one retention step and restoring the selected owner references reproduces the preceding workflow;
    baseline and source guards remain exact.
  - Local source/resource/native checks are recorded separately from pending actual provider and live consumer acceptance.
  active_issue:
    provider: github
    id: egohygiene/relay#152
    url: https://github.com/egohygiene/relay/issues/152
  next:
    kind: action
    id: qualify-current-identity-seed-after-preflight-integration
    description: Integrate the separately owned recovery selection and external ADR declarations, qualify the combined
      current source, then use the existing manual current-main seed path with an empty baseline and review plan.
    readiness: blocked
    references:
    - https://github.com/egohygiene/identity/issues/98
    - https://github.com/egohygiene/relay/issues/152
    depends_on:
    - egohygiene/identity#98
state:
  base:
    revision: 35965fa3dda4bb6dbb533232eaad05fda16bdd8f
    ref: refs/heads/main
    verified_at: '2026-12-09T05:55:37.966534+00:00'
  candidate:
    branch: feat/152-identity-live-compare-20261209
    revision: null
    pull_request: null
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-09T05:55:37.966534+00:00'
    default_branch_revision: 35965fa3dda4bb6dbb533232eaad05fda16bdd8f
    issue_state: open
    pull_request_state: not-applicable
    notes: Main 35965 is fetched and Relay 152 is open. Functional local dca9337 aligns current owners; this containing
      documentation revision has no self identifier. No provider writes or workflow execution by this slice.
  parallel_changes:
  - provider: github
    id: egohygiene/identity#98
    url: https://github.com/egohygiene/identity/issues/98
  - provider: github
    id: egohygiene/relay#146
    url: https://github.com/egohygiene/relay/issues/146
  - provider: github
    id: egohygiene/relay#150
    url: https://github.com/egohygiene/relay/issues/150
  - provider: github
    id: egohygiene/relay#151
    url: https://github.com/egohygiene/relay/issues/151
review:
  status: partial
  reviewed_at: '2026-12-09T06:05:28.394423+00:00'
  reviewed_by: Codex
  evidence:
  - command: Genuine historical Identity UI preview native manifest check at original source epoch
    outcome: passed
    observed_at: '2026-12-09T05:55:37.966534+00:00'
    notes: 'Manifest0af771a for consumer 2501/generator 652: prior 5d27 requested owner refuses with Relay revision
      drift; matching 652 passes. All 44 original files unchanged. This is not a current source or provider result.'
  - command: Exact workflow restoration and executed current-source/manual baseline guard cases
    outcome: passed
    observed_at: '2026-12-09T05:55:37.966534+00:00'
    notes: Twelve references restore exactly 35965. Fourteen cases cover main/branch/source race, seed/compare/off,
      incomplete/extra/duplicate/wrong-type baseline and review path denial. Permissions/jobs/deploy/recovery unchanged.
  - command: Exact RelayF metadata, Compare-mode and deployment-provenance focused tests
    outcome: passed
    observed_at: '2026-12-09T05:55:37.966534+00:00'
    notes: 26 tests pass at ed6c596d. Contracts/runtime locks and active UI scripts equal 652 except the separately
      invoked fleet binder; Compare/provenance/source-capture executable resources equal 5d27.
  - command: Isolated comparison retention step restoration and authored source predicate
    outcome: passed
    observed_at: '2026-12-09T06:05:28.394423+00:00'
    notes: Removing the single upload step restores all e77 workflow bytes; nineteen predicates deny off/seed, failures,
      unavailable baselines, absent composition or either missing path. Only two native single-file outputs are
      selected; no scheduling/provider result is claimed.
  - command: Strict continuity, links, protected source preservation and whitespace
    outcome: passed
    observed_at: '2026-12-09T05:55:37.966534+00:00'
    notes: Validate the pinned a725 schema with real formats and Gregorian-date/URI/closed-reference negative controls;
      check twelve headings, budgets and local links before PR handoff.
  - command: Actual current source capture, full consumer seed/Compare publisher and canonical HTTPS
    outcome: not-run
    observed_at: '2026-12-09T05:55:37.966534+00:00'
    notes: Root owns actual provider operations after combined preflight qualification. A first real Identity pair
      and a later compatible Identity snapshot remain required; no Relay pair substitution.
  environment_limitations: *id001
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

# Identity Compare owner alignment

## Purpose and precedence

User/runtime, scoped instructions, verified live/source facts and canonical owners outrank this handoff. Accepted ADR-0017/0019 and proposed ADR-0022 preserve release and publisher boundaries.

## Resume protocol

Read the publisher, current Intelligence guide and dated owner proof. Recheck main and the separately owned recovery/external-declaration changes before actual execution. Preserve source, approval and historical release records.

## Current objective and success conditions

Select one supported immutable current Relay owner and retain exact native comparison evidence separately. Keep source identity, lifetime, baseline, public payload and publication guards exact.

## State snapshot

Base main `35965fa3dda4bb6dbb533232eaad05fda16bdd8f` is verified; local functional `dca9337d81c8704517aaf513c86388ad0ec00f9e` changes only twelve current owner references. This containing revision is null and no PR/provider operation is claimed.

## Completed and material changes

The selected owner is `ed6c596d461aa7b8da18d73f948e8e49f3d7e761`, containing current 652 UI/navigation support. The old 652 builder and 5d27 verifier mismatch is removed. Eight action calls, three explicit revision arguments and one source-binding field now agree. One subsequent ordinary upload selects only the existing native comparison and retention receipt after a successful manual Compare; off/seed do not upload it.

## Validation and review evidence

See the dated [owner alignment](docs/evidence/identity-intelligence-owner-alignment-2026-12-09.json). A genuine historical 44-file bundle reproduces native mismatch refusal and matching-owner acceptance at its original epoch. Fourteen admission cases and 26 selected owner tests pass. Exact workflow restoration preserves every unrelated byte. The separate retention step has nineteen source-predicate checks and exact step-removal restoration; no entire directory or Pages data is uploaded by it.

## Blockers, risks, unknowns, and deferred work

The recovery selection repair and two exact external ADR declarations are separate preflight work. Actual current full native build, captures, seed/Compare artifacts, publisher/live proof and restore remain unrun by this source slice. No human disposition is inferred.

## Next dependency-ready work

Root integrates the three narrow fixes into one ready consumer publication source and qualifies it before main integration. Existing push publication stays Compare-off. The first manual current-main seed uses empty baseline/review selections; retain its genuine pair only after the complete producer succeeds.

## Parallel changes and reconciliation

Identity 98 owns prior-site recovery; Relay 146/150/151 own captured Work/Health composition qualification; Relay 152 owns the later actual consumer Compare. Reconcile their continuity semantically. No workflow, artifact or publication authority is added.

## Privacy and redaction

Only public source IDs, digests and bounded results are retained. Native source captures and operational receipts remain outside public site bytes. No credentials, signed URLs, local paths or protected inventory are published.

## Handoff update protocol

Refresh after actual validated changes, retaining original model/source/provider clocks. Verify strict formats, negative controls, twelve headings, local links and budgets before handoff. Leave a containing self revision null.

## Compaction and supersession

Git and dated proof preserve older stage-specific evidence. ADR not required: correct immutable source coherence and retain existing native comparison evidence through the current ordinary artifact surface; no schema, owner, release, durable boundary or human lifecycle change.
