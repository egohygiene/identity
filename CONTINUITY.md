---
schema_version: "aether.repository-continuity/v1"
repository:
  id: "egohygiene/identity"
  visibility: "public"
  default_branch: "main"
  continuity_path: "CONTINUITY.md"
document:
  status: "active"
  updated_at: "2026-11-30T06:56:57Z"
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: "Prepare a closed artifact manifest, checksums and conservative compatibility output for the selected target bundle."
  includes:
    - "Exact primary target/file/source/version/selection binding and generated manifest, matrix and checksum inventory."
    - "Preparation versus publication export separation, including four matching passed local-archive smoke records before publisher argv."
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
    - "docs/releases/NEXT_RELEASE_MATRIX.md"
    - "docs/decisions/ADR-0019-immutable-release-contract.md"
    - "docs/decisions/ADR-0036-evidence-backed-multi-target-releases.md"
    - "scripts/package_release.py"
    - "scripts/release_inventory.py"
    - "scripts/release_bundle.py"
    - "release/artifact-manifest.schema.json"
    - "docs/releases/BUNDLES.md"
work:
  objective: "Prepare a closed artifact manifest, checksums and conservative compatibility output for the selected target bundle."
  success_conditions:
    - "Reject missing, extra, duplicate, mixed or altered target/source/selection/payload inputs."
    - "Preserve original compressed archives while verifying members and source-owned license/runtime guidance."
    - "Generate exact manifest/matrix/checksums without self-hash cycles; candidates and incomplete smoke evidence cannot export publication argv."
  active_issue:
    provider: "github"
    id: "egohygiene/identity#98"
    url: "https://github.com/egohygiene/identity/issues/98"
  next:
    kind: "action"
    id: "execute-closed-bundle-checks"
    description: "On a working executor run supplied bundle/schema/CLI controls, actual archive integration and publication-blocking negatives before merge or release qualification."
    readiness: "blocked"
    references:
      - "https://github.com/egohygiene/identity/issues/98"
      - "https://github.com/egohygiene/identity/pull/172"
    depends_on:
      - "working-execution-environment"
state:
  base:
    revision: "eb2263ef523fa38129e5f9e691440c88f5e49585"
    ref: "refs/heads/codex/98-target-license-inventory-20261130"
    verified_at: "2026-11-30T06:56:57Z"
  candidate:
    branch: "codex/98-release-bundle-20261130"
    revision: null
    pull_request: null
    handoff_state: "in-progress"
  live:
    status: "verified"
    observed_at: "2026-11-30T06:56:57Z"
    default_branch_revision: "a2cba4d853ce93fe24a12a01cfc37cf7d741cf40"
    issue_state: "open"
    pull_request_state: "not-applicable"
    notes: "Prior five merges and three child issue closures are complete; Identity70/98/116 remain open. Target170, archive171 and inventory172 are draft. This bundle child follows exacteb2263; new executable checks remain blocked after workspace startup failure."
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
review:
  status: "partial"
  reviewed_at: "2026-11-30T06:56:57Z"
  reviewed_by: "Codex"
  evidence:
    -
      command: "GitHub exact scoped tree/blob/parent inspection"
      outcome: "passed"
      observed_at: "2026-11-30T06:56:57Z"
      notes: "Four bundle helper/schema/test/document files over inventoryeb2263; other parent paths and modes retained."
    -
      command: "Independent static bundle/schema/consumer review and JavaScript scalar/reference inspection"
      outcome: "limited"
      observed_at: "2026-11-30T06:56:57Z"
      notes: "Empty-present smoke, embedded inventory policy, junction and schema-shape gaps were corrected. Nineteen supplied controls, 16 local schema references and scoped field checks do not establish Python or schema-engine behavior."
    -
      command: "python -m unittest discover -s tests -p test_release_bundle.py; actual bundle/schema/CLI integration"
      outcome: "not-run"
      observed_at: "2026-11-30T06:56:57Z"
      notes: "No Python, candidate/release bundle execution, schema engine, archive integration, native or publication checks ran; managed execution failed startup."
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

User/runtime and scoped instructions, live evidence and canonical source outrank this snapshot. Bundle metadata grants no publication or support approval.

## Resume protocol

Read AGENTS, BUNDLES.md, the archive/inventory APIs and ADR-0019/proposed ADR-0036. Verify actual parent/branch/issue state and honor all unexecuted checks.

## Current objective and success conditions

Prepare a closed artifact manifest, checksums and conservative compatibility output for the selected target bundle.

## State snapshot

Base is inventory draft172 at eb2263ef523fa38129e5f9e691440c88f5e49585. Candidate branch is codex/98-release-bundle-20261130, with null containing revision/pre-PR reference. Main remains a2cba4d; #70/#98/#116 stay open.

## Completed and material changes

scripts/release_bundle.py owns the exact target payload, manifest, compatibility table, SHA256SUMS and verified NUL asset list. It preserves original compressed bytes, consumes archive/inventory contracts, and separates optional preparation smoke from mandatory passing four-target smoke before publication argv. The distinct schema and test source accompany it.

## Validation and review evidence

Available checks are GitHub scope/blob inspection, independent source review and JavaScript JSON/reference/scalar checks. Nineteen authored tests, Python imports/CLI, full schema conformance and archive/bundle integration remain not-run. No actual availability or support is inferred.

## Blockers, risks, unknowns, and deferred work

The execution environment failed startup. This is not ready for merge. Matching host/local-archive smoke does not itself qualify broad native support, minimum OS/libc, actual published downloads or upgrade/rollback. Physical-hardware attestation is not a newly invented support gate. Actual source/release/consumer acceptance remains under existing owners.

## Next dependency-ready work

Execute bundle tests and real source-candidate archive integration on a working executor; fix demonstrated failures and check complete workflow boundaries. Then reconcile the final source/native/release acceptance under #70/#98 and #116 last.

## Parallel changes and reconciliation

This follows drafts170/171/172. The workflow checkpoint consumes frozen selection and exact publisher argv; root owns the stack and continuity reconciliation. Unknown platform/publication evidence stays explicit.

## Privacy and redaction

Public source bindings, hashes and normalized metadata only. No credentials, private Cargo IDs/paths, environment values, personal context or private transcripts are retained.

## Handoff update protocol

Refresh after actual checks and immediately before PR handoff; keep exact parent, twelve headings and budgets. Reference ADR-0019/proposed ADR-0036 without lifecycle promotion. Available structural inspection is not official EgoLint or full executable conformance.

## Compaction and supersession

Git and canonical records retain history. Replace stale current state and preserve the distinction between source preparation, static review and execution.
