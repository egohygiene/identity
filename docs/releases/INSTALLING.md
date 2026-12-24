# Installing and trying Identity

This is candidate preparation. Published v1.0.0 remains the historical Linux-only
release and does not include the current initializer, doctor or self-test. No
new release, Mac download, supported-platform claim or package listing is
supplied here. Use the [pinned source quickstart](../consumers/SOURCE_QUICKSTART.md)
for the current candidate and the [Mac pilot](../consumers/MAC_PILOT.md) for
native Mac trial commands. The [current Linux evidence](../work/176/ADOPTION_READINESS_2026-12-24.md)
records actual source installation and installed-consumer checks.

## Prerequisites

- A trusted Python **3.11+** interpreter. The installer uses its standard
  library. Current v1 initialization/source preflight also require Python.
  `IDENTITY_PYTHON` keeps its existing runtime-selection meaning.
- Native macOS or Linux for this prefix manager. Apple Silicon and Intel are
  detected separately; Rosetta and unknown libc fail instead of silently
  selecting another target. Windows lifecycle management remains pending.
- Source candidates additionally need Git, existing Rustup with the exact
  source-pinned Rust toolchain (currently `1.97.1`), a native linker and network
  access for locked Cargo dependencies. On macOS, `xcrun --find clang` checks
  Command Line Tools.
- The future prebuilt route needs no Git, Rust, Cargo, Node, browser tooling or
  Identity source checkout. Python remains explicit.

No runtime, sibling tool, shell profile, global Rust default or package-manager
configuration is installed or edited automatically.

## Disposable repository pilot

Run from the reviewed checkout root, using the independently pinned full commit
and tree from its source quickstart packet:

```sh
python3 -I scripts/install_identity.py source \
  --repository-root "$PWD" \
  --source-commit FULL_COMMIT_OBJECT_ID \
  --source-tree FULL_TREE_OBJECT_ID \
  --prefix .cache/identity/pilot
```

The checkout HEAD/tree must match and tracked files must be unchanged. The
exported regular-file inventory, executable bits and every Git blob hash must
match the pinned tree; local export-ignore/export-subst effects refuse before
build. Only the verified tracked snapshot enters a fresh build sandbox, using
the existing pinned Rust toolchain, `cargo build --locked --release`, a private
Cargo cache and private target directory. Temporary build/cache data is removed.

The receipt records the archive SHA-256 as observed provenance. An independently
supplied archive digest can additionally be checked with `--source-sha256`.
A digest calculated from the same download is not an independent trust anchor.

The explicit pilot prefix is repository-local `.cache/identity/pilot`.
Reports belong alongside it under `.cache/identity/checks`. Do not own the
entire `.cache/identity` container: compiler writer metadata may also live
there. The closed owned payload contains the executable, legal files, receipts
and retained rollback versions. A cache cleanup can remove all of that trial
state; normal durable installs use XDG data instead.

Missing parent containers are created privately at installation time, after
candidate verification. Existing ancestor permissions and ownership are
unchanged. Existing unowned prefixes refuse. Failure/uninstall never deletes
parent containers or sibling reports/compiler state.

## Check the installed executable

```sh
mkdir -p .cache/identity/checks
.cache/identity/pilot/bin/identity --version
.cache/identity/pilot/bin/identity doctor --format json
.cache/identity/pilot/bin/identity self-test \
  --output-directory .cache/identity/checks/manual
python3 -I scripts/install_identity.py doctor --prefix .cache/identity/pilot
```

Choose a new self-test output directory. The embedded synthetic fixture exercises
the actual running binary without rebuilding or requiring its checkout.
Synthetic fixture approvals do not become approvals for your project. Keep its
report for review. No PATH change is necessary.

## Installation settings

Normal durable payloads default to `$XDG_DATA_HOME/identity`, or
`$HOME/.local/share/identity` if that variable is unset, empty or relative.
Executables, receipts and retained versions are data; `XDG_CACHE_HOME` does not
select their normal location.

Each manager operation resolves its prefix in order:

1. Explicit `--prefix`.
2. Nonempty `IDENTITY_INSTALL_PREFIX`.
3. The prefix in explicitly selected `--config FILE`, otherwise the file
   selected by nonempty `IDENTITY_INSTALL_CONFIG`.
4. `$XDG_CONFIG_HOME/identity/install.toml`, falling back to
   `$HOME/.config/identity/install.toml` for an unset, empty or relative
   `XDG_CONFIG_HOME`.
5. The XDG data default above.

Higher-priority prefixes stop resolution; unused lower files are not read.
Missing/malformed explicitly selected files fail. Only an absent implicit XDG
file falls back to the data default. Empty environment variables are ignored.
No project/cwd/parent configuration is discovered automatically, including
during rollback/uninstall.

The regular UTF-8 TOML file is limited to 64KiB and exactly this shape:

```toml
schema = "identity.install-config/v1"

[install]
prefix = "../.cache/identity/pilot"
```

For example, selecting `/repo/config/pilot.toml` with that content selects
`/repo/.cache/identity/pilot`. Configuration prefixes use the selected file's
directory; relative CLI/environment prefixes use cwd. Parent components and
ordinary system aliases normalize while the final installation leaf retains
link/ownership checks. Linked configuration leaves refuse; select the regular
file itself. No shell, dotenv or executable configuration is evaluated.

```sh
python3 -I scripts/install_identity.py doctor --config /repo/config/pilot.toml
IDENTITY_INSTALL_PREFIX="$PWD/.cache/identity/pilot" \
  python3 -I scripts/install_identity.py doctor
```

Mac pilot Task commands explicitly select the local pilot prefix, so that CLI
selection overrides a file's prefix. Use the Task flag/environment override or
the direct manager API for file-selected settings. Their report location is
separately configurable with `IDENTITY_CHECK_ROOT`.

The file controls only installation location. Version, source commit and tree
trust pins remain CLI-only; runtime selection stays `IDENTITY_PYTHON`. There
is no automatic migration from the earlier draft's `$HOME/.identity` location.

## Future immutable prebuilt downloads

Release operators can prepare a standalone installer from a clean committed
source:

```sh
python3 -I scripts/build_installer.py --repository-root . \
  --source-commit FULL_COMMIT_OBJECT_ID --output /new/path/identity-installer.pyz
```

The zipapp bundles reviewed stdlib helpers, finite target configuration and
LICENSE; it creates no download link or release. Independently distribute its
actual checksum with a qualified immutable release before asking users to run
it. After those assets actually exist, the consumer API is:

```sh
python3 -I /path/to/verified/identity-installer.pyz install \
  --version PLAIN_SEMVER --source-commit FULL_RELEASE_COMMIT
```

That route uses the resolved durable prefix. It verifies bounded HTTPS
downloads, SHA256SUMS, manifest version/source/target binding, package receipt,
executable format/CPU and each fixed archive member. The selected executable
must return the expected version and successful help before activation.

Checksums establish integrity, not publisher signatures, notarization or broad
native support. Historical v1.0.0 lacks the new manifest/receipt format; use its
historical Linux instructions when that release is intended.

## Upgrade, rollback and remove

Repeat the pinned install/source command against the same owned prefix for a
new reviewed candidate. Existing managed files must still match their receipts.
Added files, edits, unexpected links and changed pointers refuse before
replacement/removal. There is no force-overwrite option.

For the local source pilot:

```sh
python3 -I scripts/install_identity.py rollback --prefix .cache/identity/pilot
python3 -I scripts/install_identity.py uninstall --prefix .cache/identity/pilot
```

For a normal configured durable installation, retain the same environment/config
selection for each operation:

```sh
python3 -I /path/to/verified/identity-installer.pyz rollback
python3 -I /path/to/verified/identity-installer.pyz uninstall
```

Rollback activates the previous retained installation; optional
`--installation INSTALLATION_ID` selects one explicitly. Neither version is
deleted. Reinstalling the exact candidate refuses duplicate state and directs
you to reactivation. Uninstall removes only the exact unchanged owned prefix,
including retained versions, leaving its parents and siblings.

Run operations serially in a user-owned filesystem. The read-only doctor does
not hold a manager lock. A present lock needs inspection or the active manager
to finish; it is never removed automatically. Captured child output is checked
after completion, not bounded by a streaming memory cap.

## Validation status

The cloud executor failed startup on December 7, 2026. New changes, including
configuration and nested-parent regressions, are **NOT RUN**. Prepared command:

```sh
python3 -m unittest discover -s tests -p 'test_install_identity.py' -v
```

Run existing package/bundle tests after the pure verifier refactor as well.
Builds, zipapp execution, native lifecycle/download proof and publication remain
separate evidence. See [ADR-0037](../decisions/ADR-0037-managed-user-installation.md)
and the [next-release matrix](NEXT_RELEASE_MATRIX.md).
