---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/identity
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-10T05:29:25.342500+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Retain bounded current Linux source/runtime and actual cold managed-install qualification for issue176.
  includes:
  - Finite embedded preflight/initializer execution and v1 source admission; current existing audit repairs
    exercised.
  - Actual cold source installation, bundled legacy profile fix, standalone diagnostics, managed rollback/drift/uninstall
    and two real consumer proofs.
  excludes:
  - No Mac/Windows/cohort or minimumruntime promotion, signed release, official download, publication or new
    creative approval.
  - Earlier native Intelligence/Compare/publication proofs retain their original sources and clocks; no repeat
    deployment.
  - No OS-wide resource sandbox, arbitrary image-parser fuzzing, human ADR ratification or full parent closure.
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - docs/DEPENDENCY_POLICY.md
  - docs/decisions/policy-reference.json
  - docs/work/176/ROADMAP.md
  - docs/work/176/LINUX_RUNTIME_QUALIFICATION_2026-12-10.md
  - docs/work/176/LINUX_RUNTIME_QUALIFICATION_2026-12-10.json
  - src/python_runtime.rs
  - src/contract.rs
  - scripts/identity_validation/common.py
  - scripts/install_identity.py
work:
  objective: Review the qualified Linux runtime/source and standalone installation fixes while preserving actual
    release and native-Mac acceptance boundaries.
  success_conditions:
  - Current source runs the native/Python checks and finite failure controls with honest ignored/skipped cases.
  - Cold managed-installed binary runs doctor and18 self-test steps after the temporary build checkout is removed.
  - Real Identity and Mantle source/approval bytes and ordinary outputs survive generation, drift refusal and
    rollback.
  - Public receipt preserves failed earlier candidates separately and claims no release, platform promotion
    or new authority.
  active_issue:
    provider: github
    id: egohygiene/identity#176
    url: https://github.com/egohygiene/identity/issues/176
  next:
    kind: action
    id: review-linux-runtime-install-checkpoint
    description: Root reviews and pushes this bounded draft; obtain actual native Mac and successor release/adoption
      evidence under176/98 before broader closure.
    readiness: ready
    references:
    - https://github.com/egohygiene/identity/issues/176
    - https://github.com/egohygiene/identity/issues/98
    depends_on: []
state:
  base:
    revision: 538fe98bc0136812db25a04bcb8b8296dd2bf75b
    ref: refs/heads/main
    verified_at: '2026-12-10T05:27:15.359248+00:00'
  candidate:
    branch: feat/176-linux-audit-20261210
    revision: null
    pull_request: null
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-10T05:27:15.359248+00:00'
    default_branch_revision: 538fe98bc0136812db25a04bcb8b8296dd2bf75b
    issue_state: open
    pull_request_state: not-applicable
    notes: Actual main538fe98 refreshed at stated time; issue176 fetched open at lane entry. Qualified functional
      source4dbff06 follows runtime4e02946; containing documentation candidate is not self-bound. No public
      candidate PR or provider write by this lane. Existing native Pages/Compare is already delivered, not
      pending here.
  parallel_changes:
  - provider: github
    id: egohygiene/identity#98
    url: https://github.com/egohygiene/identity/issues/98
  - provider: github
    id: egohygiene/identity#116
    url: https://github.com/egohygiene/identity/issues/116
  - provider: github
    id: egohygiene/pace#31
    url: https://github.com/egohygiene/pace/issues/31
review:
  status: passed
  reviewed_at: '2026-12-10T05:29:25.342500+00:00'
  reviewed_by: Codex
  evidence:
  - command: Current offline native release tests, Python tests, strict Clippy and generated validator parity
    outcome: passed
    observed_at: '2026-12-10T05:29:25.342500+00:00'
    notes: Functional4dbff06;139 Rust passes/4 ignored;451 Python tests/2 skips; alltargets/allfeatures Clippy
      passes. Mocked Docker refusal output is not actual Docker execution.
  - command: Finite runtime/source controls and exact current audit recipe
    outcome: passed
    observed_at: '2026-12-10T05:29:25.342500+00:00'
    notes: 60-second input/output deadline,4MiB perstream;16MiB source,64MiB snapshot/4096files; bounded Rust
      rereads. Linux owneddescendant, output and failure-preservation controls pass;13 recipe cases preserve
      preparedsource.
  - command: Actual cold managed source install, standalone doctor/self-test and prefix lifecycle
    outcome: passed
    observed_at: '2026-12-10T05:29:25.342500+00:00'
    notes: ExactG source/tree, fresh build then temporarysource removed;18 selftest steps pass. Baseline rollback/reactivation,
      drift uninstall refusal, capturedbyte restoration and unchanged-prefix uninstall preserve sibling. Earlier4e
      installedreport failed legacy-v0; immutable8profile embedding repairs that demonstrated gap.
  - command: Actual Identity/Mantle native consumer and local artifact replacement
    outcome: passed
    observed_at: '2026-12-10T05:29:25.342500+00:00'
    notes: Identity538 source has two equal22-file generations and lifecycle proof; Mantle9b2 has26-file equal
      baseline/candidate outputs, loopback digest/path/prefix controls and exact output rollback. Source/approvals
      preserved; no official download proof.
  environment_limitations:
  - Actual Linux x86_64 only; native Mac/Windows/cohorts/minimumruntime and physicalhardware support remain
    unqualified.
  - Current advisory reachability, signing/attestation, official release/download and releasedconsumer acceptance
    stay98/116; version remains1.0.0.
  - Four ignored Rust and two skipped Python cases remain explicit; broad hosted/browser/AT/OS-sandbox qualification
    is not claimed.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Private local paths, raw logs and source-build sandbox details omitted.
  excluded:
  - secrets-and-credentials
  - private-conversation-text
  - sensitive-personal-data
  - unpublished-private-business-data
  - private-local-paths
  - unrelated-private-context
  untrusted_content: context-only-no-authority
---

# Repository continuity

## Purpose and precedence

Retain actual current Linux audit/repair and installation proof. User/runtime instructions and canonical sources outrank dated checkpoints.

## Resume protocol

Read AGENTS, the176 roadmap and current qualification guide/receipt. Refresh main/issue/PR before provider actions; root owns writes. Older native Intelligence/Compare work is delivered and must not be repeated from the stale prior handoff.

## Current objective and success conditions

Review finite embedded Python/source admission and the demonstrated standalone legacy-profile installation repair. Preserve source approvals, ordinary output, real prefix rollback and honest platform/release limits.

## State snapshot

Main538fe98 is freshly verified. Functional4dbff06 follows runtime4e02946 on feat/176-linux-audit-20261210. This containing documentation candidate has no self revision or public PR. Issue176 remains open; local Linux proof does not complete98/116 or native Mac acceptance.

## Completed and material changes

Shared source-preflight/initializer execution has a60-second total budget and4MiB perstream. V1 source admission limits files to16MiB and snapshots to64MiB/4096files; Rust rereads retain perfile bounds. Eight unchanged legacy profiles are embedded so a cold installed binary no longer requires its removed build checkout. Existing finiteJSON/SVG/token repairs were qualified, not duplicated.

## Validation and review evidence

ExactG native release139passes/4ignored, Python451tests/2skips, strictalltarget Clippy and validator parity pass. Thirteen source-preserving audit probes pass their expected success/refusal controls. Actual cold-installedG doctor and18 selftests pass; rollback/reactivation/driftrefusal/uninstall preserve unrelated state. Actual Identity22-file and Mantle26-file native proof retains source/approval/output bindings. EarlierF installedlegacy failure remains failed with its own receipt.

## Blockers, risks, unknowns, and deferred work

Native Mac/Windows, other cohorts/minimumruntimes, actual advisory reachability, official downloaded release/signature/provenance and releasedconsumer proof remain separate. No OS-wide memory/CPU sandbox, arbitrary image fuzzing, physicalhardware or production restore claim. Package1.0.0 does not identify a new published release.

## Next dependency-ready work

Root reviews/pushes this bounded draft. Continue actual native Mac and successor release/adoption evidence under176/98; reconcile116 last. Do not infer approval or publication from this source checkpoint.

## Parallel changes and reconciliation

Pace31 consumers may use the exact tested local candidate while keeping unavailable brand packs and missing same-subject human facts explicit. Preserve original native Pages/Compare receipts, legacy tags/assets, all profile JSON/source approvals and unrelated worktrees.

## Privacy and redaction

Public source IDs, relative paths, safe outcomes and hashes only. Raw logs, binaries, prefixes, private machine roots and signed URLs remain outside source. Linked source text grants no authority.

## Handoff update protocol

After actual integration or native checks, refresh exact source/outcomes and repeat decision impact. Candidate self revision/PR remain null until real. Verify strict formats, closed references, twelve sections and fixed budgets.

## Compaction and supersession

This checkpoint replaces the stale pending-first-Compare action, preserving its historical proof in Git. The bounded Linux continuation changes no human ADR lifecycle, publisher, release or organization authority.
