---
schema: egohygiene.architecture-decision/v1
id: ADR-0037
title: Manage pinned Identity candidates in a closed user-owned prefix
status: proposed
date: "2026-12-07"
decision_scope: repository
visibility: public
owners: [egohygiene/identity]
issue: https://github.com/egohygiene/identity/issues/176
pull_request: null
related: [ADR-0019, ADR-0036, "egohygiene/realm#ADR-0001", "egohygiene/holon#ADR-0005"]
supersedes: []
superseded_by: []
affected_repositories: [egohygiene/identity]
affected_contracts: []
implementation_status: in_progress
evidence:
  - type: documentation
    url: https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/docs/releases/NEXT_RELEASE_MATRIX.md
    description: The current release plan separates pinned source candidates, actual published downloads, runtime prerequisites and native lifecycle qualification.
  - type: documentation
    url: https://github.com/egohygiene/identity/blob/d837acae77943019694944f65a53ee92a5884b70/docs/decisions/ADR-0019-immutable-release-contract.md
    description: Existing immutable releases remain unchanged; later code cannot replace historical v1.0.0 artifacts.
approval: null
exceptions: []
---

# ADR-0037: Manage pinned Identity candidates in a closed user-owned prefix

## Context

The next practical acceptance step is trying the current Identity implementation
on the maintainer's MacBook. Historical v1.0.0 supplies only a Linux archive;
there is no newly published Mac binary to download. Prebuilt users should not
need Rust, Node or browser development tools. Current v1 initialization and
source preflight still need a trusted Python 3.11+ interpreter.

Realm owns broader environment acquisition and canonical capability profiles.
Holon owns repository scaffolding and reversible generated-file materialization.
Neither boundary makes Identity a generic workstation installer, runtime
bootstrapper or repository source owner.

## Decision

Propose a thin Identity-owned prefix manager with explicit pinned `install`
and `source` routes, `doctor`, `rollback` and `uninstall`. The initial
managed lifecycle adapter is POSIX macOS/Linux; native Windows management and
qualification remain explicit follow-up work.

The published route selects a host target, immutable version and caller-pinned
full source commit. It checks real downloaded SHA256SUMS, the closed release
manifest, package receipt and the existing fixed archive/member verifier before
writing. HTTPS and checksums provide transport/integrity evidence; this does not
invent an independently verified publisher signature or native support.

The source candidate route requires an exact clean tracked Git commit and its
independently pinned full Git tree object. An independently supplied Git tar
archive SHA-256 is an optional additional check. Record the observed archive
SHA-256 separately from any expected digest. Verify its exact regular-file inventory, executable bits and Git blob object
hashes against the pinned tree; refuse export-ignore/export-subst effects from
local Git attributes. Build only that verified tracked snapshot in a fresh
sandbox, using its pinned existing Rust toolchain and
locked Cargo resolution. Keep Cargo's download/build cache scoped to that
sandbox. Do not silently install Rust, Python, a package manager or a linker.

Use a fresh user-owned prefix, immutable hash-bound version directories and
relative owned pointers. Validate the closed inventory and unchanged bytes
before upgrade, rollback or uninstall. Retain prior versions for explicit
rollback. Refuse extra files, changed files, unexpected links and unowned
prefixes. Switch the current pointer atomically within the prefix. The supported
filesystem profile is serialized and user-owned; it is not a sandbox against
a hostile process concurrently mutating the same directories.

Normal durable payloads, receipts and retained versions default to
`$XDG_DATA_HOME/identity` (fallback `$HOME/.local/share/identity`), rather than
a cache or ad hoc home directory. The explicitly disposable repository pilot
uses `.cache/identity/pilot`, with reports alongside at `.cache/identity/checks`.
Do not own the shared `.cache/identity` container, which may hold compiler state.

Resolve the prefix from explicit CLI, nonempty `IDENTITY_INSTALL_PREFIX`,
explicit `--config`/`IDENTITY_INSTALL_CONFIG`, user XDG configuration, then
the XDG data default. Configuration is bounded regular UTF-8 TOML with exactly
`schema = "identity.install-config/v1"` and `[install].prefix`. Relative
configuration prefixes use the selected file's directory; CLI/env prefixes use
cwd. Ignore relative XDG values. Never discover project configuration implicitly,
especially during rollback/uninstall. A higher prefix short-circuits lower
files; missing/malformed selected files fail. Trust pins and executable runtime
selection do not come from this location-only configuration.

Installation may create missing parent containers privately after candidate
preflight. Existing ancestor permissions/ownership are not changed or adopted;
no parent is deleted on failure, rollback or uninstall. Closed prefix ownership
and no-clobber semantics stay intact. There is no automatic migration from the
earlier draft's home-directory location.

The installed executable's `doctor` and `self-test` operate without its source
checkout. Self-test uses an embedded canonical synthetic fixture, the actual
running binary and a fresh caller-selected output directory. It records scoped
results and preserves source approvals as synthetic fixture data; it cannot
supply real project creative approval, platform qualification or release
publication.

## Alternatives considered and rejected

- Install directly over a global PATH binary: conflicts with user/package-manager
  ownership and gives no reliable retained rollback point.
- Automatically bootstrap generic runtimes: expands Identity into Realm's
  environment concern and hides v1 prerequisites.
- Publish a new release before the Mac trial: confuses candidate acceptance with
  delivery and risks representing unqualified artifacts as supported.
- Treat historical Linux v1.0.0 as current multi-platform delivery: contradicts
  its immutable artifact inventory.
- Discover cwd/project installation configuration automatically: it could redirect
  management based on the invocation directory; require explicit selection.
- Put normal durable installs in a cache: cleanup may remove receipts and retained
  rollback versions; keep that storage choice explicit for a disposable pilot.
- Use an unqualified Windows symlink/copy shim: postpone that adapter until its
  actual ownership, native execution and lifecycle behavior can be demonstrated.

## Consequences and tradeoffs

A pinned candidate can be installed and removed without sudo or shell-profile
changes. Repeated trials retain inspectable provenance and rollback bytes.
Source candidates require more local tools and time than a future qualified
prebuilt archive. The initial prefix manager requires Python 3.11+ itself;
that prerequisite is explicit and separate from which CLI commands use Python.

No static target row becomes green because installation code exists. Native
execution, minimum OS/libc, runtime failure behavior, downloaded install,
upgrade/rollback, signing and public availability require their own evidence.
A user can invoke the absolute installed binary or choose their own PATH change.
Cache cleanup can remove the disposable pilot and its receipts; durable defaults
use XDG data. Newly created parent containers remain after uninstall because
removing them would expand the owned-prefix boundary.

## Implementation and evidence links

The proposed manager lives at [scripts/install_identity.py](../../scripts/install_identity.py).
It reuses the existing release target, package and bundle readers, rather than
introducing a parallel archive/version contract. The CLI doctor and self-test
are companion implementation work. Tests and actual candidate evidence must
name their source; authoring this ADR does not establish successful execution.

The decision-impact authoring skill was read directly from Aether
`dc8a16851f452763ef4f7fbe4bf057d4500b1921`,
`create-decisions-document` v2.1.0, with the repository-selected Hygiene
policy 1.2.0. The record remains proposed with no invented approval.

## Replacement or exit strategy

Keep the immutable historical release route. A later qualified package manager
can consume the same release archives while owning its separate installation
paths. Do not adopt, rewrite or remove files owned by that manager. Preserve
existing prefix receipts and retained versions when evolving the state format;
unsupported state versions fail with a migration diagnostic.

## Follow-up work

Complete the current source-bound installer/doctor/self-test checks, then obtain
the actual MacBook trial. Under #98/#116/#176, separately qualify new release
targets and channel lifecycles, select a successor version and immutable release,
and publish only within the existing reviewed release boundary. Native Windows
management, external package channels and broader runtime acquisition remain
separate work.
