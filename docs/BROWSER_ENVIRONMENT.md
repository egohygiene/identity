# Qualified browser and screenshot environment

The approved desktop screenshot is checked through one profile in
[dev/browser/profile.json](../dev/browser/profile.json), shared by the reference
renderer and release smoke workflows. It implements the existing
[ADR-0011](decisions/ADR-0011-accessibility-and-visual-evidence.md) requirement;
automated browser passes do not replace human visual/accessibility review.

## Run the qualified command

On a Docker host, from a checkout:

```bash
python3 scripts/qualify_browser.py \
  --output-directory /tmp/identity-browser-evidence
```

Use a new or empty output directory outside the checkout. The wrapper checks
the approved PNG/hash, frozen Playwright/pnpm versions, immutable image identity
and selected Linux/amd64 configuration before building. It copies the checkout
into a disposable image; the source checkout is not mounted writable. The
browser runs with fixed CI settings, UTC and 1 GiB shared memory. Its network is
disabled except for loopback, where the local static preview/downloads run.
Installation happens separately during the frozen image build.

Preparation first checks free space at the checkout, evidence directory and
observable Docker data root. The current profile requires at least 16 GiB free
with Docker's copying `vfs` driver, or 4 GiB with other drivers. These are
conservative preparation budgets, not guarantees against concurrent writers or
arbitrary filesystem growth. An unobservable daemon store is refused rather
than reported sufficient. Endpoint selection respects `DOCKER_CONTEXT` before
`DOCKER_HOST`; only a local absolute Unix endpoint and absolute observable data
root are measured. A remote/unknown endpoint cannot borrow an identically named
local directory's free-space result. The wrapper reserves 1 MiB for its host receipt
before acquisition so a failed image build can retain a bounded failure record.
That reservation does not guarantee recovery from every storage/I/O failure.

The build forwards existing proxy-variable names without recording their
values. On managed networks needing an additional certificate bundle, use
`--proxy-ca /path/to/ca-bundle.pem`, or set `IDENTITY_BROWSER_PROXY_CA` for a
caller such as the unchanged local workflow. An explicit CLI path takes
precedence; an unset or empty variable leaves the ordinary behavior unchanged.
Missing paths and directories fail before image acquisition. Both forms use
the same regular-file validation and build-only secret transport.
BuildKit mounts this file only during the
font/package installation steps; it is not copied into the image or output
receipt. TLS verification and the exact font/package checksums remain enabled.
The browser runtime still has no external network.

The profile selects the official Playwright 1.62.1 Noble image by OCI digest,
matching the locked test package. Only the recorded Linux/amd64 execution is
qualified by retained evidence. An arm64 Docker engine may emulate this image;
the receipt records that distinction and its actual comparisons must pass.
Other architectures/custom images are not qualified by index availability.

The same command accepts --mode ci for an invocation label; settings, image,
fonts and assertions remain identical. The reference workflow runs CI mode
and also replays the default local entrypoint on its Docker host. That is a
hosted local-entrypoint replay, not proof that this authoring workspace ran
Docker. Whether an authoring workspace has a usable engine must be checked
there; native host tests remain separate evidence.

When replayed through `act`, the host receipt uses `local-act-ci` or
`local-act-local-entrypoint-replay` even though that runner also sets
`GITHUB_ACTIONS=true`. A local workflow replay is not GitHub-hosted CI evidence.
For a transport failure acquiring an exact public action, use the reviewed
[local action mirror procedure](LOCAL_WORKFLOW_REPLAY.md). It preserves the
original workflow pins and separates source acquisition from actual execution.

### Docker image identity

Some Docker engines return the configuration digest as the image ID.
The containerd image store can return the OCI index digest instead. Keep
the inspection receipt intact. When the ID is exactly the pinned index,
the browser and development checks use `docker image save --platform linux/amd64`
to verify the local manifest and config bytes against the registry receipt.
This needs platform-aware Docker and 4 GiB free on the temporary volume.
The export stays in a temporary file and is closed on success or failure.
No layer is extracted. A missing, ambiguous or mismatched subject fails
before the build. Check `config_verification` for the method and verified
digest. The earlier raw ID observation records only a direct comparison.

## Fixed settings and font evidence

The profile fixes locale en-US, timezone UTC, scale 1, light color scheme,
no-preference motion and the 1440×1000 screenshot viewport. The existing
assertion disables animations and captures only the viewport. Chromium's
existing sRGB launch switch is verified. No pixel-threshold relaxation,
max-difference allowance or browser/font package update is introduced to make
a comparison pass.

The base image freezes browser binaries and system libraries. The qualified
image adds the exact Ubuntu Noble fonts-dejavu-core and fonts-dejavu-mono
2.37-8 archives, each checked against its recorded byte count and SHA-256 before
installation. The [font source receipt](evidence/identity-browser-fonts-2026-10-20.json)
retains official package metadata and copyright. Installed package versions and
all eight supplied font files are checked against the profile; intact packages
preserve their license notices. No moving apt font install is used.
Runtime receipts record actual Node, pnpm, Playwright, Chromium/headless-shell
versions and executable hashes; font files and fontconfig configuration hashes;
fc-match substitutions; and representative rendered fonts through Chromium's
platform-font inspection. The fixture declares Inter/system-ui/sans-serif but
does not bundle Inter. Its actual fallback is recorded rather than inferred
from a CSS family name. No font is downloaded while rendering.

## Positive and deliberate-drift proof

Qualification discovers the current E2E checks against the unchanged baseline.
It then changes only disposable built CSS, reruns the original screenshot
assertion and requires a real comparison failure with a fresh diff image.
A timeout or unrelated failure is not accepted as drift detection. The CSS
bytes are restored and the screenshot assertion must pass again. The approved
PNG hash is checked throughout; update-snapshot mode is disabled.

The approved PNG remains SHA-256
53d7d144734ac63ceb730e95c7a39acc47d3fa64c5429f752233978289088543,
last changed by the human baseline commit
[85f650f936950094a608f5c477b9a59d4be29a87](https://github.com/egohygiene/identity/commit/85f650f936950094a608f5c477b9a59d4be29a87).
A deliberate product change requires a human-reviewed visual diff and explicit
baseline update. Qualification never regenerates or approves a baseline.

Receipts, positive/negative/restored reports and diff/actual screenshots go to
the external output directory and CI artifact. Keep durable source-bound
receipts with the PR; temporary CI artifacts alone may expire. See the
[qualification review](reviews/browser-environment-2026-10-20.md) and
[dated runtime receipt](evidence/identity-browser-environment-2026-10-20.json).

## Development, refresh and rollback

Ordinary renderer unit/public-build checks remain separate from the qualified
browser environment. Raw pnpm test:e2e or an existing development image can be
used diagnostically, but host fonts/browser libraries may differ. Use the
qualified command for approved-baseline evidence; do not repair host mismatches
by relaxing tolerance or replacing the PNG.

Maintainers refresh Playwright/package locks, image/profile and a new dated
registry receipt together in a reviewed PR. Record immutable upstream source,
selected manifest/config identity and raw digest verification; update the
profile's registry pointer. Re-run both entrypoints and deliberate-drift proof,
inspect runtime/font changes and preserve the existing PNG unless humans
explicitly approve a product/baseline change. Git retains the previous profile,
locks and evidence for rollback.

The browser Dockerfile reuses image-provided Corepack, with the repository's
existing pinned 0.34.6 fallback if absent, and installs frozen dependencies.
It is separate from the portable development add-on; custom development bases
and their ownership/trust responsibilities remain in
[DEVELOPMENT.md](DEVELOPMENT.md). Broader standalone/Make/Task/Docker setup
coverage stays #82; final documentation reconciliation stays #83.
# Current-suite integration checkpoint

PRs #129 and #130 are merged. Integrating the parked #123 source now requires
**nine** positive Chromium cases: the six original renderer cases plus
foundations, presentation and complete-kit cases. Both producer and receipt
verification retain the exact required positive count, deliberate screenshot
failure, restored pass, zero skips and zero retries. The approved screenshot,
image/font pins and dated six-case receipts below are unchanged.

This is source integration only. The historical receipts do not qualify this
combined source; the nine-case replay and actual local Docker proof remain
deferred under #80/#70. No new browser/Docker test execution is claimed.
