---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/identity
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-09T08:31:00.185290+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Recover the exact deployed predecessor after provider artifacts disappeared on rerun, and preserve
    stale-response evidence while using the existing finite live-verification deadline.
  includes:
  - 'One exact reviewed native point: run 48257465223/1,source 8ba5,manifest a488 and original 5fac native inputs.'
  - Preserved original epoch/native proof, actual successful-Deploy lineage, fixed-artifact HTTP404 and full 85/Brand Kit 40
    byte checks.
  - Thirty-six finite five-second live passes within existing 180 seconds, with first failure retained separately.
  excludes:
  - New local source qualification only; no hosted acceptance of this repair yet. Failed seed attempts remain
    ineligible for Compare/fleet baselines.
  - Original historical69bootstrap, ordinary later handoffs, stable v1.0.0 release, canonical assets and human
    ADR dispositions remain unchanged.
  - Actual restore, native platform/release acceptance and wider parent milestones remain open. Existing unrelated
    formatter/browser CI gaps are separately diagnosed.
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
work:
  objective: Unblock the existing publisher with exact reviewed predecessor recovery, preserve original failure
    evidence and obtain a fresh wholly successful manual seed.
  success_conditions:
  - Only the exact reviewed deleted point is admitted; original native inputs/epoch, source lineage, release
    and all 85site/40BrandKit checks remain mandatory.
  - Original bootstrap, ordinary artifact expiry/source guards, all 13owner references and single publisher remain
    exact.
  - Fresh actual publication and whole producer success are established separately before baseline selection;
    no failed snapshot is promoted.
  active_issue:
    provider: github
    id: egohygiene/identity#98
    url: https://github.com/egohygiene/identity/issues/98
  next:
    kind: action
    id: publish-reviewed-refresh-and-new-seed
    description: Root reviews and merges this source, qualifies automatic publication, then starts a NEW manual
      seed dispatch. Preserve both failed attempts; do not rerun or select their artifacts.
    readiness: ready
    references:
    - https://github.com/egohygiene/identity/issues/98
    - https://github.com/egohygiene/relay/issues/152
    depends_on: []
state:
  base:
    revision: 8ba5f5a791c901ebb5e5996a7c2e85d34fd3b8cd
    ref: refs/heads/main
    verified_at: '2026-12-09T08:31:00.185290+00:00'
  candidate:
    branch: feat/98-reviewed-prior-refresh-20261209
    revision: null
    pull_request: null
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-09T08:31:00.185290+00:00'
    default_branch_revision: 8ba5f5a791c901ebb5e5996a7c2e85d34fd3b8cd
    issue_state: open
    pull_request_state: not-applicable
    notes: Actual main 8ba remains current. PR 188 merged; first publisher succeeded. Seed 48257465223/1 deployed
      then failed on one stale dashboard; attempt2 lost original provider artifacts and failed before deployment.
      No new provider write by this source slice.
  parallel_changes:
  - provider: github
    id: egohygiene/identity#98
    url: https://github.com/egohygiene/identity/issues/98
  - provider: github
    id: egohygiene/relay#146
    url: https://github.com/egohygiene/relay/issues/146
  - provider: github
    id: egohygiene/relay#150
    url: https://github.com/egohygiene/relay/issues/150
  - provider: github
    id: egohygiene/relay#151
    url: https://github.com/egohygiene/relay/issues/151
review:
  status: partial
  reviewed_at: '2026-12-09T08:31:00.185290+00:00'
  reviewed_by: Codex
  evidence:
  - command: Actual first publisher and canonical browser journey
    outcome: passed
    observed_at: '2026-12-09T07:57:04Z'
    notes: "Run48255990095/1 succeeded at8ba/736. Native current85/prior62 bytes and all normal-TLS hashes qualified;\
      \ separately observed real org\u2192Identity\u2192Work\u2192org journey kept context and five exact head\
      \ assets."
  - command: Preserved failed manual seed and missing artifacts on rerun
    outcome: failed
    observed_at: '2026-12-09T08:15:39Z'
    notes: Attempt1 passed 84/85 with old dashboard hash, then all 85 were independently exact at 08:15. Attempt2
      failed before deployment because original objects now HTTP404; old metadata had January 8 expiry. Both producer
      attempts remain ineligible.
  - command: Frozen reviewed refresh and finite poll source checks
    outcome: passed
    observed_at: '2026-12-09T08:31:00.185290+00:00'
    notes: Functional c914+25dca:47 tests pass; original functions/classes outside capture-prior/verify-live are
      exact AST. Workflow, original 69 bootstrap and protected sources unchanged. Three native input hashes equal
      actual 5fac verbatim.
  - command: Exact 44ac native replay over retained actual85bytes
    outcome: passed
    observed_at: '2026-12-09T08:24:39.316302+00:00'
    notes: Original native receipt reproduces at 1796803627/site f1e18 with 85 files/Brand Kit 40; four clock/source/payload/manifest
      negatives leave zero committed outputs. Provider404/HTTPS IO is explicitly mocked here; earlier actual
      TLS proof is separate.
  - command: Finite live-verification fake-clock regressions
    outcome: passed
    observed_at: '2026-12-09T08:31:00.185290+00:00'
    notes: Stale dashboard passes at 35 seconds/eighth pass with full inventory; persistent manifest stops 36 passes/175 seconds;
      network time consumes same 180-second deadline. First failure remains separate; all source/hash/TLS guards
      unchanged.
  - command: Strict continuity formats, budgets and links
    outcome: passed
    observed_at: '2026-12-09T08:31:00.185290+00:00'
    notes: Pinned a725 schema, actual date-time/URI formats, three real negative controls, twelve headings and
      budgets required before handoff.
  - command: Fresh actual publisher and wholly successful new manual seed
    outcome: not-run
    observed_at: '2026-12-09T08:31:00.185290+00:00'
    notes: Root owns all provider operations after source review. Use a new run, preserve unavailable original
      IDs and failed-producer quarantine; later real compatible Compare and restore remain separate.
  environment_limitations:
  - New local source qualification only; no hosted acceptance of this repair yet. Failed seed attempts remain
    ineligible for Compare/fleet baselines.
  - Original historical69bootstrap, ordinary later handoffs, stable v1.0.0 release, canonical assets and human
    ADR dispositions remain unchanged.
  - Actual restore, native platform/release acceptance and wider parent milestones remain open. Existing unrelated
    formatter/browser CI gaps are separately diagnosed.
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

# Identity reviewed predecessor refresh

## Purpose and precedence

User/runtime, scoped instructions, actual provider/source facts and canonical owners outrank this handoff. Accepted ADR-0017/0019 and proposed ADR-0022 retain their boundaries and human states.

## Resume protocol

Read the helper, publisher, current guides and reviewed native-input README. Verify mutable main and the source review before merge: matching main changes automatically publish. Use a new manual dispatch after publication; avoid rerunning the failed producer.

## Current objective and success conditions

Recover exactly the actually deployed site using reviewed original native inputs after its provider ZIP disappeared, then establish a wholly successful fresh seed. Preserve source clocks, private/public separation and baseline eligibility.

## State snapshot

Main `8ba5f5a791c901ebb5e5996a7c2e85d34fd3b8cd` is verified. First actual publisher `48255990095/1` succeeded. Seed `48257465223/1` deployed but failed one stale dashboard hash; attempt2 failed before deployment after original artifacts disappeared. Functional source `25dca412a10fc57b85fc14cf8573d0209613145c` is locally qualified. Containing revision and PR remain null.

## Completed and material changes

Exact reviewed input hashes admit only run 48257465223/1,source 8ba/a488 with successful Deploy and exact artifact 16260649496 HTTP404. Original baseline/binding/native receipt are verbatim 5fac bytes. Original verified epoch 1796803627, immutable ancestry/source epoch, release binding, native 85-file inventory and Brand Kit 40guard remain mandatory. The receipt labels deleted origin/no current ZIP download; no ID or eligible snapshot is minted. Original69bootstrap and ordinary later handoffs remain unchanged.

The separate poll change uses 36 finite five-second passes within the same 180-second absolute budget. Every pass still admits the expected manifest before the full inventory; first failure rows/digests/timestamp survive later success. It adds no freshness, hash, source, TLS or control-file exception.

## Validation and review evidence

The [dated review](docs/evidence/identity-prior-refresh-2026-12-09.json) preserves 47 focused tests, exact workflow/protected-byte/AST checks and verbatim native inputs. Exact 44ac native replay with actual retained 85 bytes reproduces the original native receipt, site f1e18 and Brand Kit 40. Four negative IO/clock/source cases commit no recovery output. This local replay explicitly mocks IO; actual 08:15 TLS 85-file proof and original failed provider outcomes remain separately dated.

The [reviewed record](publication/recovery/prior-native-48257465223-1/README.md) explains provider404 versus prior January8expiration and keeps the failed seed's original selection candidate ineligible. Poll fake-clock tests retain stale digest evidence, eventual exact acceptance and unchanged absolute bounds. No full test suite or unrelated CI repair is claimed.

## Blockers, risks, unknowns, and deferred work

Fresh actual publication and new manual seed are pending. Root must preserve whole-producer eligibility; successful Deploy alone permits site recovery, not Compare baseline admission. Source-reviewed refresh applies only to the exact current point; later missing objects require another explicit review. The broader source/native-release/platform/creative/restore gates and inherited formatter/browser CI gaps remain open.

## Next dependency-ready work

Root reviews this frozen source and triggers only the existing publisher through merge. Qualify its retained prior 85/native proof and all current live bytes, then create a NEW current-main seed dispatch with empty baseline/review selection. Select its actual six-string baseline only after its entire attempt succeeds. A later genuine snapshot supplies real Compare.

## Parallel changes and reconciliation

Identity #98 owns this operational refresh. Relay #152 owns seed/Compare eligibility; the Compare agent supplied separate finite-poll commit f8abd. Peer and child independently clear functional/native records while root owns pushes, PRs, merges, dispatch and deployment. Existing dated F/recovery/comparison proofs retain exact bytes and clocks.

## Privacy and redaction

Only public source IDs, digests and bounded provider facts enter documentation. Operational native inputs stay outside public site output; raw captures, original ZIPs, ancestral archives, tokens and signed URLs do not enter the public payload. No private conversation or local path is retained.

## Handoff update protocol

Refresh after actual new evidence, preserving original source/provider clocks and failed outcomes. Distinguish actual remote bytes from local mocked-IO replay. Validate strict formats/negative controls, twelve headings, budgets and local links; containing self revision stays null.

## Compaction and supersession

Git and dated records preserve earlier phases. ADR not required: exact source-reviewed operational recovery plus finite scheduling inside the existing native consumer/publisher contract; no new schema, durable owner, release, approval or lifecycle authority. Neither failed seed nor merged source closes broader parent acceptance.
