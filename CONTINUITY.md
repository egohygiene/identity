---
schema_version: "aether.repository-continuity/v1"
repository:
  id: "egohygiene/identity"
  visibility: "public"
  default_branch: "main"
  continuity_path: "CONTINUITY.md"
document:
  status: "active"
  updated_at: "2026-11-30T07:06:56Z"
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: "Integrate the frozen-selection multi-target workflow as an unexecuted release-preparation draft."
  includes:
    - "One admitted release identity, explicit primary target builds, target inventories, extracted-binary smoke and exact bundle delivery."
    - "Selection-bound attestation/publication guards, supplied command-double tests and a durable combined handoff."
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
    - "docs/decisions/ADR-0019-immutable-release-contract.md"
    - "docs/decisions/ADR-0036-evidence-backed-multi-target-releases.md"
    - ".github/workflows/release.yml"
    - "scripts/verify_release_admission.py"
    - "scripts/release_bundle.py"
    - "docs/releases/RELEASE_WORKFLOW_MATRIX.md"
    - "docs/work/116/RELEASE_PREPARATION_2026-11-30.md"
work:
  objective: "Integrate the frozen-selection multi-target workflow as an unexecuted release-preparation draft."
  success_conditions:
    - "Freeze one actual admitted source/tag/version identity before the matrix; preserve advancing-main ancestry semantics."
    - "Bind every row, complete bundle and exact publication argv to that identity and passed local-archive receipts."
    - "Preserve action pins/token/prerelease/source gates; record all new executable checks as not-run until a working executor validates them."
  active_issue:
    provider: "github"
    id: "egohygiene/identity#98"
    url: "https://github.com/egohygiene/identity/issues/98"
  next:
    kind: "action"
    id: "execute-complete-release-preparation-stack"
    description: "Use a working executor and the final draft leaf to run focused Python/schema/archive/workflow checks, actual Linux candidate smoke and required documentation/frontends; correct failures before merge or release qualification."
    readiness: "blocked"
    references:
      - "https://github.com/egohygiene/identity/issues/98"
      - "https://github.com/egohygiene/identity/issues/70"
      - "https://github.com/egohygiene/identity/pull/173"
    depends_on:
      - "working-execution-environment"
state:
  base:
    revision: "288d46233e801e67aac7b5a1cd74ded6493045ba"
    ref: "refs/heads/codex/98-release-bundle-20261130"
    verified_at: "2026-11-30T07:06:56Z"
  candidate:
    branch: "codex/98-release-workflow-20261130"
    revision: null
    pull_request: null
    handoff_state: "in-progress"
  live:
    status: "verified"
    observed_at: "2026-11-30T07:06:56Z"
    default_branch_revision: "a2cba4d853ce93fe24a12a01cfc37cf7d741cf40"
    issue_state: "open"
    pull_request_state: "not-applicable"
    notes: "Prior five PRs are merged; Identity80/82/88 closed after exact-source acceptance. Only Identity70/98/116 remain open. Draft stack170-173 is open; this workflow child follows exact288d. All new runtime validation is blocked by failed workspace startup; no new release/source/human approval is selected."
  parallel_changes:
    -
      provider: "github"
      id: "egohygiene/identity#170"
      url: "https://github.com/egohygiene/identity/pull/170"
    -
      provider: "github"
      id: "egohygiene/identity#171"
      url: "https://github.com/egohygiene/identity/pull/171"
    -
      provider: "github"
      id: "egohygiene/identity#172"
      url: "https://github.com/egohygiene/identity/pull/172"
    -
      provider: "github"
      id: "egohygiene/identity#173"
      url: "https://github.com/egohygiene/identity/pull/173"
review:
  status: "partial"
  reviewed_at: "2026-11-30T07:06:56Z"
  reviewed_by: "Codex"
  evidence:
    -
      command: "GitHub exact source/parent/tree/ref and relative-link inspection"
      outcome: "passed"
      observed_at: "2026-11-30T07:06:56Z"
      notes: "Full code leafbd46 changes26 scoped paths; Rust/product/brand/contracts/renderer source is unchanged. Ten changed Markdown files have69 resolvable relative path links; this is tree inspection, not verify_docs execution."
    -
      command: "Independent static workflow/admission and cross-checkpoint review"
      outcome: "limited"
      observed_at: "2026-11-30T07:06:56Z"
      notes: "Seven workflow/admission/test/document files match reviewed blobs. Actual helper flags/paths, four tag gates, frozen four-field selection, complete target set, all-four smoke exporter and explicit publication argv inspected. No Python, Bash/YAML parsing or workflow execution."
    -
      command: "Focused release test modules, schema engine, actual helper/archive/Cargo/native/workflow and required source checks"
      outcome: "not-run"
      observed_at: "2026-11-30T07:06:56Z"
      notes: "The managed environment failed startup. All new executable checks remain unrun; test source/JSON/regex/lexical inspection does not establish merge, platform, release or publication readiness."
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

User/runtime and scoped instructions, live provider evidence and canonical contracts outrank this snapshot. This draft grants no release, platform or human approval.

## Resume protocol

Read AGENTS, RELEASE_PREPARATION_2026-11-30, the actual helper contracts, ADR-0019 and proposed ADR-0036. Recheck current main, draft parents and the remaining issues before selecting work.

## Current objective and success conditions

Integrate the frozen-selection multi-target workflow as an unexecuted release-preparation draft.

## State snapshot

Base is bundle draft173 at 288d46233e801e67aac7b5a1cd74ded6493045ba. Candidate branch is codex/98-release-workflow-20261130; containing revision/pre-PR reference are null. Identity main remains a2cba4d; only #70/#98/#116 remain open.

## Completed and material changes

release.yml now defines selection, explicit native target packaging, complete aggregation and publication jobs. verify_release_admission.py adds optional frozen-selection comparison before outputs while preserving defaults. Target/archive/inventory/bundle helpers own their existing contracts. Guidance and the combined handoff preserve planned support and immutable historical v1.0.0.

## Validation and review evidence

Available evidence is exact GitHub object/ref/source inspection, independent static reviews and limited JavaScript JSON/regex/reference/lexical/path checks. New Python, schema-engine, archive roundtrip, extracted-binary, Cargo, Bash/YAML, native and hosted workflow checks have not run. No runtime proof is inferred from source preparation.

## Blockers, risks, unknowns, and deferred work

Execution failed startup, so this entire new stack is not ready for merge or platform qualification. All cohorts remain planned with unknown OS/libc minima. Actual brand-source selection, full native/runtime/install, release-backed download/site/Mantle acceptance and Aether remote qualification remain open; #116 reconciles last.

## Next dependency-ready work

On a working executor validate the final leaf with the exact planned commands and limits in the combined handoff, fix demonstrated failures, then complete actual candidate/source/native/release acceptance under #70/#98. No hosted dispatch or source approval is inferred.

## Parallel changes and reconciliation

Review parent drafts170 through173 before this leaf. All checkpoint continuity updates are semantically reconciled, not concatenated. Existing program/policy/fleet owners retain their boundaries; no duplicate roadmap issue was created.

## Privacy and redaction

Public source IDs, normalized metadata and bounded outcomes only. Private paths, credentials, environment values, personal context and transcripts are excluded. Publisher NUL lists stay job-local outside the public bundle.

## Handoff update protocol

Refresh after actual validation and immediately before PR handoff. Retain exact base/candidate/live separation, twelve headings and fixed budgets. Aether continuity1.2.0 was read at7abe9b59 through GitHub; pinned decision2.1.0/Hygiene1.2.0 remain unchanged. Structural checks are not official EgoLint conformance.

## Compaction and supersession

Git and canonical records retain history. Replace stale state, preserve exact execution-source dates and never convert authored code or static review into qualification or human approval.
