# Repository adoption checklist

Use this after the [audit roadmap](ROADMAP.md)'s current candidate work.
A checklist completion is evidence for the named consumer/source/tool/host only.
It does not approve creative source, activate policy or support every platform.

The [December 24 checkpoint](ADOPTION_READINESS_2026-12-24.md) supplies fresh
managed Linux installation, source replacement/reactivation/uninstall, current
lockfile advisory/license review and five actual current-main source lifecycles.
Its per-consumer evidence is reusable when selecting that exact source/tool;
the boxes below remain an acceptance worksheet for each actual rollout and
released artifact. Use the [source quickstart](../../consumers/SOURCE_QUICKSTART.md)
for the current immutable trial pin.

The [five-consumer rehearsal](ADOPTION_REHEARSAL_2026-12-08.md) supplies current
local evidence for explicit candidate import, generation, verification, controlled
drift/refusal/restoration and clean no-op recovery. Its copied executable smoke
is distinct from managed installation, remote acquisition and released upgrades;
the corresponding remaining boxes below are not automatically checked.

## Select a real consumer and exact tool

- [ ] Name the consumer revision, source contract/profile versions and selected outputs. Use EgoLint and Mantle as contrasting real canaries, preserving local overrides.
- [ ] Select an immutable reviewed Identity source or actually published compatible release. Record full commit, artifact/binary SHA-256 and matching optional script hashes. Package version1.0.0 alone cannot distinguish historical release from current source.
- [ ] Identify OS/architecture/native-or-translated execution and selected Python3.11+ with doctor. Prebuilt consumers need no Rust/Node/Task/browser; a source candidate build requires its pinned compiler and toolchain.
- [ ] Install under a new user-owned prefix, verify expected paths and ensure a preexisting executable/source directory is never silently replaced.
- [ ] Keep acquisition explicit and separate from validation. No runtime/network/tool installation happens because v1 validation is invoked.

## Author and validate actual source

- [ ] Keep canonical intent in the consumer's .identity/. Preserve declared organization-default snapshots, product overrides, target/profile pins, external source snapshots and existing approval subjects.
- [ ] Treat v1-init as a separate new review candidate. Missing human facts remain incomplete; no automatic promotion or new approval is inferred.
- [ ] Supply real source rights/provenance/alt text/usage and same-subject human decisions. Fictional fixture approval is useful only for smoke tests.
- [ ] Run the authoritative read-only v1 validation from the same immutable implementation. Legacy init/validate remain v0; do not count them as v1 validation.
- [ ] Verify schema/runtime/producer capability separately: a valid PNG or font source declaration does not promise every native output adapter can consume it.

## Generate, inspect and verify the complete selected tree

- [ ] Snapshot canonical source and unrelated files before generation; verify their bytes remain identical afterwards.
- [ ] Generate and verify using the exact installed executable and explicit repository/output root. Keep every compiler manifest/checksum and selected profile output.
- [ ] Generate independently twice and compare the complete tree, not only one visible logo or a successful exit code. Record exact inputs/source digest.
- [ ] Exercise a controlled ordinary artifact drift; verify refusal without mutation, restore or regenerate through the authoritative tool, then verify exact tree recovery.
- [ ] Inspect retained transactions before any explicit recovery. Recovery revalidates under exclusive ownership; lock-file age/presence is not owner authority.
- [ ] Keep interrupted-transaction proof distinct from a clean no-op recovery smoke and from native power-loss/filesystem durability.

## Review public assets and downstream composition

- [ ] Verify public output excludes candidate/private/rejected/superseded records where required, preserves omitted sections and includes only affirmatively selected current approved downloads.
- [ ] Check actual preview/download bytes, hashes, geometry, rights/credit, descriptive alt text, link/base paths and manifest source/model agreement.
- [ ] Run applicable keyboard/axe/reduced-motion and pinned visual checks for the actual produced public kit. Retain human visual review separately; do not rewrite a baseline to obtain a pass.
- [ ] README/docs/site consumers read generated descriptors/assets and retain their own authored content. No consumer reimplements merge, source-digest or approval semantics.
- [ ] Keep standalone Brand Kit, organization product experience and current Decisions composition separately owned and bound.

## Upgrade, release and rollback atomically

- [ ] Review actual advisory package/ranges/reachability for the exact selected lockfiles and capture any verified compatible repairs. Unavailable detail is unknown, not clean.
- [ ] For a public release, confirm the exact version/tag/commit and real target/channel evidence, artifact inventory/checksums, SPDX/license scope, provenance and actual signing status.
- [ ] Download and independently verify the selected published payload before install. A checksum provides integrity, not independent publisher identity.
- [ ] Update consumer tool/profile/script pins and digests, source snapshots/evidence and generated output together in one owner-reviewed PR.
- [ ] Prove the upgraded real consumer, deliberate drift and exact rollback to the prior tool/source/evidence/generated package set. Preserve older immutable artifacts.
- [ ] Test managed install upgrade/rollback/uninstall paths without altering unmanaged files or global shell configuration.
- [ ] Verify actual publication/live restore separately before marking a deployed surface complete.
- [ ] Reconcile #98 only after real acceptance, and #116 last. A local source candidate or fixture is not a released upgrade.

## Bounded evidence packet

Retain the public-safe source and binary/artifact hashes, tool/runtime versions,
host/target scope, exact commands/results, complete inventories and named
limitations. Exclude credentials, private paths, raw unrestricted logs and
private conversation. List not-run/unsupported/blocked checks explicitly.
Use the integration owner's Mac trial guide for the current exact commands.

Decision impact: ADR not required for this checklist; it applies existing source, release and ownership contracts.
