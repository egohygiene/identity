---
schema_version: "aether.repository-continuity/v1"
repository:
  id: "egohygiene/identity"
  visibility: "public"
  default_branch: "main"
  continuity_path: "CONTINUITY.md"
document:
  status: "active"
  updated_at: "2026-12-07T22:45:12Z"
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: "Reconcile integrated Identity sources and preserve the next executable qualification and Mac trial gates."
  includes: ["Verified source integration, local/XDG pilot pins, remaining audit/adoption gates and honest unexecuted checks."]
  excludes: ["Historical receipts, original creative records, release publication and native support promotion remain separately owned."]
  precedence: ["user-and-runtime-instructions","scoped-repository-instructions","live-repository-and-work-tracker-state","canonical-repository-sources","continuity-checkpoint"]
  canonical_sources: ["AGENTS.md","docs/releases/INSTALLING.md","scripts/install_identity.py","Taskfile.yml","docs/consumers/MAC_PILOT.md","docs/decisions/ADR-0037-managed-user-installation.md","docs/work/116/ENGINEERING_CLOSEOUT_2026-12-06.md","https://github.com/egohygiene/identity/issues/176","https://github.com/egohygiene/identity/issues/98","docs/work/176/MAC_CANDIDATE_XDG_2026-12-07.json","docs/work/176/LOCAL_PILOT_2026-12-07.md"]
work:
  objective: "Reconcile integrated Identity sources and preserve the next executable qualification and Mac trial gates."
  success_conditions: ["Merged checkpoint and current main facts match the provider graph and exact tree.","Pilot source pins, source approval and remaining audit/adoption ownership stay explicit.","Execute current controls and native trial before qualification."]
  active_issue:
    provider: "github"
    id: "egohygiene/identity#176"
    url: "https://github.com/egohygiene/identity/issues/176"
  next:
    kind: "action"
    id: "identity-execute-mac-candidate"
    description: "Compile and exercise the integrated sources, source round trip and owned-prefix install lifecycle; repair observed failures before native/release/adoption qualification."
    readiness: "blocked"
    references: ["https://github.com/egohygiene/identity/issues/176","https://github.com/egohygiene/identity/issues/98"]
    depends_on: ["working-executor-or-native-mac-trial"]
state:
  base:
    revision: "94f148b6ce3dcd8236c048dcafbcd299c6b90f56"
    ref: "94f148b6ce3dcd8236c048dcafbcd299c6b90f56"
    verified_at: "2026-12-07T22:45:12Z"
  candidate:
    branch: "codex/176-postmerge-reconciliation-20261207"
    revision: null
    pull_request: null
    handoff_state: "post-merge-reconciliation"
  live:
    status: "verified"
    observed_at: "2026-12-07T22:45:12Z"
    default_branch_revision: "94f148b6ce3dcd8236c048dcafbcd299c6b90f56"
    issue_state: "open"
    pull_request_state: "not-applicable"
    notes: "Before this documentation draft, no open Identity PRs remained. PR183 merged first; PR184 was retargeted to main and then merged; PR180 was already integrated and administratively closed. This candidate changes only the operational handoff; source integration does not establish execution, release or deployment."
  parallel_changes: []
review:
  status: "partial"
  reviewed_at: "2026-12-07T22:45:12Z"
  reviewed_by: "Codex"
  evidence: [{"command":"GitHub PR/main/commit/tree/compare readback after authorized merges","outcome":"passed","observed_at":"2026-12-07T22:45:12Z","notes":"PR183 merge 2f385b8fe3e944a746cde4f3209ff6bf44b33bfe, PR184 merge 94f148b6ce3dcd8236c048dcafbcd299c6b90f56; final tree 6d09ecadd17a78396fc7dddefc86ed2c109d1d1b matches the exact reviewed integration checkpoint. PR177/178/179/181/182 auto-reconciled; PR180 head is contained and its redundant container closed, merged=false. No open PRs before this documentation draft."},{"command":"Continuity metadata/heading/budget/reference and issue-marker inspection","outcome":"limited","observed_at":"2026-12-07T22:45:12Z","notes":"Pinned continuity/decision guidance read remotely; deterministic JSON-scalar, heading, size and GitHub-reference inspection is limited. YAML/schema-engine, git diff --check and official owner conformance are unavailable."},{"command":"Python/Task/config/schema/Cargo/build/zipapp/native execution on December 7 sources","outcome":"not-run","observed_at":"2026-12-07T22:45:12Z","notes":"Source integration does not transfer December 6 passes. Forty installer controls are authored, fourteen new; current compilation, managed install lifecycle, source round trip and native Mac checks remain unexecuted."},{"command":"December 6 qualified baseline (historical evidence, not current sources)","outcome":"passed","observed_at":"2026-12-06T16:40:58+00:00","notes":"Exact-source closeout retains 119 Rust passes; 348 Python passes/two skips; 424 renderer tests; browser/archive/install/recovery evidence. These results do not qualify the new December 7 product changes."}]
  environment_limitations: ["Managed runtime remains starting with no declared executable capabilities; prior startup failures and the current wait supply no passing check.","Current product sources have not compiled or run; static review and merge are not executable qualification.","No hosted/paid Actions dispatched, new tag/release/deployment created, or native platform row promoted.","The December 7 source-packet approval by szmyty remains settled; canonical application runtime and actual released-consumer adoption remain separate gates."]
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

Read AGENTS.md, current main and issues #176/#98/#116 before selecting work. The pinned Mac guide remains
[the reviewed guide snapshot](https://github.com/egohygiene/identity/blob/8b99cecc011d0ab8779645a137d107c510c61938/docs/consumers/MAC_PILOT.md).

## Current objective and success conditions

Reconcile source integration while keeping actual executable, native and release acceptance visible.

## State snapshot

Main is `94f148b6ce3dcd8236c048dcafbcd299c6b90f56`, tree `6d09ecadd17a78396fc7dddefc86ed2c109d1d1b`.
PR183 merged before PR184, preserving the six checkpoint heads. PR180 was already contained; its old-base
container was closed with [the exact explanation](https://github.com/egohygiene/identity/pull/180#issuecomment-7498403445).
No open Identity PRs remained before this documentation-only reconciliation draft was created.

## Completed and material changes

Current source includes doctor/self-test, approved canonical .identity source, token/source repairs,
the audit roadmap and managed installation. The pilot uses .cache/identity/pilot and sibling checks;
normal durable installs use configurable XDG data. Canonical owners remain installer/Task code and #176.
The Mac guide still pins functional source `fadfdf9436e39dd9d59222784bbafe39bd791837`,
tree `5dc82b015729ee7a954746749b6236d82d0a7ec4`; later documentation and merge commits do not change that pin.

## Validation and review evidence

Provider heads, graph containment and exact post-merge trees were verified. This draft changes no product code.
Forty installer controls are authored, fourteen new. Current Python/Task/schema/Cargo/build/zipapp/native
checks are NOT RUN. December 6 execution receipts retain their original source and cannot qualify new code.
Metadata/heading/size/reference inspection is limited; owner schema-engine and official conformance are unavailable.

## Blockers, risks, unknowns, and deferred work

The managed runtime is still starting. Real install/rollback, source round trip, native smoke and audit
residuals remain under #176. The exact source-packet approval is settled; it is not release or ADR acceptance.
All native release rows remain planned. No new tag/release, deployed kit or released-consumer adoption is claimed.

## Next dependency-ready work

On a working executor/native Mac, run the pinned guide and current source checks, retain actual reports and
repair failures. #98 owns real source/adoption, successor release/download/site and released-Mantle outcomes;
#116 coordinates and closes last. All three issues remain open.

## Parallel changes and reconciliation

No other open Identity PRs were observed before this documentation candidate. Recheck live heads before
further work. Source integration is complete; this operational reconciliation remains a reviewable draft.

## Privacy and redaction

Only public source hashes, decisions and limits are retained. No private paths, credentials or transcript text.

## Handoff update protocol

Refresh source pins, live state, exact checks and this handoff together. Reference ADR-0012/0019 and the
existing token/source boundaries. ADR-0035/0036/0037 remain proposed; no new ADR is needed for current-state docs.

## Compaction and supersession

Keep below 240 lines/16,384 UTF-8 bytes. Canonical receipts/issues and Git retain history.
