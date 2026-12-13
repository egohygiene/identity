# Source and installed-consumer recheck

Refs [#176](https://github.com/egohygiene/identity/issues/176),
[#98](https://github.com/egohygiene/identity/issues/98) and
[the foundation roadmap](https://github.com/egohygiene/.github/issues/96).

The functional checkpoint is `d925f2bf88f036a5f61ef419d04cecb1b0369e15`,
based on `777b8f84ef94c6635cb78f5f3d7348cebdba1f9a`.
Later documentation and continuity commits do not qualify a different runtime.

## Changes and local qualification

Rustfmt repairs the three files that prevented the current CLI qualification
lane from reaching its tests. Strict all-target/all-feature Clippy and the Rust
suite pass on the repository-pinned Rust 1.97.1: 139 tests pass, four existing
tests remain ignored. The complete Python suite also passes: 452 tests run,
two explicit skips. These formatting edits do not change the compiler model.

A fresh standalone installer ZIP app was built from the exact functional Git
commit and tree. Its managed source installation used a cold, private Cargo
build directory. After the installer removed its temporary source checkout,
the installed binary's doctor passed and its actual self-test passed all 18
installed-binary checks, producing 14 synthetic files. The installed binary
SHA-256 is `bc76825d91abc4c02b1c3f64a6ed5bc04f79850b395afa35e70310c5d3110c01`.
No shell profile or existing user installation was modified. This is Linux
x86_64 source qualification; doctor explicitly does not attest physical
hardware or promote a supported-platform claim.

## Browser identity diagnosis

Hosted job `150833910760` previously failed the pulled-browser-image/config
identity guard before retaining the actual observed Docker image ID. The
qualification script now retains only validated SHA-256 identities, their
comparison and a qualification label **before** that guard executes. It still
refuses a mismatch. Raw inspect output, commands and environment values are
excluded. Twelve focused tests pass, including unsafe-value omission and
continued mismatch refusal.

The independent [registry recheck](../../evidence/identity-browser-registry-recheck-2026-12-13.json)
hashes the anonymous official registry's exact index, AMD64 manifest and config
bytes. They agree with the retained historical receipt. That observation does
not explain the earlier host's mismatch: its observed Docker identity was not
retained. Neither the old receipt nor the browser baseline is rewritten.

## Remaining acceptance

No hosted workflow was dispatched or rerun, and no full browser image was
pulled or executed here. The next actual browser run must retain the new safe
observation and resolve any mismatch before claiming browser qualification.
Native macOS/Windows, release/signature/download adoption and the remaining
human review gates stay with #176/#98 and the consolidated roadmap. Existing
historical receipts retain their original source identities and timestamps.

ADR not required: source formatting and bounded failure diagnostics preserve
the existing runtime, installation and image-identity admission decisions;
no historical ADR disposition or creative approval changes.
