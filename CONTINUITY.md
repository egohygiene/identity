---
schema_version: "aether.repository-continuity/v1"
repository:
  id: "egohygiene/identity"
  visibility: "public"
  default_branch: "main"
  continuity_path: "CONTINUITY.md"
document:
  status: "active"
  updated_at: "2027-01-01T06:53:32Z"
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: "Rehearse native installation, release archives, rendered downloads and frozen consumer inputs before selecting a successor."
  includes:
    - "Mac source installation and the four primary archive targets."
    - "Pinned browser, registry dependency queries and consumer control pairs."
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
  objective: "Run adoption rehearsals without changing publication state or consumer pins."
  success_conditions:
    - "Check both Mac source revisions, the four native packages and actual downloads at two widths."
    - "Separate candidate evidence, alert review and owner decisions from released acceptance."
  active_issue:
    provider: "github"
    id: "egohygiene/identity#197"
    url: "https://github.com/egohygiene/identity/issues/197"
  next:
    kind: "action"
    id: "review-rehearsals"
    description: "Compare the exact candidate checks with the six audit issues. Keep every unsupported release claim deferred."
    readiness: "ready"
    references:
      - "https://github.com/egohygiene/identity/issues/197"
      - "https://github.com/egohygiene/identity/issues/198"
      - "https://github.com/egohygiene/identity/issues/199"
      - "https://github.com/egohygiene/identity/issues/200"
      - "https://github.com/egohygiene/identity/issues/201"
      - "https://github.com/egohygiene/identity/issues/202"
    depends_on: []
state:
  base:
    revision: "30699216aa29c14d5b5867f57535b3f8af6a7975"
    ref: "refs/heads/main"
    verified_at: "2027-01-01T06:47:44Z"
  candidate:
    branch: "codex/identity-adoption-rehearsals"
    revision: null
    pull_request:
      provider: "github"
      id: "egohygiene/identity#204"
      url: "https://github.com/egohygiene/identity/pull/204"
    handoff_state: "review-reference-recorded"
  live:
    status: "verified"
    observed_at: "2027-01-01T06:53:32Z"
    default_branch_revision: "30699216aa29c14d5b5867f57535b3f8af6a7975"
    issue_state: "open"
    pull_request_state: "open"
    notes: "PR #204 at 838cc33 exposed offline and host checks. Recheck the containing revision before trusting any result."
  parallel_changes: []
review:
  status: "partial"
  reviewed_at: "2027-01-01T06:53:32Z"
  reviewed_by: "Codex"
  evidence:
    - {"command":"Compare the #203 head and main Git tree objects","outcome":"passed","observed_at":"2027-01-01T06:47:44Z","notes":"Both match e1f7567c03a979780a90951565a68aa503b65391."}
    - {"command":"Inspect the GitHub push runs for 3069921","outcome":"passed","observed_at":"2027-01-01T06:47:44Z","notes":"Seven jobs passed across four workflows. Four tag-only jobs skipped."}
    - {"command":"Inspect the first PR #204 adoption run at 838cc33","outcome":"limited","observed_at":"2027-01-01T06:53:32Z","notes":"The Apple Silicon lifecycle, browser, 210 package queries and both consumer pairs passed. Offline package metadata needed cargo fetch. Intel Darwin omitted a host observation."}
  environment_limitations:
    - "The local executor was unavailable. GitHub-hosted checks provide host-specific observations."
    - "Public package queries cannot confirm the private repository alert state."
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

Run adoption rehearsals without changing publication state or consumer pins.
Keep exact source, executable, archive and response hashes separate.

## State snapshot

At 2027-01-01T06:47:44Z main was `30699216aa29c14d5b5867f57535b3f8af6a7975`.
[PR #203](https://github.com/egohygiene/identity/pull/203) merged with the same tree as its tested head.
The six follow-up issues were open. [PR #204](https://github.com/egohygiene/identity/pull/204) opened for these checks.

## Completed and material changes

The [rehearsal workflow](.github/workflows/adoption-rehearsal.yml) exercises
the Mac source pilot, local packages, public locks and disposable copies of
two consumer pairs. The [browser probe](dev/browser/public-kit.mjs) runs
against the checked-in native kit and complete-kit fixtures. Neither path
selects a new release, changes consumer pins or deploys a public site.

## Validation and review evidence

The [main release gates](https://github.com/egohygiene/identity/actions/runs/53101941904)
and three other workflows passed on the merged source.
The [first adoption run](https://github.com/egohygiene/identity/actions/runs/53102847847)
demonstrated the Apple Silicon prefix lifecycle, public lock queries and both
consumer controls. It also exposed incomplete offline metadata and a missing
Intel host observation. The follow-up fetches the complete locked graph and
checks Intel vendor and CPU type if Darwin lacks the ARM key. Recheck those
jobs on the containing revision.
Follow [the rehearsal instructions](docs/work/176/REHEARSALS.md)
for exact commands, evidence locations and stop conditions. Record the
tested candidate in each issue before closing it.

## Blockers, risks, unknowns, and deferred work

Check the current GitHub alerts privately. Local packaging uses no release
selection. Require a separately approved tag, public artifact, deployment
and recovery window before claiming any of those outcomes.

## Next dependency-ready work

Compare the exact candidate checks with the six audit issues. Keep every unsupported release claim deferred.
Start at [#197](https://github.com/egohygiene/identity/issues/197) and the
[roadmap](docs/work/176/ROADMAP.md).

## Parallel changes and reconciliation

Reconfirm the current default branch and pull request head. Reconcile the
individual host results before changing [#200](https://github.com/egohygiene/identity/issues/200).
Keep the verified old pin and output pair available in both consumers.

## Privacy and redaction

Record public source identifiers and scoped results only. Keep credentials,
private paths, local logs and personal details outside this repository.

## Handoff update protocol

After the next bounded change, refresh the live observation and checks.
Validate the schema, links, twelve sections, privacy, budgets and actual diff.

## Compaction and supersession

Replace this checkpoint at the next handoff. The linked roadmap, issues and
Git history retain details. Reference ADR-0011 and ADR-0019 for existing host and packaging boundaries.
