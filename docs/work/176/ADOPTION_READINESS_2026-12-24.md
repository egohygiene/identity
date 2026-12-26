# Identity source adoption readiness — December 24, 2026

The current source candidate can be installed and exercised against real
repository identities on Linux. The [source quickstart](../../consumers/SOURCE_QUICKSTART.md)
is the consumer entrypoint. This checkpoint finishes the current lockfile
advisory review and repeats installation/adoption checks with the repaired tool.
It does not publish a release or change any consumer repository.

## Exact subjects

| Subject | Identity |
| --- | --- |
| Observed main | `777b8f84ef94c6635cb78f5f3d7348cebdba1f9a` |
| Stack base, draft [#195](https://github.com/egohygiene/identity/pull/195) | `80521234d344c39234a673dd766b138d1d7cbc3b` |
| Dependency repair / initial runtime source | `721b638a6da31fed72ba2a1aaa37e9f412585db1` |
| Initial runtime source tree | `b0b9412d083df496d8981c363e8d4e456c63f9eb` |
| Initial cold managed-install executable SHA-256 | `6fa93513f87d5e0dc872d81135429fa0ca57fee898f59f3151a65e955cd15731` |
| Selected trial snapshot, including provenance reconciliation | `89ea6aa8554723c229b1eb6017ffa9da3a2e6247` |
| Selected trial tree | `5fb825f78556a29965dfd34cb89308ffec0f61b3` |
| Selected trial cold-installed executable SHA-256 | `52264a9580104bed928c09391459936952e541a8b2171768d1d207b047379ff5` |
| Prepared installer zipapp SHA-256 | `cbdf930545e6e551e1c42250e3671d6b8b64779c38e7d56f7824bf28f8b232a6` |

The installed binary was built from the exact verified Git export with Rust
1.97.1, a fresh private Cargo home and a private target directory. Temporary
build source/cache were removed before installed checks. The ordinary local
release build has a different hash; compiler/build paths are not asserted to be
byte-reproducible. The initial packet selects its own cold-installed executable;
the final trial below retains a separately built executable and fresh receipts.
Both historical and current packages report `1.0.0`; that number alone does not
identify these capabilities.

All new executions here are observed on December 24 UTC. Earlier December
receipts retain their original dates, sources and results.

## Final trial snapshot

The quickstart and Mac trial select `89ea6aa`, which includes the dependency
repair, current extraction evolution and initial handoff. A second cold managed
installation verifies that full Git tree with a fresh private build, then passes
doctor and all 18 installed checks. Its binary has a distinct digest, so all five
consumer lifecycles and local artifact replacement/rollback are executed again.
The [final trial summary](adoption-readiness-2026-12-24/final-trial/summary.json)
links its source installation, self-test, exact consumer inventories, 77-package
target inventory and actual browser storage refusal. The
[source comparison](adoption-readiness-2026-12-24/final-trial/source-input-comparison.json)
records unchanged compiled/runtime/renderer inputs; earlier suite results and
the initial managed replacement/uninstall proof retain their original subjects.
No earlier build is relabeled as the final trial.

## Advisory and license review

[Complete ordered OSV queries and responses](adoption-readiness-2026-12-24/advisory-review.json)
bind the before/after Cargo lock and both pnpm locks by SHA-256. The official
`https://api.osv.dev/v1/querybatch` endpoint evaluates exact public package
versions; no private source or credentials were submitted.

The base has 203 distinct ecosystem/package/version queries, eight matching
package versions and 34 distinct advisory IDs. The repaired locks have 210
queries (89 Cargo, 121 npm) and zero reported matches at the recorded time.
This is a current advisory observation, not proof that unknown vulnerabilities
are absent. Container OS packages, host Python packages and hosted Actions are
outside these three application lockfiles.
GitHub's push response still reports 31 dependency alerts on unchanged main;
this unmerged candidate and its scoped OSV observation do not close those alerts.

| Package | Base → repaired version | Exposure reviewed |
| --- | --- | --- |
| `serde_json` | 1.0.151 → 1.0.157 | Production dependency. RawValue advisories require the disabled `raw_value` feature; no boolean-key map deserialization was found in the project. Patch the dependency anyway and raise the manifest minimum. |
| `rustix` | 1.1.4 → 1.1.6 | Dev-only through `tempfile`; the project does not call the affected extended-attribute APIs. |
| `vite` | 8.2.0 → 8.3.7 | Build/development server, excluded from distributed kit dependencies. OSV's fixed 8.2.5 was unavailable from the registry during this review; 8.3.7 is an available same-major fixed version. |
| `vitest` / `@vitest/mocker` | 4.1.10 → 4.1.12 | Test runner and mock server machinery; no new public service or runtime dependency. |
| `parse5` | 8.0.1 → 8.1.1 | JSDOM's test-time HTML parser, within its declared range. |
| `undici` | 8.10.0 → 8.14.1 | JSDOM's test-time networking implementation, within its declared range. |
| `source-map-js` | 1.2.1 → 1.3.0 | Development/build dependency, within its declared range. |

The existing package manager generated the renderer lock with its committed
workspace settings; frozen installation passes under Node24.21.0/pnpm11.21.0.
React/React DOM, Playwright, browser profile, screenshot and canonical creative
source are unchanged. The Vite minor update is covered by the existing renderer
contract tests and builds; browser image qualification remains separate.

The [Linux target inventory](adoption-readiness-2026-12-24/linux-target-license.json)
records 77 resolved target build-graph packages with declared licenses. The
[npm observation](adoption-readiness-2026-12-24/npm-license-observation.json)
records all 121 locked registry versions, metadata hashes and license
declarations; every registry integrity matches its lock and none lacks a
declaration. `axe-core` remains MPL-2.0 test-only under the existing
[distribution handling](../../../renderer/DEPENDENCIES.md#distribution-handling).
These are declared-license observations, not a complete release SPDX payload
or new legal approval.

To reproduce the advisory observation, parse registry entries from `Cargo.lock`
and package/version keys from both pnpm `packages` maps, deduplicate by
ecosystem/name/version, then POST the retained `queries` in batches of at most
100. Require one ordered result per query and inspect every nonempty `vulns`
array. Keep the exact lock hashes, observation time and complete responses;
never treat a network/query failure as a clean result.

## Installed tool and managed lifecycle

The prepared [installer inventory](adoption-readiness-2026-12-24/installer-preparation.json)
contains only the existing bounded installer inputs. The actual
[source installation receipt](adoption-readiness-2026-12-24/managed-installation.json)
binds source, archive, toolchain, executable and local host observations.

Installed [doctor](adoption-readiness-2026-12-24/installed-doctor.json) and
[self-test](adoption-readiness-2026-12-24/installed-self-test.json) pass from a
separate empty working directory: 18 checks, 14 synthetic output files, no
build/network requested by either installed check. No synthetic approval is
applied to real project source.

The [actual managed lifecycle](adoption-readiness-2026-12-24/managed-source-lifecycle.json)
also cold-installs prior main into the same owned prefix, explicitly reactivates
the retained candidate and verifies the exact candidate binary hash. Controlled
edited binary bytes cause doctor and uninstall to refuse without changing the
edited state. Restoring only the probe's captured bytes restores doctor success;
clean uninstall removes only the owned prefix and preserves its siblings.
This is source-candidate replacement/reactivation, not a published semantic
version upgrade.

The separate [loopback artifact rehearsal](adoption-readiness-2026-12-24/local-install-replacement.json)
downloads two distinct checksum-pinned local source-candidate archives into
disposable prefixes, exercises installed PATH selection and Mantle generation,
then checks exact prior output restoration. Wrong digest, unsafe archive path,
existing-prefix and alias controls refuse. No official release URL or publisher
identity is established by loopback transport.

## Five actual source consumers

Each receipt compares consumed source with raw blobs at the exact checkout
revision. Each uses the same installed candidate, validates existing source,
generates independently twice, checks the complete manifest and exercises the
existing twelve-step source/import/drift/restoration/clean-recovery lifecycle.

| Consumer | Exact observed main | Selected outputs | Receipt |
| --- | --- | ---: | --- |
| Identity | `777b8f84ef94c6635cb78f5f3d7348cebdba1f9a` | 21 | [Passed](adoption-readiness-2026-12-24/final-trial/identity-lifecycle.json) |
| Mantle | `b56a4328c9aa73b758bd231c8ee452e27ca3d717` | 25 | [Passed](adoption-readiness-2026-12-24/final-trial/mantle-lifecycle.json) |
| EgoLint | `f60e5e6d4d6cb60fa56645dc31fc458088189c13` | 25 | [Passed](adoption-readiness-2026-12-24/final-trial/egolint-lifecycle.json) |
| Empathy | `eddf48201673b660955c9dd621f464caf0680cb4` | 26 | [Passed](adoption-readiness-2026-12-24/final-trial/empathy-lifecycle.json) |
| Optiflow | `de18450a5fc2186b8fb18ed088449a29fd352f61` | 25 | [Passed](adoption-readiness-2026-12-24/final-trial/optiflow-lifecycle.json) |

All 122 selected outputs agree across fresh generations. Real source, existing
approvals, declared external inputs and unrelated bytes stay unchanged.
Incomplete initializer candidates remain incomplete; imports create separate
review candidates. Drift refuses until exact captured probe bytes are restored.
Inspection and clean no-op recovery also run without Python. No real consumer
checkout or pin is updated by this rehearsal, and clean recovery is distinct
from interruption or filesystem durability qualification.

## Verification and remaining gates

The unchanged extraction verifier also exposed three stale current-file hashes
already present on observed main. The containing metadata revision reconciles
the existing evolution registry with the doctor/self-test changes in `660aae7`
and embedded profiles in `4dbff06`. It preserves the original extraction
manifest and baseline digests. This repair changes no compiled Rust or consumed
validator bytes; the trial and binary receipts above retain their actual
`721b638` source rather than relabeling an old build.

- Rust1.97.1 formatting and all-target/all-feature Clippy pass; 139 Rust tests
  pass with four existing ignored tests.
- The complete Python suite runs 452 tests with two explicit skips. An initial
  run encountered one transient owned-uploader observation failure; the focused
  13-test suite, 60 repetitions of that case, a complete diagnostic run and a
  final ordinary complete run pass. The initial failure remains recorded as an unresolved flake for
  reconciliation; no process-ownership guard is weakened.
- Node24.21.0/pnpm11.21.0 frozen install, 51-source syntax check, all 424 renderer
  tests, static renderer build and fixture-based public-site build/verification
  pass. The public build is local fixture evidence, not a new deployed kit.
- The actual clean-source [browser host receipt](adoption-readiness-2026-12-24/final-trial/browser-host-qualification.json)
  reaches Docker28.4.0 but refuses storage admission before any pull: about
  251MiB available against the unchanged 16GiB VFS reserve. No browser result,
  baseline regeneration or explanation of the earlier hosted image mismatch is
  inferred.

The remaining owner gates are: review/integrate the source stack; run the exact
browser environment with adequate storage and retain observed image identity;
obtain the native Mac trial and any other selected native cohort results;
select/review a successor version and prove its real published artifact,
download/install/upgrade/rollback; then prove the actual released public kit,
live restore and released Mantle consumer lifecycle. Windows managed prefix
support remains explicitly pending. Final refactor/audit stays deferred under
the existing roadmap. #98 owns release/adoption acceptance, #176 owns this audit
and handoff, and #116 reconciles last.

ADR not required: compatible dependency repairs, existing installer/consumer
qualification and corrected guides implement existing contracts. Reference
accepted ADR-0002/0011/0012/0019 and proposed ADR-0033/0037 without changing their
disposition, release policy or creative approval.
