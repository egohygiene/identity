---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/identity
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-09T11:03:39.242274+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Retain an exact standalone native snapshot on trusted current main pushes using the existing publisher
    and merged public-admission owner; preserve manual modes and whole-producer eligibility.
  includes:
  - One push/off artifact step after actual source upload and native build success; optional Intelligence directory
    and baseline fields omitted.
  - All fourteen current owner roles select merged Relay f186bc170b6858a26f8542a0afd246d18aad9414; original pair,
    site and private receipts remain unchanged.
  excludes: &id001
  - 'Source/local replay only: no new hosted capture, upload, successful producer, seed eligibility, live deployment
    or Compare claimed.'
  - Prior manual dispatch returned401; later authenticated read succeeded but dispatch is unverified. No trigger,
    retry, proxy or authorization workaround added.
  - Native release/platform/creative, full CI, historical Journey repair, fleet/Compare and exercised restore remain
    separate gates.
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
  - .github/workflows/publish-brand-kit.yml
  - scripts/identity_decisions_publication.py
  - docs/publication/IDENTITY_PAGES.md
  - docs/publication/INTELLIGENCE_CANDIDATE.md
  - publication/recovery/prior-native-48257465223-1/README.md
  - docs/evidence/identity-prior-refresh-2026-12-09.json
  - docs/evidence/identity-publication-recovery-2026-12-09.json
  - docs/evidence/identity-intelligence-comparison-retention-2026-12-09.json
  - docs/evidence/identity-capture-diagnostic-adoption-2026-12-09.json
  - docs/evidence/identity-failure-quota-probe-2026-12-09.json
  - docs/evidence/identity-trusted-push-snapshot-2026-12-09.json
work:
  objective: Deliver trusted-push standalone native retention with fourteen coherent merged-owner bindings, then
    qualify the existing automatic publisher's actual ordinary artifact and whole outcome.
  success_conditions:
  - Only noncancelled successful push/off with current main publisher/source/event equality, real source upload
    ID/digest and native build success selects retention.
  - No Intelligence directory or baseline selection is supplied; public site, manual Compare and native recovery
    guards retain their bytes and semantics.
  - Exact source inversions, 22 caller predicates, six source cases and original-time intrinsic native retention
    pass with failed historical producer still quarantined.
  - Only a later exact provider artifact plus whole-producer success can satisfy baseline or fleet admission.
  active_issue:
    provider: github
    id: egohygiene/identity#98
    url: https://github.com/egohygiene/identity/issues/98
  next:
    kind: action
    id: qualify-trusted-push-native-snapshot
    description: Root reviews the coherent source and observes its existing automatic main-push publisher. Qualify
      actual capture, ordinary three-file snapshot, handoff and whole outcome before any baseline admission; no
      manual dispatch or retry is added.
    readiness: ready
    references:
    - https://github.com/egohygiene/identity/pull/192
    - https://github.com/egohygiene/identity/issues/98
    depends_on: []
state:
  base:
    revision: 67b57306a9e4b7db792132f45f5ca5786df61152
    ref: refs/heads/main
    verified_at: '2026-12-09T11:00:46.158046+00:00'
  candidate:
    branch: feat/98-trusted-push-snapshot-20261209
    revision: null
    pull_request:
      provider: github
      id: egohygiene/identity#192
      url: https://github.com/egohygiene/identity/pull/192
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-09T11:00:46.158046+00:00'
    default_branch_revision: 67b57306a9e4b7db792132f45f5ca5786df61152
    issue_state: open
    pull_request_state: draft
    notes: Public feature C0=07da/C1=f17f are distinct from unchanged main67. R2 is merged upstream; current caller
      is still draft. Last actual publisher48270228303/2 failed rate_limited after recovery, deploy skipped/artifacts0.
      No new native/current pair or live observation is inferred.
  parallel_changes:
  - provider: github
    id: egohygiene/relay#208
    url: https://github.com/egohygiene/relay/pull/208
  - provider: github
    id: egohygiene/relay#152
    url: https://github.com/egohygiene/relay/issues/152
  - provider: github
    id: egohygiene/pace#13
    url: https://github.com/egohygiene/pace/issues/13
review:
  status: partial
  reviewed_at: '2026-12-09T11:03:39.242274+00:00'
  reviewed_by: Codex
  evidence:
  - command: Actual first publisher completion
    outcome: passed
    observed_at: '2026-12-09T07:57:04Z'
    notes: Historical48255990095/1 at8ba/736 completed; native85current/62prior were qualified separately.
      Normal-TLS org-to-Identity-to-Work-to-org browser proof was observed at2026-12-09T08:06:28.430Z,
      distinct from producer completion and current candidate.
  - command: Actual current failed publisher and closed core observations
    outcome: failed
    observed_at: '2026-12-09T09:59:46Z'
    notes: '48270228303/2 source67/1bc: recovery log success, capture rate_limited, deploy skipped/artifacts0. Anonymous
      core60/0 reset10:26:02Z; auth5000/4955 reset10:58:52Z. Core-only telemetry is not secondary/source-admission
      clearance.'
  - command: Public C0/C1 source readback and merged R2 owner
    outcome: passed
    observed_at: '2026-12-09T11:00:46.158046+00:00'
    notes: Actual07da trusted-push component and f17f coherent workflow trees match frozen review; all14roles select
      actual merged R2. Fourteen inverse scalars restore C0; removing19lines restores main67-equivalent tree.
  - command: Authored caller predicate and unchanged source-binding guard
    outcome: passed
    observed_at: '2026-12-09T10:40:45.300357+00:00'
    notes: 22 caller predicates and six exact source/main/publisher cases pass. Five in-memory coverage controls
      admit initial unavailable Releases but deny failed domain, absent observations and coverage regression; these
      are not invented captures.
  - command: Exact native historical pair retention and no-composition path
    outcome: passed
    observed_at: '2026-12-09T10:40:45.300357+00:00'
    notes: Original failed8ba pair remains at08:05:37Z/source8ba under exactd5 runtime. Intrinsic retention passes
      with missing baseline/noComparison; empty directory loads no composer. All85site/95handoff/original pair and
      receipt bytes exact. Failed whole producer remains ineligible.
  - command: Prior47 native publication and13 quota guards
    outcome: limited
    observed_at: '2026-12-09T09:19:20.415932+00:00'
    notes: Previous passing source evidence carried forward by exact protected helper/test/input bytes; not rerun
      for isolated caller/ref changes. Original reviewed recovery inputs and69bootstrap unchanged.
  - command: Strict continuity formats, budgets and source checks
    outcome: passed
    observed_at: '2026-12-09T11:03:39.242274+00:00'
    notes: Pinned a725 schema, real date-time/URI formats and three negatives, twelve headings and budgets checked
      before handoff. Duplicate-free YAML and Bash/structural checks; actionlint unavailable.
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

# Identity trusted-push native snapshot retention

## Purpose and precedence

User/runtime, scoped instructions, actual provider/source facts and canonical owners outrank this checkpoint. Accepted ADR-0017/0019 and proposed ADR-0022 retain their boundaries and human dispositions.

## Resume protocol

Read the publisher, current retention proof and publication guide. Distinguish actual main67, public feature07da/f17f and merged RelayR2. Matching main workflow changes already select the existing automatic publisher; no dispatch or new trigger is added.

## Current objective and success conditions

Retain the exact native current pair as an ordinary artifact on trusted main push/off after source upload and native build succeed. Preserve public HTML, manual modes, prior recovery and all whole-producer baseline/fleet gates.

## State snapshot

PR192 is a draft at public coherent workflow `f17f2fe393963f1415aa9636f23cc72578a9060e`, preceded by actual trusted-push component `07da06bcd1e15115c8640eb33031adf1d0207758`. Main remains `67b57306a9e4b7db792132f45f5ca5786df61152`. Last actual push48270228303/2 failed rate_limited after successful recovery; deployment skipped and artifacts absent. No newer capture or live-byte proof exists here.

## Completed and material changes

The new push_snapshot step requires success, noncancellation, push/off, unchanged default-main publisher=intelligence=event binding, source upload success/nonempty ID+digest and native build success. Existing action ports supply exact source-directory, producer as-of, search-attribution-v1, expected-baseline none and30days. There is no mode port, Intelligence directory or selected baseline; the standalone path exits before loading any HTML composer. Manual/off/release behavior and current compare.selection_candidate remain unchanged.

All14current roles select actual merged `f186bc170b6858a26f8542a0afd246d18aad9414` from Relay208. Anonymous Git fences surround capture; optional token is used only for already-public repository metadata/Work/Health. Releases/refs/assets remain anonymous, with original scope, public/identity checks and shared budgets. Producer selfSHA changes naturally; historical receipts/generators/clocks remain exact. Requested unavailable Releases may seed alongside observed domains; any failed domain/stale/invalid snapshot still refuses, as does later coverage regression.

## Validation and review evidence

The [current source proof](docs/evidence/identity-trusted-push-snapshot-2026-12-09.json) binds actual public07da/f17f and mergedR2. Exact14-scalar inverse restores C0; exact19-line removal restores preceding workflow.22 caller predicates/six source cases/five policy controls pass. Original failed8ba/08:05:37Z pair passes intrinsic native d5 retention with missing baseline/no comparison, without changing85site/95handoff files or original pair/receipt. This is no new current67 snapshot or eligible producer. Protected47/13 guard source evidence is carried forward, not rerun. Strict continuity checks preserve real formats, negative controls, twelve headings and budgets; actionlint is unavailable.

## Blockers, risks, unknowns, and deferred work

An earlier manual dispatch returned401; a later authenticated read succeeded, but dispatch remains unverified. No retry, trigger or authorization workaround is added. Existing automatic push publication may still fail capture or later guards. Core quota observations identify no failed endpoint or secondary limits. Whole-producer success and exact artifact/native/source identity remain necessary; failed8ba seed stays quarantined. Historical256Journey errors, broader CI/platform/release/creative and exercised restore gates remain open.

## Next dependency-ready work

Root reviews/merges the coherent source, then qualifies the existing automatic new main-push run: actual capture, standalone three-file snapshot/ZIP identity, private handoff, prior recovery and whole producer/live outcome. No manual dispatch, retry or eligibility claim follows from source review alone. Later Compare requires a genuine second compatible successful producer and explicit selection.

## Parallel changes and reconciliation

Relay208/R2 is merged with source/protocol/resource review; it is not a current Identity runtime result. Relay152 and Pace13 retain Compare/fleet acceptance. Root owns public source writes, PR192, merge and any authorized provider actions. Existing separate two-file comparison retention, declared external ADR refs, eight-commit Journey canary and unresolved256failure are preserved. All earlier dated source/recovery/comparison/quota proofs remain byte exact.

## Privacy and redaction

Only public IDs, digests, bounded provider facts and source review enter this checkpoint. Original captures, private handoffs, operational JSON, tokens, signed URLs and ancestral archives do not enter public site output. No private conversation or machine path is retained.

## Handoff update protocol

Refresh after actual provider evidence, keeping original capture/source/verified epochs, failure and deleted-artifact lineage distinct. Validate strict a725 formats/negative controls, twelve headings, budgets and links. Containing self revision remains null; known draft PR is linked without claiming its new candidate merged.

## Compaction and supersession

Git and immutable dated records preserve prior phases. ADR not required: routine caller adoption of the existing ordinary-artifact interface and merged owner within the same publisher. No new durable registry, release, deployer, scheduler, source scope or human lifecycle authority is introduced. Parent acceptance remains open.
