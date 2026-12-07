---
audit_id: identity-install-adoption-20261207t184911z
audit_name: identity-install-adoption
strategy: holistic
status: partial
started_at: "2026-12-07T18:33:45Z"
completed_at: "2026-12-07T18:49:11Z"
repository_revision: "d837acae77943019694944f65a53ee92a5884b70"
sidecar: "audits/identity-install-adoption-20261207T184911Z.json"
auditor_version: "2.0.0"
machine_extension_version: "1.0.0"
profiles:
  registry_version: "1.0.0"
  registry_sha256: "58fd660134444c480d16c48c106b1572974fd2243beedfe665962c96fccfe525"
  requested: ["holistic@1.0.0"]
  resolved: ["contract-drift@1.0.0", "feature-opportunity@1.0.0", "implementation-quality@1.0.0"]
---

# Identity install and adoption audit — December 7, 2026

## Executive summary

Identity has a credible engineering baseline and useful authoritative interfaces. The next work is a reliable current-source installation/trial path, then narrowly scoped source/token boundary repairs and real release-backed adoption. This is **partial audit coverage**, not a clean bill of health or a release approval.

Main `d837acae77943019694944f65a53ee92a5884b70` includes merged #170–#175. #70 is closed after actual December6 engineering qualification. Only #98, #116 and #176 are open at the initial provider observation; there are no open Identity PRs then. The published stable tool remains v1.0.0 with a Linux GNU archive, not the current initializer/recovery behavior.

Static inspection identifies a high-priority probable SVG local-resource boundary issue, plus finite/deep JSON and token projection cases that need executable confirmation. The managed environment failed startup during this audit. **No new Rust, Python, renderer, browser, archive, installer, native Mac, dependency scan or diagnostic probe was executed.** New fixes being prepared in parallel remain draft and unexecuted. The December6 receipt remains real, source-bound evidence; its passing results are not redated to this audit.

## Scope

Requested scope is #176's current implementation, consumer experience and deduplicated adoption roadmap. Inferred defaults: holistic stable profiles, standard depth, public read-only source inspection, new report/sidecar output only. Experimental opportunities were not selected.

Inspected: entry documentation; architecture/ownership; the root instructions/continuity; relevant accepted/proposed decisions and pinned policy; source/contracts; CLI and embedded Python; compiler/path/writer/recovery; release helpers/targets; renderer filtering/download verification; dependency manifests/policy; tests and dated engineering receipts. Fresh public EgoLint and Mantle source/configuration were read only as explicit contrasting-consumer evidence. The exact locked SVG dependency's public implementation was inspected.

Not inspected or executed: every possible line/input combination; actual platform minima/signing; new native Mac/Windows execution; live site/download rollback; new release availability; current advisory detail/reachability; fresh dynamic probes and all new helper acceptance. No private repository discovery, raw logs, personal paths, credential material, publication or fleet edits are included.

## Repository context

The consumer owns `.identity/`; Identity owns validation/projection/package contracts; generated state stays generated. Initialization candidates do not adopt or approve source. Realm owns broader acquisition/environments, Holon scaffolding, Aether agent guidance, EgoLint validation integration, Relay execution, and each consumer its local pins/overrides. A thin Identity installer does not transfer these owners.

Accepted ADR-0001/0004/0005/0011/0012/0019 retain their dispositions. Later ADR-0023/0025/0026/0033/0034/0035/0036 remain proposed where recorded; source merge, this report and new implementation do not accept them. At the inspected baseline root `.identity/` is absent. Later owner review and self-source application are separately recorded by the #98 workflow and are not inferred by this audit.

## Methodology and prior evidence

The audit loaded Identity AGENTS.md and CONTINUITY.md, then the exact pinned create-decisions-document2.1.0 source and accepted Hygiene policy1.2.0. No docs/ecosystem/CONTEXT.md or prior audits/ directory exists in the baseline tree. Historical work receipts and dated field reviews were considered; they are not silently converted into earlier AUDIT identifiers or edited.

Governing audit selection: Aether `7abe9b59d3eb98c42a3ce54cf4cfc7b55474e139`, approved auditor2.0.0 plus draft audit-repository1.2.2 and draft repository-audit-data1.0.2/specfile2.0.1. Its exact package-local governing resources, schemas, registry, reference helper and classification guide were read. Holistic1.0.0 resolves the three stable leaf profiles shown above; their registry canonical digest is retained in the sidecar. Draft lifecycle remains draft; source selection does not prove installation/discovery or production EgoLint conformance.

Public provider reads verify exact source, mutable issue/release state and current consumers. Inspection evidence is observed source; runtime consequences remain probable/needs-validation when no execution exists. One authored finding model produces this narrative and the typed sidecar. All findings have explicit home, bounded repair and suggested acceptance; existing closed #70 children are not recreated.

## Overall assessment

The product is suitable for a **bounded, explicitly identified source candidate trial** after the new candidate passes its applicable local checks. It is not yet evidenced as a newly published, generally supported one-shot install across the planned matrix.

The strongest existing proof is [December6 engineering closeout](../docs/work/116/ENGINEERING_CLOSEOUT_2026-12-06.md):119 Rust passes,348 Python passes/two existing skips,424 renderer tests, the original qualified Docker browser9-positive→deliberate failure→restored pass, real Kern downloads, real Linux candidate archive/extracted binary/install/Mantle/recovery. Four standalone process workers are intentionally ignored and invoked by parent proofs. Those results represent qualified source `d0c2805b94c71545202e7bcc681d6d98ac78471e`; the closeout explains tested-product equality at later merge. They do not execute today's new installer or fixes.

Preserve this architecture and evidence. A large refactor or new framework is not justified merely by file size or duplicated validation across independently supported boundaries. Share an isolated subprocess launcher only where it enforces the same actual runtime contract; do not merge public/review, canonical/generated or release/deployment authority.

## Findings summary

| Finding | Severity | Status | One home |
| --- | --- | --- | --- |
| AUDIT-001 — Current onboarding still sends consumers through historical stabilization guidance | low | confirmed | M1 / #176 candidate onboarding |
| AUDIT-002 — Fresh users lack one verified install-and-test route for current source | medium | needs-validation | M1 / #176 candidate onboarding |
| AUDIT-003 — CLI legacy initialization and validation need explicit v0 labeling | low | confirmed | M1 / #176 candidate onboarding |
| AUDIT-004 — Authoritative source JSON admission has finite-number and malformed-input parity gaps | medium | needs-validation | M2 / bounded source hardening |
| AUDIT-005 — Token projections can lose distinct identifiers or emit invalid string literals | medium | needs-validation | M3 / bounded token projection hardening |
| AUDIT-006 — SVG parsing defaults may read source-unbound local image bytes | high | needs-validation | M2 / bounded source hardening |
| AUDIT-007 — Source/subprocess resource bounds are not explicit at the runtime boundary | medium | confirmed | M2 / runtime budgets follow-up |
| AUDIT-008 — Dependency advisory reachability remains unknown | medium | needs-clarification | #98 release dependency review |
| AUDIT-009 — Publication, native compatibility and released consumer upgrades remain separate acceptance | informational | intentional-trade-off | #98 actual release and adoption |
| AUDIT-010 — Compiler preserves explicit planning, generated-state mutation and recovery authority | informational | confirmed | Retain existing controls |
| AUDIT-011 — Public guidance and downloads retain distinct, byte-bound trust boundaries | informational | confirmed | Retain existing controls |
| AUDIT-012 — Real consumers delegate to immutable Identity tools rather than fork brand semantics | informational | confirmed | #98 contrasting-consumer acceptance |

## Severity-grouped findings

No critical finding was established. AUDIT-006 is a high-priority probable risk based on source inspection; it is not an observed exploit or executed regression. Medium/low findings and positive observations follow in stable identifier order so their sidecar references remain easy to compare.

### AUDIT-001: Current onboarding still sends consumers through historical stabilization guidance

documentation-gap; defect; severity **low**; confidence **high**; status **confirmed**; effort small; impact medium; area onboarding.
Source profile: `implementation-quality@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **M1 / #176 candidate onboarding**.

README says #70 retains stabilization and links November14 as the current handoff, although #70 closed after December6 qualification. USAGE and initializer guidance also assign current native/CI work to #70.

Why it matters: Readers cannot distinguish ready engineering from remaining source/release adoption, or find one tested installed-consumer route.

Recommendation: Use the current engineering closeout and this sprint's candidate/Mac guide; preserve historical receipts unchanged.

Suggested validation:

- Run link verification and follow the README from a fresh consumer shell.
- Keep old dated receipts and closed issue history intact.

Evidence: EVIDENCE-1, EVIDENCE-2, EVIDENCE-10. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.

### AUDIT-002: Fresh users lack one verified install-and-test route for current source

future-enhancement; opportunity; severity **medium**; confidence **high**; status **needs-validation**; effort medium; impact high; area installation.
Source profile: `feature-opportunity@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **M1 / #176 candidate onboarding**.

Only v1.0.0 and rc.2 Linux archives are published; repository tree has no consumer installer. Current v1-init/recovery and nullable-guidance behavior require later source. Source and old release both print1.0.0.

Why it matters: A Mac user can accidentally install the historical behavior or confuse a fixture/source checkout with the tool's actual installation.

Recommendation: Provide source-bound candidate installation, exact binary doctor/self-test and copyable Mac steps, while retaining explicit runtimes and native-release limits.

Suggested validation:

- Install under a new user prefix, exercise the exact detached binary and preserve preexisting source.
- Test repeat-install refusal, corrupted payload, runtime failure, rollback and managed uninstall.
- Run the user-native Mac trial separately before claiming macOS qualification.

Evidence: EVIDENCE-7, EVIDENCE-8, EVIDENCE-10, EVIDENCE-14. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.
Missing evidence: Native Mac execution and newly published compatible archives.

### AUDIT-003: CLI legacy initialization and validation need explicit v0 labeling

documentation-gap; defect; severity **low**; confidence **high**; status **confirmed**; effort small; impact medium; area CLI diagnostics.
Source profile: `implementation-quality@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **M1 / #176 candidate onboarding**.

`init` and `validate` help appears generic; both use legacy project/profile v0 while v1 commands use an embedded authoritative validator. A dedicated read-only installed v1 validation entrypoint is absent at the baseline.

Why it matters: A new consumer may invoke the wrong validator or believe v1-init adopted or approved source.

Recommendation: Label the existing v0 commands clearly; expose or document a read-only authoritative v1 validation route and concise runtime diagnosis.

Suggested validation:

- Inspect top-level and subcommand help.
- Reject using v0 validate as v1 proof; preserve v0 compatibility.
- Validate synthetic v1 using the installed binary without invoking generation.

Evidence: EVIDENCE-2, EVIDENCE-7, EVIDENCE-8. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.

### AUDIT-004: Authoritative source JSON admission has finite-number and malformed-input parity gaps

probable-issue; risk; severity **medium**; confidence **high**; status **needs-validation**; effort medium; impact medium; area source validation.
Source profile: `contract-drift@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **M2 / bounded source hardening**.

The source loader uses default Python json.loads, unlike the finite-number guard already used by release bundles. Recursive or excessive-number failures are not normalized to the stable diagnostic envelope. Token description/deprecated types are not checked against the curated schema.

Why it matters: The standalone validator can disagree with Rust parsing or fail to produce machine-readable diagnostics for malformed source.

Recommendation: Reproduce negative controls; reject non-finite JSON and normalize bounded depth/number failures, then align the demonstrated token metadata fields without adding a second canonical schema.

Suggested validation:

- Use NaN, Infinity and overflowing exponent values in a digest-updated synthetic layer.
- Use nested JSON and an excessive integer; require a bounded stable diagnostic result with unchanged inputs.
- Compare numeric description/deprecated metadata with the actual curated schema and test direct standalone plus embedded validation.

Evidence: EVIDENCE-3, EVIDENCE-4, EVIDENCE-5, EVIDENCE-7. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.
Missing evidence: Disposable current-source runtime reproduction.

### AUDIT-005: Token projections can lose distinct identifiers or emit invalid string literals

probable-issue; risk; severity **medium**; confidence **high**; status **needs-validation**; effort medium; impact high; area token projections.
Source profile: `implementation-quality@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **M3 / bounded token projection hardening**.

CSS lowercases path characters and maps punctuation to hyphens without checking collisions; TypeScript token paths are interpolated directly into quoted unions. The source schema permits these token/group names. The generic string fallback in css_token_value also bypasses type-specific CSS serialization; reachability through an accepted non-CSS type/value needs its own contract/probe.

Why it matters: Distinct source tokens can collapse into one CSS custom property or yield invalid declarations while JSON/JS retains another view.

Recommendation: Reject a demonstrated projection collision before writes, or preserve a lossless documented mapping; serialize TypeScript string literals and safely handle CSS string values. Preserve unaffected output bytes.

Suggested validation:

- Add distinct audit.foo and audit-foo numeric tokens; compare complete CSS/JSON outputs and verification.
- Test quote/backslash-bearing names and font families.
- Require unchanged source/output on refusal and existing golden outputs unchanged.

Evidence: EVIDENCE-4, EVIDENCE-5, EVIDENCE-6. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.
Missing evidence: Disposable current-source runtime reproduction. Allowed non-CSS token type/string fallback reachability and expected contract behavior.

### AUDIT-006: SVG parsing defaults may read source-unbound local image bytes

probable-issue; risk; severity **high**; confidence **high**; status **needs-validation**; effort medium; impact high; area SVG source confinement.
Source profile: `implementation-quality@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **M2 / bounded source hardening**.

Both raster projection and quality parsing use usvg default options. Exact locked usvg0.48.1's string resolver reads local files. Identity's lexical resource check only recognizes certain double-quoted URL prefixes and is not an effective parser boundary.

Why it matters: An approved source digest may not bind all bytes influencing raster output, and a machine-local image could be copied into a generated artifact.

Recommendation: Disable local/string resource resolution at every SVG parse boundary; validate direct and nested SVG references semantically and keep any permitted embedded data explicitly bounded.

Suggested validation:

- Reference a controlled external SVG in a synthetic approved master; change only that external file between two fresh roots.
- Prove the source digest cannot yield different output bytes from that external change.
- Cover absolute, relative, single-quoted, whitespace and nested-data references, with no private files or network.

Evidence: EVIDENCE-6, EVIDENCE-18, EVIDENCE-19. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.
Missing evidence: Current compiled artifact reproduction before confirming impact.

### AUDIT-007: Source/subprocess resource bounds are not explicit at the runtime boundary

maintainability-risk; policy-conformance; severity **medium**; confidence **high**; status **confirmed**; effort medium; impact medium; area resource budgets.
Source profile: `implementation-quality@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **M2 / runtime budgets follow-up**.

Source reads and embedded Python output/wait are unbounded in the inspected paths, despite the existing dependency policy's size/depth and subprocess-resource requirements. Release bundling independently has explicit metadata/aggregate byte limits.

Why it matters: A local malformed or unexpectedly large input can consume memory or leave validation waiting without a useful bounded diagnostic.

Recommendation: Add one shared trusted-Python launch boundary with deadline/output limits and documented source byte/depth budgets; preserve isolated execution and terminate/reap the child on failure.

Suggested validation:

- Timeout a controlled test interpreter and exceed bounded stdout/stderr; require nonzero failure and no surviving child.
- Reject just-over-budget inputs without source/generated writes.
- Keep ordinary real consumer inputs below the selected budget and document overrides only if required.

Evidence: EVIDENCE-3, EVIDENCE-7, EVIDENCE-8, EVIDENCE-9. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.

### AUDIT-008: Dependency advisory reachability remains unknown

needs-human-clarification; clarification; severity **medium**; confidence **high**; status **needs-clarification**; effort unknown; impact high; area dependencies and security.
Source profile: `implementation-quality@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **#98 release dependency review**.

The December6 receipt records403 when reading advisory details; this audit's connector rejects that endpoint with400 allowlist. No actual advisory package/range/reachability detail was obtained.

Why it matters: An advisory count cannot establish either exploitability or a clean dependency set.

Recommendation: Acquire authorized lockfile-aware advisory results; identify affected runtime/build/dev paths and patch compatible reachable dependencies, retaining explicit unknowns.

Suggested validation:

- Capture machine-readable Cargo/npm/pnpm advisory results bound to exact lockfiles and database times.
- Document reachable versus test-only/excluded paths and compatible remediation.
- Rerun affected semantic, renderer and license/inventory checks for an actual update.

Evidence: EVIDENCE-9, EVIDENCE-10, EVIDENCE-20. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.
Missing evidence: Authorized advisory details and current lockfile-aware scans.

### AUDIT-009: Publication, native compatibility and released consumer upgrades remain separate acceptance

intentional-trade-off; risk; severity **informational**; confidence **high**; status **intentional-trade-off**; effort large; impact high; area release and adoption.
Source profile: `contract-drift@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **#98 actual release and adoption**.

All eight future target rows are planned. At the inspected baseline root self-source is absent; exact packet review/application belongs to the separate #98 owner workflow. Real EgoLint and Mantle still pin historical v1.0.0 plus additive scripts; a local candidate and unchanged source comparison do not upgrade their pins.

Why it matters: Green source checks or a Mac candidate trial cannot supply a published binary/channel/site/support row.

Recommendation: Keep these gates in #98, reconcile #116 last, and do not recreate closed #70 or rewrite historical releases/approvals.

Suggested validation:

- Capture actual native Mac trial and selected target evidence.
- Select a reviewed version/commit and verify immutable published download/install/site rollback when authorized.
- Upgrade EgoLint and Mantle pins/source/generated state atomically with drift and rollback proofs.

Evidence: EVIDENCE-10, EVIDENCE-14, EVIDENCE-15, EVIDENCE-16, EVIDENCE-17. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.
Missing evidence: Owner packet review, native release evidence and new immutable publication.

### AUDIT-010: Compiler preserves explicit planning, generated-state mutation and recovery authority

positive-observation; positive-observation; severity **informational**; confidence **high**; status **confirmed**; effort small; impact high; area compiler and recovery.
Source profile: `implementation-quality@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **Retain existing controls**.

The compiler separates prepare/render/verify/commit; the local store retains a persistent native lock, complete transaction batch preflight and explicit inspect/recover. December6 executes real controlled interruption and shipping CLI restoration.

Why it matters: This gives future consumers reviewable drift and recovery without making canonical source or stale lock-file contents authoritative.

Recommendation: Retain these interfaces while adding installation/health commands; avoid broad refactors without a demonstrated defect.

Suggested validation:

- Keep existing source-preservation, contention, malformed journal and rollback regression controls.
- Do not label controlled interruption as natural power-loss durability.

Evidence: EVIDENCE-10, EVIDENCE-11. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.

### AUDIT-011: Public guidance and downloads retain distinct, byte-bound trust boundaries

positive-observation; positive-observation; severity **informational**; confidence **high**; status **confirmed**; effort small; impact high; area public artifacts and accessibility.
Source profile: `implementation-quality@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **Retain existing controls**.

Public/review guidance is filtered separately; active public assets need matching approvals/license state. Renderer download validation confines local files and checks source/model/manifest hashes. December6's qualified browser and real Kern downloads preserve original baseline, keyboard, axe and reduced-motion controls.

Why it matters: The product verifies actual usable artifacts instead of assuming a visible link or frontend build is sufficient.

Recommendation: Preserve these controls and retest only affected seams; keep native/publication and qualified host limits visible.

Suggested validation:

- Continue public/private/candidate filtering and download tamper controls.
- Retain pinned original browser/font evidence and human visual review.

Evidence: EVIDENCE-10, EVIDENCE-12, EVIDENCE-13. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.

### AUDIT-012: Real consumers delegate to immutable Identity tools rather than fork brand semantics

positive-observation; positive-observation; severity **informational**; confidence **high**; status **confirmed**; effort small; impact high; area cross-repository ownership.
Source profile: `contract-drift@1.0.0`; evidence label **observed**. History: not compared; no earlier canonical audit exists at the inspected baseline. Home: **#98 contrasting-consumer acceptance**.

Fresh EgoLint and Mantle workflows bind exact released binary and additive script hashes, validate before verifying and compare optional presentation output. Mantle's13 `.identity/` blobs plus supplied Hygiene profile remain identical to retained b08045acc source.

Why it matters: This is a useful adoption/rollback foundation and confirms no automatic fleet configuration inheritance is needed.

Recommendation: Reuse the two contrasting consumers for the next released upgrade; keep Realm acquisition, Holon scaffolding, Aether guidance and EgoLint semantics with their owners.

Suggested validation:

- Preserve consumer overrides and source approvals.
- Change exact pins, source/profile snapshots and generated artifacts together in their owner PRs.

Evidence: EVIDENCE-16, EVIDENCE-17. Dependencies/risks: preserve existing source/approval/release boundaries and existing compatible output bytes.

## Opportunities by area

- Onboarding: one short current install/trial entry, then detailed authoring/adoption/recovery guides. Keep installed consumers independent of development-only Node, pnpm, Task and browser setup.
- Maintainability: preserve extracted compiler/validator/renderer seams and standalone bundling. Centralize only the repeated trusted-Python boundary that needs common process limits.
- Correctness: finite/bounded JSON, exact schema/runtime negatives, and lossless escaped output identifiers before changing broad token semantics.
- UI/artifacts: preserve existing audience filtering, empty-section omission, accessibility/reduced-motion and actual byte-bound download tests. A build or URL alone is weaker evidence.
- Distribution/adoption: acquire exact artifact bytes and runtime requirements before showing supported rows; upgrade EgoLint/Mantle only through owner PRs and atomic rollback.

## Suggested issue backlog and execution journey

[The bounded roadmap](../docs/work/176/ROADMAP.md) assigns every actionable finding. [The adoption checklist](../docs/work/176/ADOPTION_CHECKLIST.md) defines the real-consumer exit, and [unexecuted probes](../docs/work/176/PROBES.md) provide a runnable diagnostic starting point. Candidate issue suggestions in the sidecar are recommendations, not fabricated issue URLs or created-state claims.

Order: M1 candidate installer/health/Mac documentation; M2 source confinement/JSON/runtime bounds, with M3 token projection in parallel; then #98 actual self-source, selected native release and real download/site/consumer upgrade acceptance. Reconcile #116 last. The owner can run a bounded Mac candidate trial before final release. No new release/tag/hosted CI/deployment is initiated here.

## Deferred or out-of-scope observations

All eight new target rows remain planned. Additional distro package channels, native signing, remote Aether skill behavior/stable promotion, the organization /identity/ route, general component libraries, automatic creative approval and broad fleet/policy rollout are separate owner work. Existing selected contract behavior is not a defect simply because a speculative adapter or profile is absent.

The December6 conservative77-package normal/build metadata inventory and source Syft SPDX are useful but do not prove exact linked-binary/legal completeness. The current advisory endpoint was unavailable to this connector; neither known vulnerability absence nor exploitability is established.

## Uncertainties and continuation requirements

1. Execute the preserved probes and new focused tests on the exact integrated candidate; record actual source/binary hashes and preserve expected failures rather than broad green summaries.
2. Obtain authorized current lockfile-aware advisory data and triage actual affected/reachable packages.
3. Obtain the user's actual Mac architecture/runtime/build/installed-binary trial evidence; do not infer minimum OS, Intel/Apple Silicon or translated execution from a label.
4. Apply/review actual self-source through #98's separately recorded owner workflow, then qualify selected release/download/publication and contrasting-consumer rollback.
5. Verify the typed sidecar with the exact pinned Python helper and JSON Schemas once an executor is available.

## Evidence index

Source pointers below are immutable. Current source inspection is distinct from a captured command result. API state is a dated observation, not an immutable lifecycle promise.

- **EVIDENCE-1** (observed; source): [egohygiene/identity/README.md](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/README.md). Current README links the November14 handoff and describes closed #70 as retaining stabilization.
- **EVIDENCE-2** (observed; source): [egohygiene/identity/src/cli.rs](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/src/cli.rs). General init/validate help describes project initialization/validation although those operations use only v0 contracts.
- **EVIDENCE-3** (observed; source): [egohygiene/identity/scripts/identity_validation/common.py](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/scripts/identity_validation/common.py). Authoritative JSON loader uses default json.loads numeric/depth behavior and unbounded source reads.
- **EVIDENCE-4** (observed; source): [egohygiene/identity/scripts/identity_validation/tokens.py](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/scripts/identity_validation/tokens.py). Token metadata is flattened and allowed names checked without description/deprecated value type parity.
- **EVIDENCE-5** (observed; source): [egohygiene/identity/contracts/v1/tokens.schema.json](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/contracts/v1/tokens.schema.json). Curated token schema declares description string and deprecated boolean/string.
- **EVIDENCE-6** (observed; source): [egohygiene/identity/src/brandkit/render.rs](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/src/brandkit/render.rs). CSS identifier normalization is lossy, TypeScript token paths are interpolated without string-literal serialization, SVG options use defaults.
- **EVIDENCE-7** (observed; source): [egohygiene/identity/src/v1_consumer/preflight.rs](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/src/v1_consumer/preflight.rs). Trusted embedded Python is isolated, input-bound and reverified; child wait/output/read have no explicit resource deadline/cap.
- **EVIDENCE-8** (observed; source): [egohygiene/identity/src/v1_initializer.rs](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/src/v1_initializer.rs). Explicit v1 initializer embeds trusted scripts and uses isolated Python with separate candidate destination.
- **EVIDENCE-9** (observed; policy): [egohygiene/identity/docs/DEPENDENCY_POLICY.md](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/docs/DEPENDENCY_POLICY.md). Existing dependency policy requires untrusted input size/depth limits and justified subprocess resource limits.
- **EVIDENCE-10** (observed; source): [egohygiene/identity/docs/work/116/ENGINEERING_CLOSEOUT_2026-12-06.md](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/docs/work/116/ENGINEERING_CLOSEOUT_2026-12-06.md). Dated qualified baseline:119 Rust/348 Python/424 renderer, qualified browser and real Linux candidate/install/recovery evidence with native/publication limits.
- **EVIDENCE-11** (observed; source): [egohygiene/identity/src/compiler/filesystem.rs](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/src/compiler/filesystem.rs). Persistent native writer lock, confined transactions, complete batch preflight and explicit recovery.
- **EVIDENCE-12** (observed; source): [egohygiene/identity/src/brandkit/guidance.rs](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/src/brandkit/guidance.rs). Public and review guidance are separately filtered; candidate/private records are retained only in review.
- **EVIDENCE-13** (observed; source): [egohygiene/identity/renderer/src/download-integrity.js](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/renderer/src/download-integrity.js). Actual download files are confined, hashed, manifest-bound and source/model matched rather than validated by URL alone.
- **EVIDENCE-14** (observed; source): [egohygiene/identity/release/targets.json](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/release/targets.json). All eight future distribution rows remain planned; Python minimum3.11 separate from Rust/build prerequisites.
- **EVIDENCE-15** (observed; source): [egohygiene/identity/docs/work/98/source-assembly/README.md](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/docs/work/98/source-assembly/README.md). Exact root self-source packet needs new explicit layer/descriptor/output review; existing earlier approvals are separate.
- **EVIDENCE-16** (observed; source): [egohygiene/egolint/.github/workflows/identity.yml](https://github.com/egohygiene/egolint/blob/89b5e586d02a522289144a3f02fbf0841314541c/.github/workflows/identity.yml). Real EgoLint consumer pins v1.0.0 plus additive3c2fd314 script hashes and delegates verification without reimplementing brand semantics.
- **EVIDENCE-17** (observed; source): [egohygiene/mantle/.github/workflows/identity.yml](https://github.com/egohygiene/mantle/blob/dc6a6985e0da23cd026fb0b651372fe0e5116dd5/.github/workflows/identity.yml). Real Mantle consumer retains same historical release and additive scripts, with atomic source/pin/output rollback documentation.
- **EVIDENCE-18** (observed; source): [linebender/resvg/crates/usvg/src/parser/image.rs](https://github.com/linebender/resvg/blob/68b14c4c3bccdb60344c777406486b54c36ec1a4/crates/usvg/src/parser/image.rs). Exact locked usvg0.48.1 default string resolver loads local file bytes; custom resolver can forbid this.
- **EVIDENCE-19** (observed; source): [egohygiene/identity/src/quality/mod.rs](https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/src/quality/mod.rs). Lexical SVG external-resource check recognizes only specific double-quoted http/https/file prefixes.
- **EVIDENCE-20** (observed; provider): [egohygiene/identity](https://api.github.com/repos/egohygiene/identity/dependabot/alerts). Current GitHub connector rejected the advisory endpoint with400 INVALID_ARGUMENT because it is outside its allowed endpoint family. This differs from the prior December6 receipt's403; no advisory detail or clean-dependency result was obtained.

## Validation notes

- **Executed in this audit:** connected GitHub reads; JSON parsing; exact baseline/current issue/release/consumer comparisons; report/model reference checks; canonical registry digest and actual Markdown SHA-256 binding in JavaScript. The SHA-256 implementation was checked against the standard abc vector and registry digest against the pinned example.
- **Unavailable:** all new native/Python/renderer/browser/probe execution because the managed environment explicitly failed startup. No local process was started or file system assumed available.
- **Not run:** the exact pinned audit Python reference helper/JSON Schema validator. The JSON sidecar is a source-reviewed candidate until those checks run; JavaScript field/reference/hash checks are narrower.
- **Preserved prior evidence:** December6 actual qualified checks remain tied to their original represented source and limits. The old November30 NOT RUN snapshot is historical, not today's baseline.
- **No actions inferred:** no merge, issue closure, paid/hosted workflow, release, deployment, new source approval, ADR disposition or consumer pin change is supplied by this report.

Decision impact: **ADR not required** for this read-only audit/report and suggestion-only roadmap; consequential repair proposals reference or propose their own decisions. Root continuity is owned by the separately authorized integration workflow; this audit does not refresh it. Existing reports, source approvals, historical releases and tag bytes are unchanged.
