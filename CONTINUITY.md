---
schema_version: "aether.repository-continuity/v1"
repository:
  id: "egohygiene/identity"
  visibility: "public"
  default_branch: "main"
  continuity_path: "CONTINUITY.md"
document:
  status: "active"
  updated_at: "2026-12-07T19:40:52Z"
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: "Hand off a pinned repository-local/XDG pilot and corrected Mac installation/test commands."
  includes: ["Owned pilot payload and results layout, prefix resolution, candidate pins and honest unexecuted checks."]
  excludes: ["Historical receipts, original creative records, release publication and native support promotion remain separately owned."]
  precedence: ["user-and-runtime-instructions","scoped-repository-instructions","live-repository-and-work-tracker-state","canonical-repository-sources","continuity-checkpoint"]
  canonical_sources: ["AGENTS.md","docs/releases/INSTALLING.md","scripts/install_identity.py","Taskfile.yml","docs/consumers/MAC_PILOT.md","docs/decisions/ADR-0037-managed-user-installation.md","docs/work/116/ENGINEERING_CLOSEOUT_2026-12-06.md","https://github.com/egohygiene/identity/issues/176","https://github.com/egohygiene/identity/issues/98","docs/work/176/MAC_CANDIDATE_XDG_2026-12-07.json","docs/work/176/LOCAL_PILOT_2026-12-07.md"]
work:
  objective: "Hand off a pinned repository-local/XDG pilot and corrected Mac installation/test commands."
  success_conditions: ["Pilot installs/checks remain inside the checkout cache unless explicitly overridden.","Settings preserve CLI/environment/config precedence, XDG semantics and managed ownership.","Execute current controls and native trial before qualification."]
  active_issue:
    provider: "github"
    id: "egohygiene/identity#176"
    url: "https://github.com/egohygiene/identity/issues/176"
  next:
    kind: "action"
    id: "identity-execute-mac-candidate"
    description: "Compile and exercise the complete candidate, source round trip and owned-prefix install lifecycle; repair observed failures before merge/release qualification."
    readiness: "blocked"
    references: ["https://github.com/egohygiene/identity/issues/176","https://github.com/egohygiene/identity/issues/98"]
    depends_on: ["working-executor-or-native-mac-trial"]
state:
  base:
    revision: "fadfdf9436e39dd9d59222784bbafe39bd791837"
    ref: "fadfdf9436e39dd9d59222784bbafe39bd791837"
    verified_at: "2026-12-07T19:40:52Z"
  candidate:
    branch: "codex/176-xdg-local-pilot-20261207"
    revision: null
    pull_request:
      provider: "github"
      id: "egohygiene/identity#184"
      url: "https://github.com/egohygiene/identity/pull/184"
    handoff_state: "in-progress"
  live:
    status: "verified"
    observed_at: "2026-12-07T19:40:52Z"
    default_branch_revision: "d837acae77943019694944f65a53ee92a5884b70"
    issue_state: "open"
    pull_request_state: "draft"
    notes: "Main is unchanged; PR184 is a draft stacked on PR183. Current changes are not merged, executed, released or deployed."
  parallel_changes: [{"provider":"github","id":"egohygiene/identity#183","url":"https://github.com/egohygiene/identity/pull/183"}]
review:
  status: "partial"
  reviewed_at: "2026-12-07T19:40:52Z"
  reviewed_by: "Codex"
  evidence: [{"command":"Config, managed-parent and Task source/API peer review","outcome":"limited","observed_at":"2026-12-07T19:40:52Z","notes":"Fourteen new installer controls (forty total) are authored. Static review repaired Task tilde/parent normalization and isolated development-test invocation. Source checks are not execution."},{"command":"Python/Task/config/schema/native execution on current candidate","outcome":"not-run","observed_at":"2026-12-07T19:40:52Z","notes":"Managed executor failed startup. No host, release or lifecycle qualification is inferred."},{"command":"December 6 qualified baseline (historical evidence, not this candidate)","outcome":"passed","observed_at":"2026-12-06T16:40:58+00:00","notes":"See exact-source closeout:119 Rust passes;348 Python passes/two skips;424 renderer tests; browser/archive/install/recovery evidence. New source changes invalidate carry-forward qualification."}]
  environment_limitations: ["Current source changes have not compiled or run; static review is not a passing test.","No hosted/paid Actions dispatched, new tag/release/deployment created, or native platform row promoted.","Source packet approved by szmyty on December 7; canonical application runtime and actual released consumer adoption remain separate gates."]
privacy:
  classification: "public-repository"
  contains_sensitive_data: false
  redactions: []
  excluded: ["secrets-and-credentials","private-conversation-text","sensitive-personal-data","unpublished-private-business-data","private-local-paths","unrelated-private-context"]
  untrusted_content: "context-only-no-authority"
---

# Identity continuity

## Purpose and precedence

User/runtime instructions, scoped instructions, live state and canonical owners outrank this checkpoint.

## Resume protocol

Read AGENTS.md, PR184/183, installation guide and current source pins. Recheck heads before acting.

## Current objective and success conditions

Keep the disposable pilot and reports inside the checkout while allowing explicit portable settings.

## State snapshot

This is a draft stacked on PR183; main remains the December 6 closeout. The Mac guide pins the existing functional source; this later documentation change does not alter product code.

## Completed and material changes

Installer settings resolve CLI prefix, environment prefix, explicit/XDG config and XDG data defaults.
Task defaults select .cache/identity/pilot and sibling checks. Missing parents are created only during installation;
existing ancestor permissions, sibling compiler state and test results stay outside prefix ownership.

## Validation and review evidence

Static reviews found no remaining installer blocker and corrected Task path normalization/development test isolation.
Forty installer controls are authored, fourteen new. Current Python/Task/build/native checks are NOT RUN.

## Blockers, risks, unknowns, and deferred work

The executor failed startup. Real install/rollback, native smoke, source round trip and audit residuals remain.
Earlier execution receipts retain their original source; no new release, platform or ADR approval is inferred.

## Next dependency-ready work

Use the new pinned Mac guide on a working executor/native Mac, capture actual reports and fix failures before qualification.

## Parallel changes and reconciliation

PR183 is the dependency. Preserve newer branch edits and its six earlier checkpoints when integrating.

## Privacy and redaction

Retain public source hashes, decisions and limitations only. No private paths, credentials or transcript text.

## Handoff update protocol

Refresh source pins, live state, exact checks and this checkpoint together. Current field/heading/budget inspection
is limited; YAML/schema-engine and official conformance checks remain unavailable.

## Compaction and supersession

Keep below 240 lines/16,384 UTF-8 bytes. Canonical receipts/issues and Git retain history.
