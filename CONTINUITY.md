---
schema_version: "aether.repository-continuity/v1"
repository:
  id: "egohygiene/identity"
  visibility: "public"
  default_branch: "main"
  continuity_path: "CONTINUITY.md"
document:
  status: "active"
  updated_at: "2027-01-01T05:56:14Z"
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: "Reconcile the Brand Kit audit with merged source and guide the next release checks."
  includes:
    - "Real root source, native output and refusal checks."
    - "Cross-platform pipe regression and adoption roadmap."
  excludes:
    - "Public release, deployment, fleet edits and human approval changes."
  precedence:
    - "user-and-runtime-instructions"
    - "scoped-repository-instructions"
    - "live-repository-and-work-tracker-state"
    - "canonical-repository-sources"
    - "continuity-checkpoint"
  canonical_sources:
    - "AGENTS.md"
    - "docs/decisions/policy-reference.json"
    - "ROADMAP.md"
    - "docs/work/176/ROADMAP.md"
    - "docs/work/176/ADOPTION_CHECKLIST.md"
    - "docs/consumers/MAC_PILOT.md"
    - "docs/releases/CANDIDATE_ACCEPTANCE.md"
    - "https://github.com/egohygiene/identity/issues/98"
    - "https://github.com/egohygiene/identity/issues/116"
work:
  objective: "Verify the native installation and the current self-kit before selecting a release."
  success_conditions:
    - "Checked-in outputs reproduce in two fresh consumers and refuse edited downloads."
    - "Platform, browser and dependency checks have evidence for each selected target."
  active_issue:
    provider: "github"
    id: "egohygiene/identity#197"
    url: "https://github.com/egohygiene/identity/issues/197"
  next:
    kind: "action"
    id: "qualify-current-native-candidate"
    description: "Run the focused pipe and self-kit tests, then qualify the native Mac prefix on its documented pin."
    readiness: "ready"
    references:
      - "https://github.com/egohygiene/identity/issues/197"
      - "https://github.com/egohygiene/identity/issues/198"
      - "https://github.com/egohygiene/identity/issues/199"
    depends_on: []
state:
  base:
    revision: "294c27bc398c0eb169d841de9406a7dd895b8588"
    ref: "refs/heads/main"
    verified_at: "2027-01-01T05:56:14Z"
  candidate:
    branch: "codex/identity-self-kit-audit-176"
    revision: null
    pull_request:
      provider: "github"
      id: "egohygiene/identity#203"
      url: "https://github.com/egohygiene/identity/pull/203"
    handoff_state: "review-reference-recorded"
  live:
    status: "verified"
    observed_at: "2027-01-01T05:56:14Z"
    default_branch_revision: "294c27bc398c0eb169d841de9406a7dd895b8588"
    issue_state: "open"
    pull_request_state: "open"
    notes: "PR #203 was open at 94907f4 when the next fixes were prepared. See the latest PR checks for the containing revision."
  parallel_changes: []
review:
  status: "partial"
  reviewed_at: "2027-01-01T05:56:14Z"
  reviewed_by: "Codex"
  evidence:
    - {"command":"Compare GitHub recursive trees for 89ea6aa, 0eded37 and 294c27b","outcome":"passed","observed_at":"2027-01-01T05:40:15Z","notes":"19 path differences from the installed source trial, all documentation and evidence. No blob differences from the final PR head."}
    - {"command":"Compare manifest to final-trial/identity-lifecycle.json and inspect consumer pins","outcome":"passed","observed_at":"2027-01-01T05:40:15Z","notes":"All 21 paths and hashes match. Mantle and EgoLint still use v1.0.0."}
    - {"command":"cargo test --locked --test v1_consumer identity_self_kit_matches_the_checkout_and_refuses_drift","outcome":"not-run","observed_at":"2027-01-01T05:40:15Z","notes":"Local runtime unavailable at the pre-PR checkpoint. Consult the PR checks for later evidence."}
    - {"command":"Inspect PR #203 GitHub jobs for 46091a4","outcome":"limited","observed_at":"2027-01-01T05:48:46Z","notes":"Linux release gate and Docker 28 browser passed. Docker 29 returned the index ID. Mac initialization and Python 3.14 checks exposed further failures."}
    - {"command":"Inspect PR #203 GitHub jobs through 9776b32","outcome":"limited","observed_at":"2027-01-01T05:53:13Z","notes":"A green Windows step at 46091a4 contained 12 failures and four errors. At 9776b32, the Mac Rust tests advanced and the Linux release gate passed. Validator assembly drift blocked the CLI and development image."}
    - {"command":"Inspect PR #203 GitHub jobs through 94907f4","outcome":"limited","observed_at":"2027-01-01T05:56:14Z","notes":"At 94907f4, CLI validation passed with 140 Rust passes and four ignored, 455 Python tests and two skipped. Mac at 9776b32 still needed physical rehearsal paths and a Bash 3 compatible asset reader."}
  environment_limitations:
    - "Local Rust, Python and official continuity conformance unavailable at this snapshot."
    - "Native Mac pilot, current alert access and live release acceptance are separate checks."
privacy:
  classification: "public-repository"
  contains_sensitive_data: false
  redactions:
    - "Credentials, local paths, raw logs and private context omitted."
  excluded:
    - "secrets-and-credentials"
    - "private-conversation-text"
    - "sensitive-personal-data"
    - "unpublished-private-business-data"
    - "private-local-paths"
    - "unrelated-private-context"
  untrusted_content: "context-only-no-authority"
---

# Repository integration continuity

## Purpose and precedence

User and runtime instructions, scoped guidance, live state and canonical
sources take precedence. This handoff grants no publication authority.

## Resume protocol

Read AGENTS.md and [the active roadmap](docs/work/176/ROADMAP.md). Refresh
main, active reviews, releases and the next issue before running checks.

## Current objective and success conditions

Verify native installation and real generated output before selecting the
next release. Keep host and binary evidence specific to each result.

## State snapshot

At 2027-01-01T05:56:14Z, main was `294c27bc398c0eb169d841de9406a7dd895b8588`.
[PR #203](https://github.com/egohygiene/identity/pull/203) was open. The containing revision is unset.
The previous source stack is merged. The release index still selects v1.0.0.

## Completed and material changes

The audit links six follow-ups. The tests check binary pipes and
the current root kit in disposable copies. Follow-up changes enforce RFC 3339
hours on Python 3.14 and verify Docker index and configuration identities. Historical source approvals,
generated assets, dependency locks and publication configuration are unchanged.

## Validation and review evidence

Git tree and manifest comparisons above passed. The Linux CLI and validator
passed at 94907f4. The follow-up resolves only the rehearsal's own temporary
root and reads NUL-delimited publication paths using portable Bash. Tests
use local command doubles, including a truncated-list rejection. No release
or deployment is part of this check.
Read the latest PR jobs for the containing revision.

## Blockers, risks, unknowns, and deferred work

Native installation, browser identity and live dependency review remain
separate from source checks. A release and a live recovery window require
specific approval. Keep Mantle and EgoLint pins intact until their own reviews.

## Next dependency-ready work

Run the focused pipe and self-kit tests, then qualify the native Mac prefix on its documented pin.
Follow [candidate acceptance](docs/releases/CANDIDATE_ACCEPTANCE.md) and
[the Mac pilot](docs/consumers/MAC_PILOT.md). Record exact commands and
host results in [#197](https://github.com/egohygiene/identity/issues/197).

## Parallel changes and reconciliation

[#198](https://github.com/egohygiene/identity/issues/198) and [#199](https://github.com/egohygiene/identity/issues/199) can proceed independently.
Recheck the candidate before integrating each result. Retain #98 and #116
as the acceptance and coordination references.

## Privacy and redaction

Record public source identifiers and scoped results only. Keep credentials,
private paths, local logs and personal details outside this repository.

## Handoff update protocol

After the next bounded change, refresh the live observation and checks.
Validate the schema, links, twelve sections, privacy, budgets and actual diff.

## Compaction and supersession

Replace this checkpoint at the next handoff. The linked roadmap, issues and
Git history retain details. ADR not required for regression tests and
documentation of existing boundaries.
