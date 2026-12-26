# Install the current source candidate

This is the shortest path to trying Identity before a compatible successor
release is published. Use the exact source below; the historical `v1.0.0`
download lacks the initializer, doctor and self-test.

Candidate commit: `89ea6aa8554723c229b1eb6017ffa9da3a2e6247`.
Git tree: `5fb825f78556a29965dfd34cb89308ffec0f61b3`.
This is a review candidate, not a new release or a fleet rollout.
Its package version remains `1.0.0`; retain source and executable hashes.
This page supplies the trial commands for that existing snapshot; the snapshot's
bundled documentation can name the preceding checkpoint.

The [December 24 rehearsal](../work/176/ADOPTION_READINESS_2026-12-24.md)
qualifies native Linux x86_64 source installation, installed self-test and five
real consumer lifecycles. macOS uses the same source installer but still needs
the [native Mac trial](MAC_PILOT.md). Windows managed installation is pending.

## Install in a fresh checkout

Use an existing trusted Python 3.11+, Git, Rustup and native linker. On macOS,
Apple's Command Line Tools must be available through `xcrun --find clang`.
Source installation downloads the locked Cargo dependencies into a temporary
private build. The installed CLI needs Python for v1 initialization/preflight;
ordinary use needs no Rust, Node, pnpm, Task or browser.

Run these in one terminal. The clone directory and installation prefix must be
new. The toolchain command selects an exact version without changing Rust's
global default.

```sh
export IDENTITY_PYTHON="$(command -v python3)"
"$IDENTITY_PYTHON" -I -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ required"'
rustup toolchain install 1.97.1 --profile minimal

git clone --no-checkout https://github.com/egohygiene/identity.git identity-source-89ea6aa &&
cd identity-source-89ea6aa &&
git checkout --detach 89ea6aa8554723c229b1eb6017ffa9da3a2e6247 &&
export IDENTITY_INSTALL_PREFIX="$PWD/.cache/identity/pilot" &&
"$IDENTITY_PYTHON" -I scripts/install_identity.py source \
  --repository-root . \
  --source-commit 89ea6aa8554723c229b1eb6017ffa9da3a2e6247 \
  --source-tree 5fb825f78556a29965dfd34cb89308ffec0f61b3 \
  --prefix "$IDENTITY_INSTALL_PREFIX"
```

The installer verifies the exact tree, every exported member and executable
mode, then builds the verified snapshot with its pinned toolchain. It refuses
changed tracked source or an unmanaged prefix. It records the source, archive
and binary hashes and leaves shell profiles unchanged. See
[installation](../releases/INSTALLING.md) for explicit settings and XDG defaults.

## Check the installed tool

```sh
"$IDENTITY_PYTHON" -I scripts/install_identity.py doctor \
  --prefix "$IDENTITY_INSTALL_PREFIX" &&
"$IDENTITY_INSTALL_PREFIX/bin/identity" doctor --format json &&
(umask 077; mkdir -p .cache/identity/checks) &&
IDENTITY_CHECK_PARENT="$(mktemp -d "$PWD/.cache/identity/checks/run.XXXXXX")" &&
"$IDENTITY_INSTALL_PREFIX/bin/identity" self-test \
  --output-directory "$IDENTITY_CHECK_PARENT/result"
```

Expect 18 checks and 14 synthetic output files. Retain
`result/self-test-report.json`; it binds the actual executable and host.
These checks leave real project source alone and do not approve artwork.

## Use it in another project

For a project with reviewed v1 `.identity/` source, set its absolute path and
run the same installed executable:

```sh
export IDENTITY_CONSUMER="/absolute/path/to/project"
"$IDENTITY_INSTALL_PREFIX/bin/identity" v1-generate \
  --repository-root "$IDENTITY_CONSUMER" &&
"$IDENTITY_INSTALL_PREFIX/bin/identity" v1-verify \
  --repository-root "$IDENTITY_CONSUMER"
```

For a new identity, follow [v1 initialization](V1_INITIALIZATION.md) and the
[authoring worksheet](AUTHORING.md). The explicit `v1-init` command prepares a
separate review candidate; missing facts stay incomplete. `init` and `validate`
remain the legacy v0 commands. The [adoption guide](ADOPTION.md) covers source,
profiles, approvals and optional outputs.

Generated-file drift requires inspection and an explicit owner decision;
verification does not overwrite it. Use the same repository/output root for
[inspection and recovery](RECOVERY.md). Installed-prefix
[rollback and uninstall](../releases/INSTALLING.md) are separate from generated
asset recovery. A project-local installation lives inside its source checkout;
keep that checkout while using it, or select a durable prefix when installing.
