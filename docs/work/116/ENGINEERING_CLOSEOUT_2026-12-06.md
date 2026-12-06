# Identity engineering closeout — 2026-12-06

Release PRs #170 → #171 → #172 → #173 → #174 are merged in dependency order.
The resulting source baseline is
`7e21e43c9e783877b1e79689cdb0bbe1e21d7689`. Product, helper, workflow,
contract, fixture and renderer bytes match the clean qualified source
`d0c2805b94c71545202e7bcc681d6d98ac78471e`; subsequent changes reconcile
documentation and continuity. Executions retain their actual represented
source. No new release or approval is inferred from integration.

The [machine-readable summary](engineering-closeout-20261206/checks.json)
binds selected inputs, artifact hashes, commands and limits without private
paths, unrestricted logs or credentials.

## Scope and issue disposition

The eighteen #70 stabilization children are already closed. Current checks
complete their finite engineering integration: release helper regressions,
qualified browser/setup evidence, actual selected consumers and recovery.
This closes engineering stabilization, not every possible future improvement.

Issue #98 retains actual canonical Identity self-source selection, a successor
version/tag/artifact selection, qualified native release cohorts, newly
published installation and site rollback, and released Mantle adoption.
Tracker #116 continues to coordinate that acceptance and the requested future
comprehensive polish/adoption audit. Its historical unchecked boxes are not
fresh implementation issues.

## Executed checks

| Check | Result and exact boundary |
| --- | --- |
| Rust 1.97.1 | Formatting, strict all-target Clippy and 119 tests pass. Four process workers are intentionally ignored as standalone tests and invoked by their parent proofs. |
| Python 3.12 | 350 discovered, 348 pass, two existing skips: native Windows junctions and an optional unbuilt aggregate-site integration artifact. Required standalone/Make/Task cases run with checksum-pinned native Task 3.45.3. |
| Renderer | Source check, 424 Vitest tests across 19 files, production build and configured public-build verification pass. The configured public artifact still uses historical v1.0.0 inputs. |
| Browser | Original pinned Linux/amd64 Docker image, fonts and approved PNG pass nine positives, deliberately reject a real visual mutation, then pass after restoration; zero skips/retries. |
| Kern consumer | Three actual PNG downloads match the manifest. Alt text, 160px minimum, keyboard activation, zero axe violations, 390/1440px layouts and static reduced motion pass with approvals preserved. |
| Release helpers | 88 focused release methods and 16 archive methods pass; standalone validator, documentation links and extraction/provenance checks pass. |
| Workflow | Official actionlint 1.7.12 passes; six-job YAML parses; all 22 actual run blocks pass Bash syntax checks. Registered-format schema validation accepts actual generated controls and rejects eight malformed variants. |
| Archive | Two independently generated Linux debug-candidate archives are byte-identical; six commands execute through the exact verified extracted binary; two 14-file generated trees agree. |
| Install and Mantle | Historical stable download is independently verified; local candidate transport/install exercises 17 commands. Two new 19-file Mantle trees agree, three drift cases refuse without mutation, and exact historical outputs restore on rollback. |
| Recovery | An actual production-library worker retains a journal under controlled interruption. Shipping CLI refuses active ownership, inspects pending state, recovers without Python, and regenerates/verifies the expected 19-file tree. |

Two concrete release defects were fixed before their owning PRs merged:
archive output now rechecks source/HEAD after archive construction, and bundle
JSON rejects positive/negative exponent overflow at nested and root positions.
The archive regression fails against the old implementation and passes the
repair. No assertions, screenshot tolerance or approval requirement was relaxed.

The first raw-host browser run passed eight cases and differed on the desktop
snapshot. CDP identified the host font substitution; the exact qualified Docker
profile independently passes the unchanged approved baseline. The host result
is retained as diagnostic evidence, not relabeled as a pass.

## Artifact and source boundaries

The local Linux archive is 15,282,836 bytes, SHA-256
`700e969919f8a56fdf75887f7dd68d3350ac30ae733d7ff598fd4c406b40da18`.
Its exact debug binary is SHA-256
`9bc46fb7033293db41d7efa4f8a43b1dda610b20277ee610cca864bfc125543e`.
The source scan uses actual Syft 1.51.1 SPDX output. The target inventory is a
conservative 77-package Cargo normal/build metadata closure; neither that
closure nor a source scan proves exact linked-binary or legal completeness.

The install baseline is the independently downloaded historical v1.0.0
archive. The replacement is a new local source candidate, transported through
an isolated loopback test server. Both print version 1.0.0: binary/source
digests distinguish them. This is not a published semantic-version upgrade,
an official new download or the final multi-platform release bundle.

All fourteen consumed Mantle source files match retained revision
`b08045acc1e982dd9424c1d8c91b0badd64744e8`; no real downstream pin or canonical
source was changed. Recovery uses a controlled test-only pause in the actual
production-library worker, followed by the shipping CLI. It does not establish
natural interruption scheduling or power-loss durability.

## Remaining acceptance and audit

All eight target support rows remain planned. Linux debug execution does not
qualify macOS/Windows, OS/libc minima, signing, hosted protection, deployment,
release-backed installation or new published consumer adoption. No hosted
Actions were dispatched. Historical v1.0.0 and ADR/asset dispositions remain
unchanged.

The concrete root-source packet under `docs/work/98/source-assembly/` still
requires its exact layer, descriptor and output review; no review timestamp or
canonical `.identity/` was invented. The future comprehensive audit should
produce a deduplicated, prioritized milestone roadmap for module boundaries,
useful refactors, CLI/onboarding, schema/runtime parity, security/dependencies,
reproducibility/recovery, accessibility/download usability and real adoption.
GitHub reported advisory counts during push; the details endpoint returned 403.
Dependency reachability and compatible updates require explicit audit coverage.

Decision impact: reference accepted ADR-0011/0019 and proposed ADR-0036.
This closeout verifies existing behavior and updates current navigation; it
does not accept a proposal or change source/approval/publication authority.
