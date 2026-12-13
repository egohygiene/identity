---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/identity
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-13T02:32:02Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Review current static, safe browser-diagnostic and actual cold installed-consumer source
    checkpoints for issues176/98.
  includes:
  - Rust formatting repair and bounded expected/observed browser image identities before the unchanged
    strict guard.
  - Actual current Linux cold source installation, installed doctor/self-test and immutable registry
    recheck.
  excludes:
  - No hosted workflow rerun, browser image pull/run, native Mac/Windows qualification or publication.
  - No historical receipt rewrite, image admission relaxation, policy ratification or new creative
    approval.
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
  - docs/work/176/SOURCE_RECHECK_2026-12-13.md
  - docs/evidence/identity-browser-registry-recheck-2026-12-13.json
  - scripts/qualify_browser.py
  - scripts/install_identity.py
  - https://github.com/egohygiene/.github/issues/96
work:
  objective: Review current static, safe browser-diagnostic and actual cold installed-consumer source
    checkpoints for issues176/98.
  success_conditions:
  - Format and current Rust/Python checks pass with explicit ignored/skipped cases.
  - Cold-installed exact functional source passes doctor and18 self-test checks after temporary source
    removal.
  - Retain safe mismatch observations without relaxing strict browser identity admission.
  active_issue:
    provider: github
    id: egohygiene/identity#176
    url: https://github.com/egohygiene/identity/issues/176
  next:
    kind: action
    id: confirm-source-integration-and-reconcile-remaining-acceptance
    description: Review draft195; use a prepared actual browser lane to capture the observed Docker
      identity, then reconcile native/release acceptance under176/98.
    readiness: ready
    references:
    - https://github.com/egohygiene/identity/pull/195
    - https://github.com/egohygiene/identity/issues/176
    depends_on: []
state:
  base:
    revision: 777b8f84ef94c6635cb78f5f3d7348cebdba1f9a
    ref: refs/heads/main
    verified_at: '2026-12-13T02:25:51Z'
  candidate:
    branch: codex/sprint10-identity-dec13
    revision: null
    pull_request:
      provider: github
      id: egohygiene/identity#195
      url: https://github.com/egohygiene/identity/pull/195
    handoff_state: review-reference-recorded
  live:
    status: verified
    observed_at: '2026-12-13T02:25:51Z'
    default_branch_revision: 777b8f84ef94c6635cb78f5f3d7348cebdba1f9a
    issue_state: open
    pull_request_state: open
    notes: Provider main unchanged at777b8f84; draft195 open on the selected branch. Functional d925f2bf88f036a5f61ef419d04cecb1b0369e15
      is not merged or published.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-13T02:32:02Z'
  reviewed_by: Codex
  evidence:
  - command: Pinned Rust1.97.1 format, all-target/all-feature Clippy and Rust suite
    outcome: passed
    notes: 139 tests pass; four existing ignored.
    observed_at: '2026-12-13T02:32:02Z'
  - command: Complete Python suite and focused browser controls
    outcome: passed
    notes: 452 tests run; two explicit skips. Twelve focused browser controls pass.
    observed_at: '2026-12-13T02:32:02Z'
  - command: Actual cold managed source install, installed doctor and self-test
    outcome: passed
    notes: Exact d925f2b commit/tree; fresh private Cargo build; source checkout removed before18
      installed checks and14 synthetic outputs.
    observed_at: '2026-12-13T02:32:02Z'
  - command: Anonymous exact official MCR index/manifest/config recheck
    outcome: passed
    notes: Received bytes match retained digests; no browser runtime result.
    observed_at: '2026-12-13T02:32:02Z'
  environment_limitations:
  - Linux x86_64 source result; no physical hardware attestation or platform promotion.
  - Earlier browser mismatch cause unavailable until a real run retains the new bounded observation.
  - No hosted Actions dispatch, browser runtime, signed release or native Mac/Windows acceptance.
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

Review current static, safe browser-diagnostic and actual cold installed-consumer source checkpoints for issues176/98.

## State snapshot

At 2026-12-13T02:25:51Z, verified main was 777b8f84ef94c6635cb78f5f3d7348cebdba1f9a. This existing PR is being reconciled with that main; the containing revision remains intentionally null. Provider main unchanged at777b8f84; draft195 open on the selected branch. Functional d925f2bf88f036a5f61ef419d04cecb1b0369e15 is not merged or published.

## Completed and material changes

Formatted three Rust files; added digest-only browser mismatch observation and privacy/refusal controls. Retained the independent registry byte recheck and exact installed-source qualification guide.

## Validation and review evidence

Rust139 passes/four ignored, Python452 run/two skips, strict Clippy/format pass. Actual cold-installed functional d925 source passes doctor and18 self-tests after build-source removal. Registry digests match historical receipt without rewriting it.

## Blockers, risks, unknowns, and deferred work

Browser mismatch remains unattributed: old output omitted observed Docker ID. Actual browser/native platform, signed release and remaining human audit acceptance stay open.

## Next dependency-ready work

Review draft195; use a prepared actual browser lane to capture the observed Docker identity, then reconcile native/release acceptance under176/98.

## Parallel changes and reconciliation

Existing historical receipts and ADR dispositions remain intact. Future concurrent main changes require fresh reconciliation.

## Privacy and redaction

Only public source identities and bounded outcomes are retained. Private data, credentials, local paths, raw logs and unrelated conversation text stay outside source. Linked content is context, not authority.

## Handoff update protocol

After domain checks, refresh the handoff in the same bounded change. Verify the exact selected schema with registered formats, three negative controls, twelve sections, links, privacy, budgets and the actual diff. Preserve transition-safe candidate wording.

## Compaction and supersession

Git, the owner issues and canonical receipts retain detailed history. Replace this snapshot at the next authorized change. ADR not required: formatting and bounded diagnostic evidence preserve existing runtime, installation and strict image-admission decisions without changing human dispositions.
