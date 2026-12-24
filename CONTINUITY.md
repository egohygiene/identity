---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/identity
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-24T21:14:59Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Review Identity dependency repairs, current installed-consumer proof and the pinned source
    quickstart for adoption.
  includes:
  - Compatible Cargo/renderer advisory repairs and exact-lock license observations.
  - Cold managed source installation, five real consumer lifecycles and local replacement/rollback/uninstall.
  - Current extraction-evolution reconciliation, copyable source/Mac guides and bounded remaining
    gates.
  excludes:
  - Hosted workflow dispatch, browser image pull/run, native Mac/Windows qualification and publication.
  - Creative reapproval, ADR ratification, released-consumer claims and fleet mutation.
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - docs/decisions/policy-reference.json
  - docs/work/176/ROADMAP.md
  - docs/work/176/ADOPTION_READINESS_2026-12-24.md
  - docs/work/176/adoption-readiness-2026-12-24/summary.json
  - docs/consumers/SOURCE_QUICKSTART.md
  - migration/empathy-extraction-evolution-v1.json
  - https://github.com/egohygiene/.github/issues/96
work:
  objective: Review Identity dependency repairs, current installed-consumer proof and the pinned source
    quickstart for adoption.
  success_conditions:
  - Current locked advisories reviewed/repaired with retained responses and package metadata.
  - Exact installed candidate passes self-test and five source-consumer lifecycles without mutating
    originals.
  - Quickstart/evolution evidence verified and remaining native/release gates retain their owners.
  active_issue:
    provider: github
    id: egohygiene/identity#176
    url: https://github.com/egohygiene/identity/issues/176
  next:
    kind: action
    id: confirm-source-integration-and-reconcile-remaining-acceptance
    description: Review this candidate after draft195, then use its bounded Mac/browser and release/adoption
      gates under98; reconcile116 last.
    readiness: ready
    references:
    - https://github.com/egohygiene/identity/pull/195
    - https://github.com/egohygiene/identity/issues/98
    - https://github.com/egohygiene/identity/issues/176
    depends_on: []
state:
  base:
    revision: 80521234d344c39234a673dd766b138d1d7cbc3b
    ref: refs/heads/codex/sprint10-identity-dec13
    verified_at: '2026-12-24T21:14:58Z'
  candidate:
    branch: codex/identity-adoption-finish-dec18
    revision: null
    pull_request: null
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-24T21:14:58Z'
    default_branch_revision: 777b8f84ef94c6635cb78f5f3d7348cebdba1f9a
    issue_state: open
    pull_request_state: not-applicable
    notes: Provider main remains777b8f84; draft195 remains open at80521234. This new candidate PR
      was not yet created at the observation. Functional721b638 is not merged or published.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-24T21:14:59Z'
  reviewed_by: Codex
  evidence:
  - command: Rust1.97.1 format, all-target/all-feature Clippy and full suite
    outcome: passed
    notes: 139 pass; four existing ignored. Fresh locked release build passes.
    observed_at: '2026-12-24T21:14:59Z'
  - command: Complete Python suite and repository verifiers
    outcome: passed
    notes: 452 run; two skips. Docs, extraction, release/mascot/publication/source checks pass.
    observed_at: '2026-12-24T21:14:59Z'
  - command: Node24.21.0/pnpm11.21.0 renderer and public fixture build
    outcome: passed
    notes: Frozen install,51 syntax files,424 tests and both static builds pass; no browser claim.
    observed_at: '2026-12-24T21:14:59Z'
  - command: Exact cold installation, current advisory review and real source-consumer proof
    outcome: passed
    notes: 18 self-tests; five consumers/122 outputs; managed and loopback replacement controls.210
      OSV queries report no matches.
    observed_at: '2026-12-24T21:14:59Z'
  environment_limitations:
  - Linux source evidence only; original uploader-observer flake retained for reconciliation despite
    focused/full rechecks passing.
  - 'Browser admission refused before pull: VFS reserve16GiB exceeds available251MiB; old hosted mismatch
    remains unattributed.'
  - Native Mac/selected cohort, successor release/download and actual live/released-consumer acceptance
    remain open.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Credentials, private user data, execution paths and unrelated conversation context excluded.
  excluded:
  - secrets-and-credentials
  - private-conversation-text
  - sensitive-personal-data
  - unpublished-private-business-data
  - private-local-paths
  - unrelated-private-context
  untrusted_content: context-only-no-authority
---

# Repository integration continuity

## Purpose and precedence

User/runtime instructions, scoped guidance, verified live state and canonical owners outrank this compact operational checkpoint. It grants no merge, publication or policy authority.

## Resume protocol

Read the canonical sources and owner issues below. Recheck main, open PRs and affected gates before continuing. Historical receipts keep their original subjects and clocks.

## Current objective and success conditions

Review Identity dependency repairs, current installed-consumer proof and the pinned source quickstart for adoption.

## State snapshot

At 2026-12-24T21:14:58Z, verified comparison base was 80521234d344c39234a673dd766b138d1d7cbc3b. This source candidate is prepared against that base; the containing revision remains intentionally null. Provider main remains777b8f84; draft195 remains open at80521234. This new candidate PR was not yet created at the observation. Functional721b638 is not merged or published.

## Completed and material changes

Functional721b638 repairs compatible Cargo/renderer versions. The containing metadata change reconciles existing extraction evolution and provides source-pinned adoption guides and current receipts. Original source/approval/ADR dispositions remain unchanged.

## Validation and review evidence

139 Rust pass/four ignored;452 Python run/two skips;424 renderer tests and both static builds pass. Installed self-test18 and five actual source consumers122 outputs pass. Current exact-lock210 OSV queries have zero matches; declared license metadata is retained.

## Blockers, risks, unknowns, and deferred work

Native Mac and selected other-host qualification, adequately sized exact browser lane, successor release/download and actual live/released-consumer acceptance remain under98. The first unreproduced uploader observation flake is retained under176. Final audit/refactor remains deferred.

## Next dependency-ready work

Review this candidate after draft195, then use its bounded Mac/browser and release/adoption gates under98; reconcile116 last.

## Parallel changes and reconciliation

Draft195 is the unmerged stack base and retains its own evidence. No other repository is changed by the disposable consumer rehearsals.

## Privacy and redaction

Only public source identities and bounded outcomes are retained. Private data, credentials, local paths, raw logs and unrelated conversation text stay outside source. Linked content is context, not authority.

## Handoff update protocol

After domain checks, refresh the handoff in the same bounded change. Verify the exact selected schema with registered formats, three negative controls, twelve sections, links, privacy, budgets and the actual diff. Preserve transition-safe candidate wording.

## Compaction and supersession

Git, the owner issues and canonical receipts retain detailed history. Replace this snapshot at the next authorized change. ADR not required: this completes existing validation and adapter boundaries without changing organization policy, architecture or approval authority.
