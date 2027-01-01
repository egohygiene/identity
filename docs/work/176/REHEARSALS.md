# Rehearse adoption before choosing a release

The [audit roadmap](ROADMAP.md) separates source checks from approval,
official downloads and recovery. Use the exact candidate SHA from the
[read-only pull request jobs](../../../.github/workflows/adoption-rehearsal.yml).
Each job runs from a fresh checkout. The browser also runs through the
existing renderer and release checks on the integrated tree.

## Installation and local packages

Run these from a clean candidate checkout with Python 3.11+ and the pinned
Rust toolchain. Both Mac checkouts must be trusted. Use the exact
[pilot](../../consumers/MAC_PILOT.md) revision in a separate sibling directory.

```sh
python3 -I tests/probes/native_install.py ../pilot
```

The command builds both revisions in temporary storage. On Intel the current
installer builds both exact sources because the historical probe can reject
an absent ARM capability key. The log records each installer revision.
The probe checks the
installer receipt, doctor, installed self-test, rollback, reactivation and
uninstall. On failure, stop at the reported operation. Recheck host,
translation, free space, Python and Rust, then repeat with fresh directories.
The test owns its temporary prefix only. Keep an existing installation and
any file that prevented its removal intact.

For a local archive, use the host triple from the [target plan](../../../release/targets.json).
Set `SPDX_FILE` to a fresh SPDX JSON scan of this checkout and build workspace
from the same source. The workflow uses the existing pinned Anchore action.

```sh
cargo fetch --locked
cargo build --locked --release --target "$TRIPLE"
python3 -I tests/probes/archive_rehearsal.py "$TRIPLE" "$SPDX_FILE"
```

The log includes target counts, scan gaps, inventory hashes and the extracted
binary result. Compare two packages with identical binary and scan inputs.
A separate build may have different timestamps, paths or scan identifiers.
A scan match by name and version does not settle notice obligations. Keep any
unresolved component, missing platform or failed smoke check out of the
shipping claims. See [candidate acceptance](../../releases/CANDIDATE_ACCEPTANCE.md).

## Rendered downloads

Run `python3 scripts/qualify_browser.py --output-directory /absolute/new/path`
on the documented Docker host. The isolated public check serves a local
`/brand-kit/` path. Read `public-kit.json`, the two viewport captures and
`host-qualification.json` alongside the original fixture comparison. The
`identity-review-only.zip` file contains the verified kit after restoration.
It excludes the live Decisions and Intelligence routes. This archive alone
cannot serve as a complete production rollback. A
missing link, changed file, focus failure or accessibility violation fails
the run. Keep the original visual baseline intact. Check copy and actual
deployment routes separately before approving publication.

## Public dependency and consumer checks

`python3 -I tests/probes/check_public_locks.py` sends only the public
registry names, ecosystems and pinned versions from the three lockfiles to
OSV. Record gaps and review any matches before proceeding. Review GitHub
alerts separately and keep restricted information private.

On native Linux x86-64 GNU, use the release-mode executable from the build
above. The probe downloads v1.0.0, verifies its pinned digest and fetches
only the four frozen public consumer revisions. It never invokes consumer
scripts or writes to a remote.

```sh
python3 -I tests/probes/consumer_pins.py "target/$TRIPLE/release/identity"
```

Compare the previous passing pair, expanded input refusal and new source
trial. The final check switches between intact disposable snapshots. A real
consumer update still needs its own reviewed commit, released binary,
helper hashes, edited-output rejection and verified revert.
