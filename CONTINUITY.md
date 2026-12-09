---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/identity
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-09T09:19:20.415932+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Observe only safe core-quota facts after a failed source capture so cooldown decisions use actual
    same-run data without changing admission or failed-producer eligibility.
  includes:
  - One failure-only, noncancelled existing-publisher step invokes an isolated stdlib helper.
  - At most two fixed-origin quota requests with ordinary TLS, no redirects/retry and a ten-second request deadline
    plus bounded cleanup.
  - Only closed bucket/state and validated core integers/UTC are printed; all 13 owner roles/native 47 guards
    and historical inputs remain exact.
  excludes:
  - Source-only quota diagnostic. No actual bucket/reset observation has run; positive remaining does not establish
    source admission or secondary-limit clearance.
  - Current controlled a767 capture reported rate_limited, but scope/reset remain unknown; earlier generic failures
    stay unclassified. No successful new artifact or deployment is inferred.
  - The diagnostic preserves failed capture/job status and produces no artifact, snapshot or public site data.
    Wider baseline/native-release/restore and inherited CI gaps remain open.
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
work:
  objective: Add one failure-only bounded quota observation, then let the existing new-ID publisher produce
    either actual success or safe same-run core/reset facts without retries or admission changes.
  success_conditions:
  - No quota traffic unless existing public_sources failed and job is not cancelled; at most one anonymous and
    one validated-token request.
  - Only validated builtin core integers/UTC or generic unavailable cross the closed projection; raw data and
    child stdout/stderr never escape.
  - Removing one step restores entire a767 workflow; all 13 owner roles/current 47 guard sources and historical
    recovery inputs retain exact bytes.
  - Actual whole-producer success remains mandatory for seed/Compare eligibility; quota availability alone authorizes
    nothing.
  active_issue:
    provider: github
    id: egohygiene/identity#98
    url: https://github.com/egohygiene/identity/issues/98
  next:
    kind: action
    id: observe-failure-only-quota-in-new-publisher
    description: 'Root reviews and merges this source. Observe the automatic new-ID publisher: if capture fails,
      read only validated same-run bucket/reset facts; if it succeeds, the probe stays skipped. No extra dispatch
      or retry is inferred.'
    readiness: ready
    references:
    - https://github.com/egohygiene/identity/issues/98
    depends_on: []
state:
  base:
    revision: a76769ada5694acd2afbfa448faa7594bd83995f
    ref: refs/heads/main
    verified_at: '2026-12-09T08:55:12Z'
  candidate:
    branch: feat/98-failure-quota-probe-20261209
    revision: null
    pull_request: null
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-09T08:56:13.3169565Z'
    default_branch_revision: a76769ada5694acd2afbfa448faa7594bd83995f
    issue_state: open
    pull_request_state: not-applicable
    notes: Last controlled publisher 48265488688/1 at actual a767 passed recovery then failed source capture
      with safe rate_limited. No artifacts/deployment. Bucket/reset unknown; published point remains old 8ba/a488
      and failed seeds remain ineligible.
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
  reviewed_at: '2026-12-09T09:19:20.415932+00:00'
  reviewed_by: Codex
  evidence:
  - command: Actual first publisher and canonical browser journey
    outcome: passed
    observed_at: '2026-12-09T07:57:04Z'
    notes: "Run48255990095/1 succeeded at8ba/736. Native current85/prior62 bytes and all normal-TLS hashes qualified;\
      \ separately observed real org\u2192Identity\u2192Work\u2192org journey kept context and five exact head\
      \ assets."
  - command: Actual current closed source-capture category
    outcome: failed
    observed_at: '2026-12-09T08:56:13.3169565Z'
    notes: 'Controlled 48265488688/1 a767/1bc: recovery step succeeded, capture printed only safe rate_limited,
      deployment skipped and artifacts absent. This classifies no earlier generic failure and identifies no
      bucket or reset.'
  - command: Frozen reviewed refresh and finite poll source checks
    outcome: passed
    observed_at: '2026-12-09T08:31:00.185290+00:00'
    notes: Functional c914+25dca:47 tests pass; original functions/classes outside capture-prior/verify-live
      are exact AST. Workflow, original 69 bootstrap and protected sources unchanged. Three native input hashes
      equal actual 5fac verbatim.
  - command: Exact 44ac native replay over retained actual85bytes
    outcome: passed
    observed_at: '2026-12-09T08:24:39.316302+00:00'
    notes: Original native receipt reproduces at 1796803627/site f1e18 with 85 files/Brand Kit 40; four clock/source/payload/manifest
      negatives leave zero committed outputs. Provider404/HTTPS IO is explicitly mocked here; earlier actual
      TLS proof is separate.
  - command: Finite live-verification fake-clock regressions
    outcome: passed
    observed_at: '2026-12-09T08:31:00.185290+00:00'
    notes: Stale dashboard passes at 35 seconds/eighth pass with full inventory; persistent manifest stops 36
      passes/175 seconds; network time consumes same 180-second deadline. First failure remains separate; all
      source/hash/TLS guards unchanged.
  - command: Strict continuity formats, budgets and links
    outcome: passed
    observed_at: '2026-12-09T08:31:00.185290+00:00'
    notes: Pinned a725 schema, actual date-time/URI formats, three real negative controls, twelve headings and
      budgets required before handoff.
  - command: Failure-only quota boundary and source preservation checks
    outcome: passed
    observed_at: '2026-12-09T09:19:20.415932+00:00'
    notes: Functional 81ef:13 isolated quota controls and 47 existing guards pass without real network. Exact
      seven-line step removal restores a767 workflow;13 owner roles/native scripts/legacy inputs unchanged.
      Ten-second worker deadline+0.2-second cleanup, file-descriptor silence and bounded closed projection validated.
  environment_limitations:
  - Source-only quota diagnostic. No actual bucket/reset observation has run; positive remaining does not establish
    source admission or secondary-limit clearance.
  - Current controlled a767 capture reported rate_limited, but scope/reset remain unknown; earlier generic failures
    stay unclassified. No successful new artifact or deployment is inferred.
  - The diagnostic preserves failed capture/job status and produces no artifact, snapshot or public site data.
    Wider baseline/native-release/restore and inherited CI gaps remain open.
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

# Identity failure-only core quota diagnostic

## Purpose and precedence

User/runtime, scoped instructions, actual provider/source facts and canonical owners outrank this handoff. Accepted ADR-0017/0019 and proposed ADR-0022 retain their boundaries and human states.

## Resume protocol

Read the quota helper, publisher and current source proof. Verify main and source review before merge; matching workflow changes automatically publish. No extra dispatch, retry or source-admission workaround is authorized by quota observations.

## Current objective and success conditions

Observe safe actual core quotas after an existing capture failure, retaining the failed job and every native source/recovery/eligibility guard. No token, header, body, raw exception or other resource enters logs or artifacts.

## State snapshot

Actual main `a76769ada5694acd2afbfa448faa7594bd83995f` produced controlled run `48265488688/1`: reviewed recovery passed, capture returned safe `rate_limited`, deployment skipped and no artifacts retained. Endpoint/quota scope/reset remain unknown; earlier generic failures stay unclassified. Functional source `81ef1571574a364256e608605e4aa4d6c35df101` adds the failure-only probe; containing revision/PR remain null.

## Completed and material changes

A single noncancelled source-failure step invokes `python3 -I scripts/identity_github_quota_probe.py` with the existing step-scoped job token. It requests only fixed `/rate_limit`, once anonymously and at most once with a validated token, no redirects/retry, ordinary TLS and no-cache headers. Each child request stops at ten seconds plus bounded 0.2-second cleanup; reads never exceed 64 KiB and cap-reaching data refuses. Child file descriptors 1/2 are silenced immediately; only 512 bytes of closed projected data can return.

Output contains only anonymous/authenticated bucket, closed state and validated builtin core.limit/remaining/reset with UTC conversion, or generic unavailable. Positive remaining is only core observation, not source admission, permission or secondary-limit clearance. Source-capture/job failure persists; no source bundle, snapshot, artifact or public bytes are produced. All 13 current 1bc roles, native 47 guard scripts and original 69/8ba/a488 native inputs/epochs/profiles remain exact.

## Validation and review evidence

The [quota source proof](docs/evidence/identity-failure-quota-probe-2026-12-09.json) records13 isolated boundary tests and 47 existing guards. Fixed origin, ordinary TLS/no redirects, anonymous no-token headers, malformed token/numeric/JSON/size/error refusal, two buckets, worker hard deadline/closed pipe and actual print/os.write/rawexception suppression pass without network. Guarded cleanup cannot render secrets. Removing the seven-line step restores the entire preceding workflow. Historical source/native proofs remain separately dated and unchanged.

## Blockers, risks, unknowns, and deferred work

Actual same-run quota metrics remain pending. Core remaining/reset observations do not prove source admission or identify secondary limits, and cannot reclassify earlier generic failures. A failed producer never becomes an eligible seed. Actual whole-producer, compatible Compare/fleet, native release/platform/creative and restore gates remain separate; inherited CI gaps are unchanged.

## Next dependency-ready work

Root reviews this source and observes one automatic new-ID publisher. The probe stays skipped on success/cancellation; after actual capture failure it may report only validated bucket/reset facts or unavailable. Any timing/next-run decision belongs to root after those facts; no retry or bypass occurs in this helper. Baseline selection still requires a wholly successful producer.

## Parallel changes and reconciliation

Identity #98 owns this failure-only operational probe. Relay PR 206 remains the exact current owner; no new owner selection is introduced. Relay #152 owns seed/Compare eligibility; the Compare agent supplied separate finite-poll commit f8abd. Peer and child independently clear functional/native records while root owns pushes, PRs, merges, dispatch and deployment. Existing dated F/recovery/comparison proofs retain exact bytes and clocks.

## Privacy and redaction

Only public source IDs, digests and bounded provider facts enter documentation. Operational native inputs stay outside public site output; raw captures, original ZIPs, ancestral archives, tokens and signed URLs do not enter the public payload. No private conversation or local path is retained.

## Handoff update protocol

Refresh after actual new evidence, preserving original source/provider clocks and failed outcomes. Distinguish actual remote bytes from local mocked-IO replay. Validate strict formats/negative controls, twelve headings, budgets and local links; containing self revision stays null.

## Compaction and supersession

Git and dated records preserve earlier phases. ADR not required: bounded failure-only operational quota observation inside the existing publisher; no new schema, durable owner, release, approval or lifecycle authority. Neither failed seed nor merged source closes broader parent acceptance.
