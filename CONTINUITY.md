---
schema_version: "aether.repository-continuity/v1"
repository:
  id: "egohygiene/identity"
  visibility: "public"
  default_branch: "main"
  continuity_path: "CONTINUITY.md"
document:
  status: "active"
  updated_at: "2026-12-07T18:55:35Z"
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: "Confine SVG image inputs and normalize hostile JSON/token source failures."
  includes: ["Current candidate, static inspection, owner review and exact unexecuted checks."]
  excludes: ["Historical receipts, original creative records, release publication and native support promotion remain separately owned."]
  precedence: ["user-and-runtime-instructions","scoped-repository-instructions","live-repository-and-work-tracker-state","canonical-repository-sources","continuity-checkpoint"]
  canonical_sources: ["AGENTS.md","ROADMAP.md","docs/work/116/ENGINEERING_CLOSEOUT_2026-12-06.md","https://github.com/egohygiene/identity/issues/98#issuecomment-7492343887","scripts/identity_validation/common.py","scripts/identity_validation/tokens.py","scripts/validate_identity.py","src/quality/source.rs","src/brandkit/render.rs","tests/test_identity_source_confinement.py","https://github.com/egohygiene/identity/issues/98","https://github.com/egohygiene/identity/issues/176","https://github.com/egohygiene/identity/issues/116"]
work:
  objective: "Confine SVG image inputs and normalize hostile JSON/token source failures."
  success_conditions: ["Candidate changes remain reviewable without claiming unavailable execution.","A working executor or native Mac run records exact new inputs and repairs failures before qualification."]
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
    revision: "27e9edb68de100e33ec052a950b0a7da667ea663"
    ref: "27e9edb68de100e33ec052a950b0a7da667ea663"
    verified_at: "2026-12-07T18:55:35Z"
  candidate:
    branch: "codex/176-confined-source-readers-20261207"
    revision: null
    pull_request:
      provider: "github"
      id: "egohygiene/identity#180"
      url: "https://github.com/egohygiene/identity/pull/180"
    handoff_state: "in-progress"
  live:
    status: "verified"
    observed_at: "2026-12-07T18:55:35Z"
    default_branch_revision: "d837acae77943019694944f65a53ee92a5884b70"
    issue_state: "open"
    pull_request_state: "draft"
    notes: "Main remains the December 6 closeout. Issue 70 is closed; issues 98, 116 and 176 remain open. This candidate is not merged, executed, released or deployed."
  parallel_changes: [{"provider":"github","id":"egohygiene/identity#177","url":"https://github.com/egohygiene/identity/pull/177"},{"provider":"github","id":"egohygiene/identity#178","url":"https://github.com/egohygiene/identity/pull/178"},{"provider":"github","id":"egohygiene/identity#179","url":"https://github.com/egohygiene/identity/pull/179"},{"provider":"github","id":"egohygiene/identity#181","url":"https://github.com/egohygiene/identity/pull/181"},{"provider":"github","id":"egohygiene/identity#182","url":"https://github.com/egohygiene/identity/pull/182"}]
review:
  status: "partial"
  reviewed_at: "2026-12-07T18:55:35Z"
  reviewed_by: "Codex"
  evidence: [{"command":"Connected GitHub immutable source/diff and scoped static review","outcome":"limited","observed_at":"2026-12-07T18:55:35Z","notes":"Locked usvg API inspection confirms its nested-data parser independently denies string image reads. Canonical/generated Python edits and parent token edits are compared statically. Six Python and six Rust controls are prepared, NOT RUN."},{"command":"Current candidate Cargo, Python, schema-engine, installer and native execution","outcome":"not-run","observed_at":"2026-12-07T18:55:35Z","notes":"Managed environment failed startup with configuration-capabilities error; no shell or test runtime available."},{"command":"December 6 qualified baseline (historical evidence, not this candidate)","outcome":"passed","observed_at":"2026-12-06T16:40:58+00:00","notes":"See exact-source closeout:119 Rust passes;348 Python passes/two skips;424 renderer tests; browser/archive/install/recovery evidence. New source changes invalidate carry-forward qualification."}]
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

User/runtime instructions, scoped instructions, verified live state and canonical owners outrank this handoff.

## Resume protocol

Read AGENTS.md, current candidate diff, December 6 closeout and live issues/PRs. Recheck heads before acting.

## Current objective and success conditions

Confine SVG image inputs and normalize hostile JSON/token source failures. Execution and native qualification are still required.

## State snapshot

This candidate is a draft based on the immutable metadata base. Main is unchanged; no new release is available.

## Completed and material changes

The candidate builds on token projection, denies outer SVG string-image reads and retains embedded data. Strict finite/depth JSON handling, token metadata types and flattened-name uniqueness have focused controls, including nested inline SVG external-byte invariance.

## Validation and review evidence

Locked usvg API inspection confirms its nested-data parser independently denies string image reads. Canonical/generated Python edits and parent token edits are compared statically. Six Python and six Rust controls are prepared, NOT RUN. Current executable checks are NOT RUN. Historical December 6 passes retain their original source only.

## Blockers, risks, unknowns, and deferred work

The managed executor failed startup. Current compilation/tests, real self-source output preservation, Mac lifecycle,
new official artifacts, minima/signing and released site/Mantle rollback remain unqualified.

## Next dependency-ready work

Run the pinned candidate instructions on a working executor or the native Mac; capture exact receipts and fix failures.
Do not promote draft or planned states using source review alone.

## Parallel changes and reconciliation

Known peers are listed in metadata. Combine exact owned paths, preserving the source-reader dependency on token projection.
Refresh this checkpoint after the actual combined checks and inspect newer edits before merging.

## Privacy and redaction

Only public source hashes, scoped owner decisions and limitations are retained. No private paths or transcript text.

## Handoff update protocol

Reconcile semantics, pinned schema/formats, twelve headings, size and domain evidence before handoff. This checkpoint
has static field/budget inspection only; YAML/schema-engine and official conformance checks remain unavailable.

## Compaction and supersession

Keep below 240 lines/16,384 UTF-8 bytes. Git and canonical issues retain history, reviews and original receipts.
