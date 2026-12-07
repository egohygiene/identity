# Try the Identity candidate on your MacBook

This is a **source candidate**, not a newly published release. The December 7
cloud executor failed startup; these new changes have not compiled or run here.
Use the disposable trial first and send back its report before adopting it in
a real project. The [installer guide](../releases/INSTALLING.md) explains the
owned-prefix lifecycle.

The commands pin functional source **d74d2cafdad80bc43531dc7d110924e5aef3b013**
and Git tree **387eaeed6737a905a1979989aee4d383071963be**.
This guide is a later documentation commit, so it can name the source without
a circular self-pin. The package still reports version `1.0.0`; source commit and
binary SHA-256 distinguish this candidate from the historical `v1.0.0` release.

## 1. Check prerequisites

Use a native Terminal and native Python: Apple Silicon and Intel are detected
separately; translated Rosetta execution is refused by the installer.

You need Git, Apple's Command Line Tools, Python 3.11+ and Rustup with the exact
Rust 1.97.1 toolchain. A source build downloads locked Cargo dependencies.
The installed CLI does not need Rust, Node, Task or a browser; its v1 preflight
and initialization still need Python 3.11+.

Check your existing tools:

```sh
git --version
xcrun --find clang
python3 --version
rustup --version
```

If Command Line Tools are missing, run `xcode-select --install`, finish Apple's
installer, and reopen Terminal. If you already use Homebrew and are missing
Python or Rustup, install only the missing formula:

```sh
brew install python@3.13
brew install rustup
export PATH="$(brew --prefix rustup)/bin:$(brew --prefix python@3.13)/libexec/bin:$PATH"
```

Homebrew is optional; an existing trusted Python/Rustup works. The installer
does not install or change these tools for you. Select the interpreter and
install the exact toolchain without changing Rust's global default:

```sh
export IDENTITY_PYTHON="$(command -v python3)"
"$IDENTITY_PYTHON" -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ required"'
rustup toolchain install 1.97.1 --profile minimal --component rustfmt --component clippy
```

If your trusted interpreter has a different path, export that absolute path as
`IDENTITY_PYTHON` instead. Keep that selection for installation and testing.

## 2. Install the pinned candidate

Run from a folder where you want the new checkout. The new clone name refuses
an existing destination; choose a different new name if repeating the trial.
The user prefix is separate from your real repositories.

```sh
git clone --no-checkout https://github.com/egohygiene/identity.git identity-mac-pilot-d74d2caf &&
cd identity-mac-pilot-d74d2caf &&
git checkout --detach d74d2cafdad80bc43531dc7d110924e5aef3b013 &&
"$IDENTITY_PYTHON" -I scripts/install_identity.py source \
  --repository-root . \
  --source-commit d74d2cafdad80bc43531dc7d110924e5aef3b013 \
  --source-tree 387eaeed6737a905a1979989aee4d383071963be \
  --prefix "$HOME/.identity-pilot"
```

The first build may take several minutes. It uses a temporary build directory,
isolated Cargo cache and locked dependencies, then checks the exact executable
before activating it. The commit, tree, exported file set, executable modes
and Git blob bytes are verified; the archive SHA-256 is recorded as observed
provenance. No expected archive digest is invented.

An unowned prefix or modified managed file is a refusal, not an invitation to
force overwrite. The source checkout must stay at that exact clean tracked
revision. No sudo, shell-profile changes or global Rust default changes occur.

## 3. Run the installed checks

From the retained checkout:

```sh
"$HOME/.identity-pilot/bin/identity" --version &&
"$IDENTITY_PYTHON" -I scripts/install_identity.py doctor --prefix "$HOME/.identity-pilot" &&
IDENTITY_CHECK_PARENT="$(mktemp -d -t identity-check)" &&
"$HOME/.identity-pilot/bin/identity" self-test --output-directory "$IDENTITY_CHECK_PARENT/run" &&
printf 'Self-test report: %s\n' "$IDENTITY_CHECK_PARENT/run/self-test-report.json"
```

The report path is printed locally. `doctor` reports the actual binary hash and
selected interpreter. The self-test runs 18 checks on that exact executable:
legacy v0 initialization/validation, separate incomplete v1 review preparation,
fictional valid-source import, v1 generation/verification, missing-runtime
refusal, drift refusal and controlled fixture restoration, repeated output
equality, unrelated-file preservation and Python-free inspect/no-op recovery.
It never creates real creative approvals or adopts source in your projects.
An idle recovery check does not qualify a simulated crash or disconnect.

The self-test requires a new destination under an existing parent and retains
its synthetic files/report. On POSIX the root is private mode 0700. The report
omits absolute paths and child logs; it records exact binary/source/output
hashes and observed OS/Python/process architecture. It is evidence for the
observed machine and commands, not a green support row for all macOS versions.

Send back `self-test-report.json` and the doctor JSON. If installation fails,
send the failing command and relevant error text with local paths redacted;
keep the prefix/source until we inspect the failure.

## Optional: inspect the real approved Identity source

This operates only on the disposable clone, using a separate generated root:

```sh
"$IDENTITY_PYTHON" -I scripts/validate_identity.py --repository-root . --format json --snapshot &&
"$HOME/.identity-pilot/bin/identity" v1-generate --repository-root . --output-root generated/identity-mac-pilot &&
"$HOME/.identity-pilot/bin/identity" v1-verify --repository-root . --output-root generated/identity-mac-pilot
```

These new source checks have not run here. Report any rejection without adding
approvals or deleting existing files. This separate output root preserves the
legacy artwork and does not prove default-path legacy adoption, actual public
downloads or deployed release acceptance. The complete
[source/release checklist](../releases/CANDIDATE_ACCEPTANCE.md) remains separate.

## Optional: Task shortcuts and developer checks

Task is optional. The pinned checkout includes wrappers for the same commands:

```sh
task identity:install -- --source-commit d74d2cafdad80bc43531dc7d110924e5aef3b013 --source-tree 387eaeed6737a905a1979989aee4d383071963be --prefix "$HOME/.identity-pilot"
task identity:doctor -- --prefix "$HOME/.identity-pilot"
task identity:self-test -- --output-directory "$HOME/Downloads/identity-task-check"
```

Do not repeat installation merely to test the wrapper after the same candidate
is already installed; duplicate candidate state is refused. The self-test
destination must be new. All four manager wrappers honor `IDENTITY_PYTHON`;
the self-test wrapper honors`IDENTITY_BINARY` (defaulting to the pilot binary).

If you want to run the source checks as well:

```sh
cargo +1.97.1 fmt --all -- --check &&
cargo +1.97.1 clippy --locked --all-targets --all-features -- -D warnings &&
cargo +1.97.1 test --locked &&
"$IDENTITY_PYTHON" -I -m unittest discover -s tests -p 'test_self_test_identity.py' -v &&
"$IDENTITY_PYTHON" -I -m unittest discover -s tests -p 'test_install_identity.py' -v &&
"$IDENTITY_PYTHON" -I -m unittest discover -s tests -p 'test_identity_source_confinement.py' -v
```

These are prepared checks, **NOT RUN** in this session. The renderer/full
repository qualification and existing bundle/archive checks are additional
release work; the short pilot is deliberately smaller.

## Rollback or uninstall

Keep this exact reviewed checkout for management commands. After installing a
later candidate into the same prefix, reactivate its retained predecessor:

```sh
"$IDENTITY_PYTHON" -I scripts/install_identity.py rollback --prefix "$HOME/.identity-pilot"
```

The first installation has no predecessor, so rollback then refuses safely.
To remove the unchanged owned prefix:

```sh
"$IDENTITY_PYTHON" -I scripts/install_identity.py uninstall --prefix "$HOME/.identity-pilot"
```

Uninstall does not remove the source clone or self-test directory. It refuses
extra files, changed payloads and unexpected links. Keep personal work outside
the managed prefix.

A successful Mac trial is the next evidence checkpoint. Selecting/tagging the
successor, qualified official downloads and other native cohorts, signing/
minimum-OS proof, live-site rollback and real released Mantle adoption remain
under [#98](https://github.com/egohygiene/identity/issues/98);
[#116](https://github.com/egohygiene/identity/issues/116) closes last.
