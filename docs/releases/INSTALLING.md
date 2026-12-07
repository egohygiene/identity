# Installing and trying Identity

This is candidate installation preparation. Current published v1.0.0 remains
the historical Linux-only release; it does not contain the current v1
initializer, doctor or self-test. No new Mac binary, package-manager listing,
release or supported-platform claim is supplied by this change.

Use the separately pinned Mac pilot instructions for the reviewed candidate.
Do not substitute a moving branch or call a source candidate an official
release.

## Prerequisites

- Python **3.11+**. The installer uses only its standard library. Current v1
  initialization and source preflight also need a trusted Python 3.11+
  interpreter. Set `IDENTITY_PYTHON` to that interpreter's absolute path if the
  default `python3` is older or a different interpreter is intended.
- The managed-prefix adapter currently supports native macOS and Linux.
  Apple Silicon and Intel are detected separately. Rosetta translation and an
  unknown Linux libc fail with a diagnostic; neither silently selects a
  different target. Windows lifecycle management remains pending.
- A **source candidate** additionally requires Git, existing Rustup with the
  exact toolchain in the pinned source's `rust-toolchain.toml` (currently
  `1.97.1`), and a working native linker. On macOS,
  `xcrun --find clang` checks Apple's Command Line Tools. A first Cargo build
  requires network access for locked dependencies.
- A **prebuilt archive** does not need Git, Rust, Cargo, Node, pnpm, browser
  tools or the Identity source checkout. Python remains explicit.

The installer does not install a runtime, change Rust's global default, run
sudo, edit shell profiles, or install a sibling Ego Hygiene tool. Choose and
install any missing prerequisites separately.

## Try a reviewed source candidate

Start from the exact trusted checkout, full commit and full tree object named
in the reviewed Mac pilot packet. Replace the uppercase placeholders with
those pinned values:

```sh
python3 -I scripts/install_identity.py source \
  --repository-root /absolute/path/to/the/reviewed/identity \
  --source-commit FULL_COMMIT_OBJECT_ID \
  --source-tree FULL_TREE_OBJECT_ID \
  --prefix "$HOME/.identity-pilot"
```

The checkout HEAD must match the pinned commit, its tree must match the pinned
tree, and tracked files must be unchanged. Only that Git-exported tracked
snapshot enters the build sandbox; untracked checkout configuration is not
copied. The exported file set, executable bits and every Git blob object hash
must match the pinned tree. Local Git export-ignore/export-subst changes are
refused before build; use a clean reviewed checkout rather than bypassing that
refusal. The exact Git archive SHA-256 is recorded as **observed** provenance.
An independently supplied expected archive digest can additionally be checked
with `--source-sha256 EXPECTED_SHA256`; computing a digest from the same
download is not an independent trust anchor.

The build uses the pinned existing Rust toolchain, `cargo build --locked
--release`, a private Cargo cache and a private target directory. The temporary
build/cache are removed afterwards. It never falls back to another toolchain,
removes the lockfile, disables platform checks or qualifies a release.

The prefix defaults to `$HOME/.identity` if omitted. The example uses a separate
`$HOME/.identity-pilot` to make the trial easy to identify. An existing unowned
directory is refused; there is no force-overwrite option.

## Check the actual installed executable

```sh
"$HOME/.identity-pilot/bin/identity" --version
"$HOME/.identity-pilot/bin/identity" doctor --format json
"$HOME/.identity-pilot/bin/identity" self-test \
  --output-directory "$HOME/Downloads/identity-pilot-check"
```

Use a new output directory. The self-test embeds the canonical synthetic
fixture and exercises the actual running executable without rebuilding it or
using its source checkout. Its report is scoped test evidence; synthetic
fixture approvals do not become approvals for your project. Keep the report
for the review.

The installer can also verify its closed prefix and invoke the installed
doctor:

```sh
python3 -I scripts/install_identity.py doctor --prefix "$HOME/.identity-pilot"
```

No PATH change is necessary. Invoke the absolute installed binary, or choose
your own PATH setup after the trial.

## Future immutable prebuilt downloads

The ordinary consumer distribution is a self-contained Python zipapp. Release
operators prepare it from one clean committed source with:

```sh
python3 -I scripts/build_installer.py --repository-root . \
  --source-commit FULL_COMMIT_OBJECT_ID --output /new/path/identity-installer.pyz
```

This bundles the reviewed installer and shared stdlib helpers, finite target
configuration and LICENSE. It does not bundle the project source checkout,
Rust, Python, Node or a browser. It creates no release or download link.
Record and independently distribute the actual zipapp checksum with the chosen
immutable release before asking ordinary users to run it.

After a qualified later release actually supplies that verified zipapp and
the selected target assets, the consumer API is:

```sh
python3 -I /path/to/verified/identity-installer.pyz install \
  --version PLAIN_SEMVER --source-commit FULL_RELEASE_COMMIT \
  --prefix "$HOME/.identity"
```

The installer selects the native target and downloads from that exact
`egohygiene/identity` GitHub release. It checks bounded HTTPS downloads,
SHA256SUMS, the release manifest's version/source/target binding, package
receipt, executable format/CPU and every fixed archive member before
activation. The selected executable must return the expected version and
successful help.

A checksum checks integrity. HTTPS plus the caller's source pin does not
invent a publisher signature, Apple notarization, provenance attestation,
minimum OS/libc support, or a green compatibility row. Historical v1.0.0
does not have this new manifest/receipt format and will fail with an
actionable unavailable-asset message; use its historical instructions when
that old Linux release is actually intended.

## Upgrade, rollback and remove

Repeat the pinned install/source command against the same owned prefix with
the next reviewed candidate. Previous versions remain retained. Every managed
file must still match its receipt; added files, edited bytes, changed pointers
and unexpected links cause a refusal before replacement or removal.

```sh
python3 -I /path/to/verified/identity-installer.pyz rollback \
  --prefix "$HOME/.identity"
python3 -I /path/to/verified/identity-installer.pyz uninstall \
  --prefix "$HOME/.identity"
```

For a source pilot, use `scripts/install_identity.py` from the retained reviewed
checkout instead of the zipapp. `rollback --installation INSTALLATION_ID`
explicitly reactivates a retained version. The initial rollback target is the
previous installation recorded when the current version was installed; a
rollback does not delete either version. Reinstalling the same exact candidate
refuses duplicate state and directs you to explicit reactivation.

Uninstall removes only the exact unchanged closed owned prefix, including its
retained versions. Put personal files and self-test output elsewhere. If a
file changed, preserve it and inspect the refusal; do not erase the change to
make a test green. The prefix is private, serialized user-owned state, not a
sandbox against another process concurrently modifying it. Run manager
operations serially; the read-only doctor check does not hold a manager lock.
Child tool output is captured and checked after completion; those byte checks
are not a streaming memory cap.

An existing lock indicates another manager or an interrupted operation.
Wait for the active process or inspect the prefix before touching the lock.
There is no automatic lock deletion, global clean command or force overwrite.

## Validation status

The implementation and tests are draft preparation. The selected cloud executor
failed to start on December 7, 2026, so these changes have **not been executed**
in this session. The prepared test command is:

```sh
python3 -m unittest discover -s tests -p 'test_install_identity.py' -v
```

Existing package and bundle tests must also run after the pure payload-verifier
refactor. Actual source builds, standalone zipapp execution, Mac/Windows native
proof, download/lifecycle qualification and publication remain separate evidence.
See [ADR-0037](../decisions/ADR-0037-managed-user-installation.md) and the
[next-release matrix](NEXT_RELEASE_MATRIX.md).
