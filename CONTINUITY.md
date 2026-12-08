---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/identity
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T04:16:03.008281+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify the existing native onboarding and real-consumer lifecycle path and repair a reproduced installer
    archive-error boundary.
  includes:
  - Opt-in lifecycle rehearsal on the existing authoring proof, current native smoke and five immutable real consumer
    source drafts.
  - Tar parsing errors become bounded InstallError refusals without changing source, approval or release contracts.
  excludes: &id001
  - Local Linux/Python source-candidate evidence only; no native Mac/Windows, supported-platform promotion, full M2/M3
    or broad CI claim.
  - Clean no-op recovery is not interrupted-transaction/power-loss or released-upgrade proof. Captured bytes undo
    only this disposable probe.
  - No artifact download, managed installation, tag/release, deployment, new artwork approval or publisher change.
    Identity98/116/176 remain open.
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - docs/work/176/ADOPTION_REHEARSAL_2026-12-08.md
  - docs/work/176/ADOPTION_REHEARSAL_2026-12-08.json
  - docs/work/176/ROADMAP.md
  - docs/work/176/ADOPTION_CHECKLIST.md
  - scripts/verify_consumer_authoring.py
  - scripts/install_identity.py
  - https://github.com/egohygiene/identity/issues/176
work:
  objective: Make the existing current source candidate dependable to rehearse across actual project identity packs.
  success_conditions:
  - Five real consumer sources and external inputs remain byte-preserved through import/generation/drift/refusal/restoration/inspection.
  - Current native command smoke and focused installer/authoring/self-test controls execute with exact source and
    binary bindings.
  - Malformed pinned source exports refuse through the normal bounded installer error path.
  active_issue:
    provider: github
    id: egohygiene/identity#176
    url: https://github.com/egohygiene/identity/issues/176
  next:
    kind: action
    id: review-real-consumer-adoption-checkpoint
    description: Review this stacked checkpoint after draft186, then select the next existing176 finding or actual
      native/release gate from the one-home roadmap.
    readiness: ready
    references:
    - https://github.com/egohygiene/identity/issues/176
    - https://github.com/egohygiene/identity/pull/186
    depends_on: []
state:
  base:
    revision: e8ea1f8c85aab17bfa192355569728a68b2c6f2b
    ref: refs/heads/feat/website-identity-pack-20261208
    verified_at: '2026-12-08T04:15:06Z'
  candidate:
    branch: feat/176-adoption-checkpoint-20261208
    revision: 5918521415911ee89079c319af4b2aab7f950c85
    pull_request: null
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-08T04:15:06Z'
    default_branch_revision: 3f77b1b045b05e702686ba3375024d6f0f76d375
    issue_state: open
    pull_request_state: not-applicable
    notes: Issue176 open; parent186 open/draft at exacte8ea. This stacked candidate has no PR at observation; main
      is3f77. Functional5918521 is distinct from containing handoff/docs.
  parallel_changes:
  - provider: github
    id: egohygiene/identity#186
    url: https://github.com/egohygiene/identity/pull/186
review:
  status: partial
  reviewed_at: '2026-12-08T04:16:03.008281+00:00'
  reviewed_by: Codex
  evidence:
  - command: Existing authoring proof --exercise-lifecycle against five actual immutable consumer draft heads
    outcome: passed
    observed_at: '2026-12-08T04:13:22Z'
    notes: 122 selected outputs;60 lifecycle checkpoints plus15 existing negative probes. Raw Git consumed inputs
      match; canonical/approval/external/original bytes preserved. Two fresh generations agree per consumer.
  - command: 'python unittest: test_verify_consumer_authoring.py, test_install_identity.py, test_self_test_identity.py'
    outcome: passed
    observed_at: '2026-12-08T04:14:46.451099+00:00'
    notes: 14 authoring,41 installer and5 self-test cases pass. Initial installer40 had39passes/one tarfile.ReadError;
      exact sanitized failure repair and malformed/truncated controls pass.
  - command: Exact copied c543 native candidate doctor + self-test; minimal PATH and explicit Python
    outcome: passed
    observed_at: '2026-12-08T04:14:46.451099+00:00'
    notes: 18 actual native CLI steps on Linux x86_64/CPython3.12.14. Source2501 native bytes unchanged; standalone
      copy is not a managed/downloaded install.
  - command: Exact functional installer-repair5fe Git archive/raw blob binding
    outcome: passed
    observed_at: '2026-12-08T04:14:46.451099+00:00'
    notes: 18,329,600 archive bytes; rawtree/blob verification passes. Later591 guard changes only the proof runtime-absence
      check; no new source build/release claim.
  environment_limitations: *id001
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - local absolute paths and unrestricted exception log omitted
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

User/runtime, scoped instructions, actual source and live tracker outrank this handoff. Existing Identity tools own source semantics; the proof records bounded behavior.

## Resume protocol

Read the current adoption rehearsal and one-home176 roadmap. Verify main, parent186 and candidate state. Preserve original releases, approvals, masters and publisher choices.

## Current objective and success conditions

Rehearse actual current native onboarding, source import, generation, verification, controlled drift/restoration and clean inspection/recovery across five real draft consumers. Repair only a reproduced installer error boundary.

## State snapshot

Base is parent draft186 at e8ea; main was3f77 when freshly read. Functional5918521415911ee89079c319af4b2aab7f950c85 contains this code. The containing handoff is later documentation; no candidate PR or merge is inferred.

## Completed and material changes

The existing authoring proof gains explicit --exercise-lifecycle, retaining its default behavior. Real source/external inputs import into a separate review candidate; incomplete inputs stay incomplete. TarError/EOFError become InstallError through one source archive context. Native contracts and source approval remain unchanged.

## Validation and review evidence

Five real sources pass122 output checks, two fresh generations each and60 lifecycle checkpoints plus15 original negative probes.14 authoring,41 installer and5 self-test cases pass. Exact copied c543 native source2501 passes doctor and18 self-test steps with a minimal PATH and explicit Python. Canonical, approval, external and unrelated bytes are preserved. See the public summary/sidecars for exact hashes and observations.

## Blockers, risks, unknowns, and deferred work

No release, deployed site or new platform support is established. Managed/downloaded installation, actual interrupted journals/power loss, native Mac/Windows, broader M2/M3 and other98/116 acceptance remain separately owned. No-op recovery and captured restoration are explicitly limited.

## Next dependency-ready work

Review this stacked checkpoint after186, then select the next actual176 finding or native/release gate. Use existing owners and tools instead of a second audit or validation engine.

## Parallel changes and reconciliation

Parent186 remains open/draft and must be preserved. The five consumer pack drafts retain their independent source/publication scopes. Reconcile continuity semantically before integration, without concatenating older operational state.

## Privacy and redaction

Public-safe source IDs, hashes and bounded results only. Raw errors/local paths stay outside source; no credentials, protected inventory or unrelated conversation is retained.

## Handoff update protocol

Refresh after the next authorized validated change. Retain source/runtime/consumer distinctions, real failures and unrun gates. Validate a725 schema/formats, twelve headings, size and links before PR handoff.

## Compaction and supersession

Git and dated evidence retain earlier snapshots. ADR not required: apply existing ADR0012/0019 and proposed0026/0033 boundaries; no source contract, authority or human disposition is changed.
