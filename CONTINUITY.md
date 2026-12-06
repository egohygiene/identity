---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/identity
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-06T08:56:46Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Validate the existing release-preparation checkpoint and preserve independent qualification/publication
    boundaries.
  includes:
  - Fixed five-member platform archives, bounded format/CPU inspection and typed source/version/target/selection
    binding.
  - Exact extracted-binary local smoke with separate observed host/process architecture and unchanged source inputs.
  excludes:
  - No platform availability, native qualification, release/tag/version selection or publication.
  - No canonical brand-source adoption, creative/ADR approval or changes to historical release assets.
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - docs/releases/NEXT_RELEASE_MATRIX.md
  - docs/decisions/ADR-0019-immutable-release-contract.md
  - docs/decisions/ADR-0036-evidence-backed-multi-target-releases.md
  - scripts/release_targets.py
  - scripts/package_release.py
  - scripts/qualify_release_archive.py
  - docs/releases/PACKAGE_ARCHIVES.md
work:
  objective: Validate the existing release-preparation checkpoint and preserve independent qualification/publication
    boundaries.
  success_conditions:
  - Package exactly the selected binary, source LICENSE, target license inventory, provided SPDX and runtime guidance
    with normalized archive metadata.
  - Bind tuple, byte inventories and source preservation; refuse altered/link/clobber/nonfinite metadata cases.
  - Smoke the verified extracted binary without rebuilding, while keeping local execution separate from release/download/support
    qualification.
  active_issue:
    provider: github
    id: egohygiene/identity#98
    url: https://github.com/egohygiene/identity/issues/98
  next:
    kind: action
    id: complete-finite-release-qualification
    description: Integrate the reviewed preparation stack in parent order; qualify selected native archives and
      the actual release/self-source gates under existing98/70/116 before publication.
    readiness: ready
    references:
    - https://github.com/egohygiene/identity/pull/174
    - https://github.com/egohygiene/identity/issues/98
    - https://github.com/egohygiene/identity/issues/116
    depends_on: []
state:
  base:
    revision: c971542e66b07f2325f3d3efbccdaaf50b454516
    ref: refs/heads/codex/98-release-targets-20261130
    verified_at: '2026-12-06T08:56:46Z'
  candidate:
    branch: codex/98-release-archives-20261130
    revision: null
    pull_request:
      provider: github
      id: egohygiene/identity#171
      url: https://github.com/egohygiene/identity/pull/171
    handoff_state: review-reference-recorded
  live:
    status: verified
    observed_at: '2026-12-06T08:56:46Z'
    default_branch_revision: a2cba4d853ce93fe24a12a01cfc37cf7d741cf40
    issue_state: open
    pull_request_state: open
    notes: PR171 was open and draft at 2bbbce49e37cc7dbc90ccdac1734ec1c13d7f54c. This normal followup records current
      local validation; its containing revision is not self-pinned. Source integration supplies no release, platform
      support, brand/rights or ADR approval.
  parallel_changes:
  - provider: github
    id: egohygiene/identity#170
    url: https://github.com/egohygiene/identity/pull/170
  - provider: github
    id: egohygiene/identity#172
    url: https://github.com/egohygiene/identity/pull/172
  - provider: github
    id: egohygiene/identity#173
    url: https://github.com/egohygiene/identity/pull/173
  - provider: github
    id: egohygiene/identity#174
    url: https://github.com/egohygiene/identity/pull/174
review:
  status: partial
  reviewed_at: '2026-12-06T08:56:46Z'
  reviewed_by: Codex
  evidence:
  - command: GitHub scoped commit/tree and parent inspection
    outcome: passed
    observed_at: '2026-11-30T06:40:11Z'
    notes: Archive source changes four owned files over target draft170; root continuity is reconciled separately.
      No main, version, tag, release or original source/visual acceptance is changed.
  - command: Independent static archive/qualifier/test review
    outcome: limited
    observed_at: '2026-11-30T06:40:11Z'
    notes: Independent static review cleared exact archive57be5740 after import, metadata, finite JSON, truthful
      ISA observations, Windows test-mock and fixed GZIP-header corrections. Fifteen authored controls remain unexecuted;
      this is not runtime qualification.
  - command: python -m unittest discover -s tests -p test_package_release.py; package_release.py; qualify_release_archive.py
    outcome: not-run
    observed_at: '2026-11-30T06:40:11Z'
    notes: All supplied controls, archive roundtrips, actual selected-binary execution and broader platform checks
      are unexecuted because the managed workspace failed startup.
  - command: python -m unittest discover -s tests -p test_package_release.py -v:16 passed; supplied deep JSON control
      red before fix and green after
    outcome: passed
    observed_at: '2026-12-06T08:56:46Z'
    notes: Current Linux/Python3.12 source validation is distinct from the retained November30 unexecuted snapshots.
      Explicit JSON nesting/byte bounds and finite exponent parsing fix the reproduced archive parser gap; native/support/publication
      and creative facts remain separately qualified.
  environment_limitations:
  - The November30 environment-startup failure is historical; the current working executor ran only the explicitly
    recorded local checks.
  - No new physical-platform support, downloaded-install/upgrade/rollback, hosted release-matrix, release or public
    distribution proof is inferred.
  - Existing source/rights and human/ADR approval remain outside technical preparation; no lifecycle state was promoted.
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

# Identity continuity

## Purpose and precedence

Current user/runtime instructions, scoped guidance, live evidence and canonical owners outrank this checkpoint. Release preparation references accepted ADR-0019 and proposed ADR-0036, whose approval remains null.

## Resume protocol

Read AGENTS, the release-preparation handoff, canonical target/package/bundle contracts and the live170–174 stack. Verify branch/head and remaining issue acceptance before execution.

## Current objective and success conditions

Validate and integrate the finite existing source-preparation stack in parent order while preserving release identity, artifact selection, local qualification and publication as distinct stages.

## State snapshot

The metadata records the current observed parent/head/default branch. The containing candidate revision remains null. A working executor now exists; earlier blocked/unexecuted receipts retain their original clocks and are not rewritten as passing results.

## Completed and material changes

The existing target/archive/inventory/bundle/workflow interfaces retain source/version/target/selection binding. The archive metadata parser now explicitly bounds JSON depth/bytes and rejects overflowing finite-number spellings, rather than relying on interpreter recursion behavior. Historical release assets, versions and project output profiles remain unchanged.

## Validation and review evidence

Only commands listed in current review evidence were executed. The supplied archive rejection case failed on Python3.12 before the fix; corrected controls cover deep JSON, escaped brackets, finite values and nonfinite exponents. Tests and local archive execution cannot supply native support, released availability, publisher authority or creative acceptance.

## Blockers, risks, unknowns, and deferred work

Finish the selected exact-candidate native cohort, real self-source/rights, public kit/download/publisher and contrasting consumer lifecycle gates under98/70/116. Unknown supported OS/libc minima remain unknown. No version/tag, hosted dispatch, release, registry publication or account setting was selected.

## Next dependency-ready work

Continue ordered source integration and the bounded native-candidate qualification package. Preserve actual compile/runtime/host labels and blocked outcomes; reconcile116 only after its owner acceptance is satisfied.

## Parallel changes and reconciliation

The170–174 stack shares one continuity file. Each child retains its own checkpoint and historical receipts while taking its parent's normal followup fixes. Merge parents first and retarget children to main; avoid merging child changes into parent feature branches.

## Privacy and redaction

Public-safe source/check summaries only. Omit private inventories, credentials, raw logs, machine paths and unrelated personal context. Synthetic test fixtures are not private consumer data.

## Handoff update protocol

After actual checks, refresh the time-bounded candidate/provider observations and validation limits. Preserve prior evidence clocks and the proposed ADR status. Merge alone does not establish release or adoption.

## Compaction and supersession

Keep the twelve sections below240 lines and16384UTF-8bytes. Git, canonical contracts and dated receipts retain detailed history; this checkpoint supplies current navigation.
