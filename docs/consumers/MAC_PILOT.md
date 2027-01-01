# Try Identity on your MacBook

This source candidate keeps the pilot in the checkout at
`.cache/identity/pilot` and test results at `.cache/identity/checks`.
Both sit under the repository's existing ignored cache directory.
The installer owns only the `pilot` leaf; compiler state and test results
are separate siblings.

Trial source: **89ea6aa8554723c229b1eb6017ffa9da3a2e6247**. Git tree: **5fb825f78556a29965dfd34cb89308ffec0f61b3**.
These commands name an existing source snapshot from a later documentation
commit. The pinned snapshot contains earlier documentation; this page supplies
the current trial commands. The package still reports version `1.0.0`; use the source and executable
hashes to distinguish it from the historical release.

The [current Linux rehearsal](../work/176/ADOPTION_READINESS_2026-12-24.md)
passes source installation, installed self-test and five real consumer
lifecycles at this pin. [Native Apple Silicon rehearsal](https://github.com/egohygiene/identity/actions/runs/53102847847/job/164439471022)
passed the installation step on macOS 15.8.3 with Python 3.12.10, Rust
1.97.1, doctor and 18 installed checks. Archive inventory failed in a
separate step on that first run. See [#197](https://github.com/egohygiene/identity/issues/197)
for current results. This is a disposable source trial only.

On Intel Macs, the historical installer can reject an absent ARM capability
key. Use [the two-checkout rehearsal](../work/176/REHEARSALS.md) from the
current source to build the pinned tree with the updated host check. It
requires positive Intel CPU evidence and still rejects translated processes.

## Prerequisites

Use a native Terminal/Python, outside Rosetta. You need Git, Apple's Command
Line Tools, Python 3.11+ and Rustup with the exact Rust 1.97.1 toolchain.
The initial source build downloads locked Cargo dependencies; the installed
CLI needs Python for v1 initialization/preflight but does not need Rust, Node,
Task or a browser.

```sh
git --version
xcrun --find clang
python3 --version
rustup --version
```

If Apple's tools are missing, run `xcode-select --install` and finish that
installer. If you use Homebrew and need Python/Rustup, install only the missing
formula, then select those executable directories:

```sh
brew install python@3.13
brew install rustup
export PATH="$(brew --prefix rustup)/bin:$(brew --prefix python@3.13)/libexec/bin:$PATH"
```

An existing trusted installation also works. Select Python and install the
exact toolchain without changing Rust's global default:

```sh
export IDENTITY_PYTHON="$(command -v python3)"
"$IDENTITY_PYTHON" -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ required"'
rustup toolchain install 1.97.1 --profile minimal --component rustfmt --component clippy
```

A different trusted Python can be selected by exporting its absolute executable
path as `IDENTITY_PYTHON`.

## Install and test

Run this from the directory where you want the new checkout. The clone name
must be new; choose another name if you already have it.

```sh
git clone --no-checkout https://github.com/egohygiene/identity.git identity-mac-pilot-89ea6aa &&
cd identity-mac-pilot-89ea6aa &&
git checkout --detach 89ea6aa8554723c229b1eb6017ffa9da3a2e6247 &&
export IDENTITY_INSTALL_PREFIX="$("$IDENTITY_PYTHON" -I -c 'import os; from pathlib import Path; path=Path(os.environ.get("IDENTITY_INSTALL_PREFIX") or ".cache/identity/pilot").expanduser(); print(path.parent.resolve(strict=False) / path.name)')" &&
"$IDENTITY_PYTHON" -I scripts/install_identity.py source \
  --repository-root . \
  --source-commit 89ea6aa8554723c229b1eb6017ffa9da3a2e6247 \
  --source-tree 5fb825f78556a29965dfd34cb89308ffec0f61b3 \
  --prefix "$IDENTITY_INSTALL_PREFIX"
```

The first build may take several minutes. The installer checks the full
commit/tree and exported member bytes/modes before a private locked build.
Only verified payloads activate the managed prefix; missing parent directories
are created without changing or adopting existing ancestors.
The archive SHA-256 is observed provenance, not an invented expected digest.
No shell profile, global Rust default or sibling tool is changed.

Keep the same Terminal and checkout for these checks:

```sh
"$IDENTITY_INSTALL_PREFIX/bin/identity" --version &&
"$IDENTITY_PYTHON" -I scripts/install_identity.py doctor --prefix "$IDENTITY_INSTALL_PREFIX" &&
IDENTITY_CHECK_ROOT="$("$IDENTITY_PYTHON" -I -c 'import os; from pathlib import Path; print(Path(os.environ.get("IDENTITY_CHECK_ROOT") or ".cache/identity/checks").expanduser().resolve(strict=False))')" &&
(umask 077; mkdir -p "$IDENTITY_CHECK_ROOT") &&
IDENTITY_CHECK_PARENT="$(mktemp -d "$IDENTITY_CHECK_ROOT/run.XXXXXX")" &&
"$IDENTITY_INSTALL_PREFIX/bin/identity" self-test --output-directory "$IDENTITY_CHECK_PARENT/result" &&
printf 'Self-test report: %s\n' "$IDENTITY_CHECK_PARENT/result/self-test-report.json"
```

The self-test runs 18 checks against that exact executable with synthetic
consumers: v0 initialization/validation, incomplete v1 review preparation,
valid fictional source import/generation/verification, missing-runtime and
drift refusal, controlled fixture restoration, repeat output equality,
unrelated-file preservation, and Python-free inspect/no-op recovery.
It does not approve or adopt real project source, rebuild, upload, or use a
paid provider. An idle recovery test is not crash/disconnect qualification.

Send back doctor JSON and `self-test-report.json`. The report omits absolute
paths/child logs and retains exact binary/source/output hashes plus observed
OS/Python/process architecture. If a command fails, retain the run and report
the command/error with local paths redacted.

## Settings and XDG

| Setting | Purpose |
| --- | --- |
| `--prefix` | Explicit installation directory; highest precedence |
| `IDENTITY_INSTALL_PREFIX` | Environment override for installation and pilot Task commands |
| `--config FILE` / `IDENTITY_INSTALL_CONFIG` | Explicit selection of a declarative installer TOML file |
| `XDG_CONFIG_HOME` | User config directory; fallback `~/.config` |
| `XDG_DATA_HOME` | Durable user-wide installation base; fallback `~/.local/share` |
| `IDENTITY_PYTHON` | Trusted Python interpreter used by v1 commands and wrappers |
| `IDENTITY_CHECK_ROOT` | Pilot check-results parent; default repo `.cache/identity/checks` |
| `IDENTITY_BINARY` | Optional self-test Task executable override |

For the direct installer, prefix resolution is explicit CLI > nonempty
environment prefix > selected config > XDG data default.
Config selection is `--config`, then `IDENTITY_INSTALL_CONFIG`, then
`$XDG_CONFIG_HOME/identity/install.toml`. No working-directory/project config
is discovered automatically. Relative XDG base values are ignored as required
by XDG; relative config prefix values are based on that file's directory.

The small config contract is:

```toml
schema = "identity.install-config/v1"

[install]
prefix = "../../.cache/identity/pilot"
```

For example, that relative prefix works when the file is explicitly selected
at `.config/identity/install.toml` inside this repository. The file is not
created or loaded automatically by the pilot commands. No shell code or
environment interpolation is executed in TOML, and source/version/tree trust
pins remain explicit CLI inputs.

Without a prefix override/config, ordinary user-wide installations default to
`$XDG_DATA_HOME/identity` (or `~/.local/share/identity`).
A durable installed binary and its receipts belong in XDG data; this disposable
pilot deliberately chooses a project-local cache instead.
The local pilot commands explicitly select their prefix, so an unrelated
global config cannot redirect them.

For twelve-factor-style per-run settings, export an absolute
`IDENTITY_INSTALL_PREFIX` or `IDENTITY_CHECK_ROOT`, or pass explicit flags.
An already-exported value wins over the documented default. No config file is
needed. The `pilot` install must stay separate from its sibling check results.

## Task shortcuts

Task is optional. From the pinned checkout:

```sh
task identity:install -- --source-commit fadfdf9436e39dd9d59222784bbafe39bd791837 --source-tree 5dc82b015729ee7a954746749b6236d82d0a7ec4
task identity:doctor
task identity:self-test
```

Run install only once for the same candidate; duplicates are refused.
The no-argument self-test Task creates a fresh cache run and prints its report
path. Explicit self-test arguments are forwarded instead:

```sh
task identity:self-test -- --output-directory /existing/parent/new-run
```

All manager Tasks explicitly choose the local pilot prefix, honor the
environment override, and let a later `--prefix` argument override it.
Use the direct installer without a CLI/env prefix when selecting a prefix
through config. Task commands run from the Taskfile's repository root.

## Optional real-source and developer checks

These operate on the disposable clone. A separate nonreserved generated root
preserves legacy artwork:

```sh
"$IDENTITY_PYTHON" -I scripts/validate_identity.py --repository-root . --format json --snapshot &&
"$IDENTITY_INSTALL_PREFIX/bin/identity" v1-generate --repository-root . --output-root generated/identity-mac-pilot &&
"$IDENTITY_INSTALL_PREFIX/bin/identity" v1-verify --repository-root . --output-root generated/identity-mac-pilot
```

Do not add approvals or remove existing files to bypass a rejection.
Full default-path/legacy preservation and actual download/publication evidence
remain in the [candidate checklist](../releases/CANDIDATE_ACCEPTANCE.md).

```sh
cargo +1.97.1 fmt --all -- --check &&
cargo +1.97.1 clippy --locked --all-targets --all-features -- -D warnings &&
cargo +1.97.1 test --locked &&
"$IDENTITY_PYTHON" -m unittest discover -s tests -p 'test_install_identity.py' -v &&
"$IDENTITY_PYTHON" -m unittest discover -s tests -p 'test_self_test_identity.py' -v &&
"$IDENTITY_PYTHON" -m unittest discover -s tests -p 'test_identity_source_confinement.py' -v
```

These checks are prepared, NOT RUN. Full renderer/browser/archive/zipapp
qualification and the audit residuals remain additional work.

## Rollback and uninstall

Keep the reviewed checkout and selected prefix. After a later candidate
installation, reactivate its retained predecessor:

```sh
"$IDENTITY_PYTHON" -I scripts/install_identity.py rollback --prefix "$IDENTITY_INSTALL_PREFIX"
```

The first install has no predecessor and refuses rollback safely. Remove only
the unchanged owned pilot with:

```sh
"$IDENTITY_PYTHON" -I scripts/install_identity.py uninstall --prefix "$IDENTITY_INSTALL_PREFIX"
```

The manager preserves the checkout, parent cache directories, sibling compiler
state and check results. It refuses changed managed files, extras or unexpected
links. Existing older home-prefix installations are not moved or deleted.

A successful Mac trial is the next checkpoint. Remaining audit repairs,
successor/cohort qualification, actual release/install/site and released-Mantle
acceptance stay under [#176](https://github.com/egohygiene/identity/issues/176),
[#98](https://github.com/egohygiene/identity/issues/98) and
[#116](https://github.com/egohygiene/identity/issues/116).
