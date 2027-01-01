# Identity polish and adoption roadmap

## January 1, 2027 audit

**Ready for a source trial.** Start with the [pinned quickstart](../../consumers/SOURCE_QUICKSTART.md).
For a stable download the only published choice remains
[v1.0.0](https://github.com/egohygiene/identity/releases/tag/v1.0.0), which predates the installed doctor and
self-test. The next release, public site restoration and released consumer
upgrade each need their own evidence.

[#116](https://github.com/egohygiene/identity/issues/116) coordinates the work. [#98](https://github.com/egohygiene/identity/issues/98) owns actual Brand Kit acceptance.
[#176](https://github.com/egohygiene/identity/issues/176) is the audit. The [original findings](../../../audits/identity-install-adoption-20261207T184911Z.md)
remain the baseline. Use the following six issues for unfinished work.
The December sections below are historical.

| Order | Owner and issue | Required result | Dependency |
| --- | --- | --- | --- |
| 1A | Runtime [#197](https://github.com/egohygiene/identity/issues/197) | Native Mac prefix lifecycle, platform test results and uploader observation disposition | Start now |
| 1B | Renderer [#198](https://github.com/egohygiene/identity/issues/198) | Qualified image, keyboard and visual results, eight actual download checks | Start now |
| 1C | Release engineering [#199](https://github.com/egohygiene/identity/issues/199) | Current advisory dispositions, lock review, target licenses and SPDX scope | Start now |
| 2 | Distribution [#200](https://github.com/egohygiene/identity/issues/200) | Reviewed compatible version, immutable release and verified real downloads | 1A–C for the selected scope, owner authorization before publishing |
| 3A | Publication [#201](https://github.com/egohygiene/identity/issues/201) | Verified real kit, retained prior artifact, live restore with Decisions intact | Offline preparation after 1B, live after 2 and authorization |
| 3B | Consumer maintainers [#202](https://github.com/egohygiene/identity/issues/202) | Mantle pin change, drift failure, revert and reapply, then EgoLint comparison | 2 for canary, 3A before broader rollout |

For one maintainer, run 1A first and collect 1B and 1C on the same candidate.
Start at the repository root with the pinned toolchain and Python 3.11+.
The second test uses disposable directories and the current checkout's CLI.

~~~sh
cargo test --locked --lib both_pipes_and_exit_status_are_preserved
cargo test --locked --test v1_consumer identity_self_kit_matches_the_checkout_and_refuses_drift
~~~

Follow the [Mac pilot](../../consumers/MAC_PILOT.md) on its stated source pin.
Record the exact SHA of each test run, binary and artifact digests, host, commands,
outcomes and skipped scope in the corresponding issue. Recheck the SHA after
each repair. Use [candidate acceptance](../../releases/CANDIDATE_ACCEPTANCE.md)
for distribution and the [adoption checklist](ADOPTION_CHECKLIST.md) for each
consumer. Stop at a failing gate and keep the last known-good bundle and pins.

### What changed since the audit

At [main 294c27b](https://github.com/egohygiene/identity/commit/294c27bc398c0eb169d841de9406a7dd895b8588), #195 and #196 are merged.
The recursive file inventory matches [the reviewed head](https://github.com/egohygiene/identity/commit/0eded37dca01b4c137abc4f9f3ccee3a812d6861).
Comparing Git blobs with [the installed trial](https://github.com/egohygiene/identity/commit/89ea6aa8554723c229b1eb6017ffa9da3a2e6247)
finds 19 changed paths, all guides, handoff or trial records. No compiler,
validator, renderer, workflow, root source or lockfile differs. The
[December checks](ADOPTION_READINESS_2026-12-24.md) retain their original
subjects and limits. The Linux trial verified 122 selected outputs across
five consumers. The 21 selected paths and hashes in the
[Identity receipt](adoption-readiness-2026-12-24/final-trial/identity-lifecycle.json)
agree with the [checked-in manifest](../../../assets/identity/.identity-manifest.json).

- **Source and rights.** The [owner review](../98/SOURCE_APPROVAL_2026-12-07.md)
  covers two masters, local tokens, empty organization inheritance and the
  selected guidance. Comparing the [applied tree](https://github.com/egohygiene/identity/tree/ce29d8c90520b741991ff66a3b2f69dd25e0d7d9/.identity)
  with the current tree finds changes only to the brief and target selection.
  The [browser pack](../../identity/browser-pack.md) adds mechanical web and PWA
  derivatives. Both SVG master blobs match their corresponding core downloads.
  All eleven original #98 child scopes are closed. Publication still needs 3A.
- **Onboarding and architecture (AUDIT-001–003, 010).** Keep the
  [validator snapshot](../../../scripts/validate_identity.py) authoritative.
  The [v1 bridge](../../../src/v1_consumer.rs) resolves profiles and approved
  sources. The compiler plans selected outputs and the renderer consumes the
  public model. Consumers should invoke these owners, avoiding local copies
  of parsing or recovery policy. Plain `init` is v0. The [explicit v1 route](../../consumers/V1_INITIALIZATION.md),
  doctor and installed self-test have Linux evidence. 1A covers remaining native claims.
- **Input, projections and recovery (AUDIT-004–007, 010).** The [Linux qualification](LINUX_RUNTIME_QUALIFICATION_2026-12-10.md)
  covers strict number and metadata handling, SVG isolation, source budgets
  and bounded Python. The snapshot limits are 16 MiB per file, 64 MiB total,
  4,096 files and JSON depth 128. [Token tests](../../../src/brandkit/token_projection_tests.rs)
  protect CSS collisions and TypeScript escaping. Keep [exclusive writers](../../../src/compiler/filesystem/tests/process_tests.rs)
  and [read-only inspection and explicit recovery](../../../tests/consumer_recovery.rs)
  separate. Reuse these tests on changes. No new cache or storage abstraction is warranted.
- **Platform regression (1A, high for Windows validation).** The
  [Windows test](https://github.com/egohygiene/identity/actions/runs/49036935129/job/150833910488)
  saw a trailing CRLF from Python text output where the assertion required LF.
  Use binary streams with an explicit non-text input to test byte preservation.
  This is a test portability failure. Managed Windows installation is a separate claim.
  Keep the [uploader observation](ADOPTION_READINESS_2026-12-24.md) visible until disposed.
- **Public experience (AUDIT-011, 1B).** The [browser suite](https://github.com/egohygiene/identity/blob/294c27bc398c0eb169d841de9406a7dd895b8588/renderer/tests/e2e/renderer.spec.js)
  covers accessible names, keyboard and theme controls, reduced motion, narrow
  layouts and visual comparisons. [Complete-kit checks](https://github.com/egohygiene/identity/blob/294c27bc398c0eb169d841de9406a7dd895b8588/renderer/tests/e2e/complete-kit.spec.js)
  follow fixture downloads, compare bytes and inspect static pages. The
  [hosted mismatch](https://github.com/egohygiene/identity/actions/runs/49036935131/job/150833910760)
  and later [disk refusal](adoption-readiness-2026-12-24/final-trial/browser-host-qualification.json)
  are different failures. Require real public and review filtering, useful
  contrast and favicon legibility. Compare each of the eight rendered responses
  to its target digest. A source digest alone does not verify a derived PNG.
- **Dependency evidence (AUDIT-008, 1C).** December's 210 exact-version queries
  returned no matches after compatible repairs. Current GitHub alert details
  were unavailable. [Cargo.lock](../../../Cargo.lock) contains winnow 0.7.15
  via toml and 1.0.4 via toml_parser. The [npm inventory](adoption-readiness-2026-12-24/npm-license-observation.json)
  has two versions each of fsevents and whatwg-url across the two locks.
  Multiple versions alone do not prove waste. Check target and tooling usage
  before removal. The [77-package Linux inventory](adoption-readiness-2026-12-24/final-trial/linux-target-license.json)
  and 121 npm declarations cannot replace a scan of what actually ships.
- **Release and recovery (AUDIT-009, 2 and 3A).** [The active index](../../../publication/release-configs/index.json)
  contains only v1.0.0. The [native draft](../98/native-publication.config.json)
  has no populated native inputs. Preserve the [prior recovery record](../../../publication/recovery/decisions-rollback-2026-12-09.json).
  Confirm the successor's archive, download, preserved Decisions routes and
  restore before marking the real kit accepted.
- **Adoption (AUDIT-009, 012, 3B).** [Mantle](https://github.com/egohygiene/mantle/blob/f8128c8a8080cd67aa8e9cc25b3eaa9fbda7d47a/.github/workflows/identity.yml)
  and [EgoLint](https://github.com/egohygiene/egolint/blob/caab2b743a8d7b9fa4818c7fa4a52a3a7a296064/.github/workflows/identity.yml)
  use byte-identical workflow files. They verify v1.0.0 and pinned scripts
  at `3c2fd3141371b355628e81f66f63159f19d63338`, then verify source,
  generated outputs and repository presentation. Their respective source trees
  and manifests still match [the Mantle](adoption-readiness-2026-12-24/final-trial/mantle-lifecycle.json)
  and [EgoLint](adoption-readiness-2026-12-24/final-trial/egolint-lifecycle.json)
  trial inputs. Identity exercises five profiles and these two consumers exercise
  eight. Preserve their overrides. Move compiler, scripts and outputs together,
  force one disposable drift failure, restore and prove both upgrade directions.

The comparison above is a repository inspection. No new public release,
creative approval, live deployment or consumer change follows from this audit.
ADR not required for applying ADR-0002, ADR-0011, ADR-0012 and ADR-0019
to regression coverage and handoff. ADR-0033 through ADR-0037 remain proposed.

## Historical plan — December 7, 2026

This is the deduplicated execution plan from the [source-bound audit](../../../audits/identity-install-adoption-20261207T184911Z.md).
It adds no new policy, source approval, platform promise or publication action.
The baseline is `d837acae77943019694944f65a53ee92a5884b70`; #70 and its completed children stay closed.
#176 owns the audit/repair roadmap, #98 owns actual self-source and release/adoption acceptance, and #116 reconciles last.

The original December7 audit preparation encountered a managed-runtime startup
failure; its then-unexecuted observations remain historical. The
[December8 UTC adoption rehearsal](ADOPTION_REHEARSAL_2026-12-08.md) now records
actual current Linux execution: five real consumer lifecycle proofs, current
doctor/self-test and focused installer controls. It also repairs one reproduced
source-archive error boundary. This is a bounded M1/adoption continuation, not
the full M2/M3/native Mac/release gate. December6's evidence remains bound to
its original source; no old pass is transferred to these new files.

## Current Linux continuation — December 10, 2026

[Current qualification](LINUX_RUNTIME_QUALIFICATION_2026-12-10.md) and its bounded
receipt retain actual main538fe98 and candidate4dbff06 evidence. Existing M2
finite/metadata/SVG and M3 projection repairs are exercised, not duplicated.
The remaining source/subprocess budget seam now has finite admission and native
failure-preservation controls. Actual cold source installation also exposed
checkout-dependent legacy profile loading; the eight unchanged profiles are now
embedded. The first failed installed report and later final candidate keep their
own subjects. Full Mac/cohort/release/advisory and released-consumer acceptance
remains in the existing owners below; this continuation closes no parent.

## Current adoption and dependency continuation — December 24, 2026

[Current readiness](ADOPTION_READINESS_2026-12-24.md) binds repaired source721b638,
the exact three lockfiles, a fresh managed installation, five current-main real
consumer lifecycles and source replacement/rollback/uninstall. The current
advisory review removes 34 reported advisory IDs across eight affected locked
package versions; all 210 repaired version queries return no matches at the
recorded time. The [source quickstart](../../consumers/SOURCE_QUICKSTART.md)
replaces the stale blanket NOT RUN installation claim with bounded Linux proof.
Native Mac, browser image, successor release/download and actual released/live
consumer acceptance remain #98 gates. One initially observed, unreproduced local
uploader-observer flake remains for reconciliation. No parent closes here.

## One home for every finding

| Findings | Single owner/home | Bounded exit |
| --- | --- | --- |
| AUDIT-001/002/003 | M1, current #176 install/onboarding sprint | Current install/trial guide, exact binary identity, explicit v0/v1/runtime behavior and installed smoke. |
| AUDIT-004/006 | M2, source-boundary repair checkpoint under #176 | Strict finite/malformed JSON/metadata parity and no local SVG resource resolution; focused negatives actually run. |
| AUDIT-007 | M2, runtime-budget continuation under #176 | Shared trusted subprocess deadline/output and documented source size/depth bounds; no abandoned child or partial writes. |
| AUDIT-005 | M3, token projection checkpoint under #176 | No silent CSS collisions; valid escaped TypeScript/CSS literals; unaffected golden bytes retained. |
| AUDIT-008 | Existing #98 release dependency review | Authorized actual advisory ranges/reachability, compatible repairs and exact lockfile/evidence binding. |
| AUDIT-009 | Existing #98 source/native/publication/consumer acceptance | Real selected source, native/download/release/site/consumer upgrade and rollback proof. |
| AUDIT-010/011/012 | Retain existing contracts and controls | Preserve strengths while changing only demonstrated seams; no duplicate cleanup issue. |

The coordinating workflow may create or attach finite native sub-issues after checking the live tracker.
The audit sidecar's CANDIDATE identifiers are suggestion IDs, **not GitHub issues**.
No issue is automatically created or closed by this document.

## M1 — install the current candidate and try it safely

1. Provide source-bound user-prefix acquisition and a managed lifecycle. Bind exact tracked source/commit, executable hash, Python3.11+ and pinned source-build Rust requirements. Verify prebuilt artifacts only when their selected release actually exists. Keep Realm/Holon boundaries and existing installations intact.
2. Add installed-binary doctor/self-test and clear legacyv0 wording. Exercise new synthetic consumers, incomplete initializer review candidates, authoritative v1 preflight/generate/verify, missing-runtime rejection, ordinary artifact drift, deterministic restoration and inspect/no-op recovery. No fictional fixture approves a real identity.
3. Publish one copyable Mac trial guide with architecture detection, exact candidate pin, prerequisites, fresh prefix/output directories and simple expected success/refusal results. No Node/pnpm/browser/Task prerequisite for ordinary installed CLI use; source build requirements remain explicit.
4. Validate the integrated candidate on available execution hosts, then obtain the actual user's native Mac result. Test corrupted payload/refusal, preexisting source preservation, repeat-install, rollback and uninstall boundaries. Retain source/binary/host hashes and unrun checks.

**First executable milestone:** merge or combine the independent source checkpoints only after review, freeze one full candidate SHA, then run its focused tests and the exact installer/doctor/self-test commands documented by the integration owner.
With no executor, save reviewable drafts and an honest NOT RUN handoff; do not select a fake green row.

## M2 — confine source and trusted runtime inputs

1. Repair JSON admission and the demonstrated schema/runtime negatives without adding a second source authority. Reject non-finite constants/exponent overflow; normalize excessive depth/number/malformed UTF-8 into the stable diagnostic envelope. Check token description/deprecated types against curated contracts.
2. Disable local string image resolution at every usvg parse boundary and test nested/direct SVG references. Compare two fresh synthetic builds with identical canonical source and a changed controlled external vector; unapproved outside bytes must not affect output. Preserve valid inlined approved artwork behavior.
3. Bound trusted Python execution and source resources consistently. Cover timeout/stdout/stderr/child cleanup, source byte/depth thresholds and just-over-budget refusal, while preserving the existing isolated embedded-code and no-write-before-validation guarantees.
4. Run focused standalone/embedded, copy-binary/source-preservation and meaningful negative controls, then only the affected broader tests. No private file is used in the SVG probe. Preserve original baseline/approval/source bytes.

**Dependency:** M1's installed diagnostic path helps capture evidence but these repairs can be authored independently.
The runtime-budget checkpoint remains open even when a finite-JSON or SVG fix is drafted; code in a PR does not execute its tests.

## M3 — retain token identity and safe output literals

1. Reproduce distinct source paths that map to one CSS identifier and quoted/backslash/control names that break generated literals.
2. Preserve a documented lossless mapping or refuse selected projection collisions before writes; serialize TypeScript literals and CSS font-family content correctly. Do not silently rename a consumer's source.
3. Check ordinary and hostile examples, read-only failure preservation, subset/archive paths and unchanged existing golden outputs. Keep JSON/JS/TypeScript/CSS views consistent.
4. Record exact source and actual results. Compatibility consequences require their own decision-impact note; this roadmap does not change source schema or accept an ADR.

**Dependency:** can run in parallel with M2. Integrate both before the selected public release.
A broad DTCG rewrite or framework change is unnecessary for the demonstrated cases.

## M4 — complete existing #98 and then reconcile #116

1. Apply the independently owner-reviewed self-source packet, preserve exact master/rights/reviewer evidence, validate and generate reproducibly, and prove actual selected downloads/native publisher input. Audit approval is not source approval.
2. Resolve actual authorized dependency advisory reachability and selected compatible repairs; select a reviewed successor version and exact commit. Keep v1.0.0 tags/assets immutable. Pair actual package versions and changelog; unknown minima/signing remain unknown.
3. Qualify selected native target/download/runtime/install/lifecycle rows and prepare complete checksums, inventory, SPDX and provenance. A single Mac trial qualifies only the tested candidate/host scope; Intel/ARM, Windows and distro claims need their own evidence. Conditional expansion can stay planned.
4. When publication is separately authorized and gates pass, verify actual immutable downloaded artifacts, public kit/live restore and atomic EgoLint/Mantle pin/source/generated-state upgrade, deliberate drift and rollback. Use the [adoption checklist](ADOPTION_CHECKLIST.md). Close #98 on actual acceptance and #116 last.

## Integration and continuation protocol

- Preserve independent scoped draft branches; identify actual parents/heads and reconcile shared wiring through the integration owner.
- Read current instructions/live state before resuming. Do not treat an old November30 startup failure as invalidating the actual December6 qualification.
- At each milestone record exact source, binary/artifact digests, command outcomes and unavailable scope. Failed/unknown/not-run remains explicit.
- Avoid duplicate tasks: historical #70 engineering is complete; newer repairs have their own bounded finding homes. Existing #98 owns native/publication/released adoption, Aether owns its companion workflow and other repositories own their contracts.
- Before handoff repeat decision impact on the actual diff. New ADRs stay proposed unless a separate human disposition exists. Root continuity is refreshed by the integration owner after domain validation.

Decision impact: ADR not required for this suggestion-only roadmap; it applies existing owners and records bounded work without changing a durable contract.
