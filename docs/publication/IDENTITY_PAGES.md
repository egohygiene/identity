# Identity public publication surfaces

## Actual publication and reviewed predecessor refresh — 2026-12-09

PR #188's actual main `8ba5f5a791c901ebb5e5996a7c2e85d34fd3b8cd`
completed [publisher 48255990095/1](https://github.com/egohygiene/identity/actions/runs/48255990095)
successfully. Its native receipt and all 85 public HTTPS files were independently
verified; the retained historical predecessor contained 62 exact files. Actual
browser navigation from the organization directory through Identity overview
and Work returned with repository/view context intact. Native icon and manifest
bytes matched the retained publication.

The later manual seed [48257465223/1](https://github.com/egohygiene/identity/actions/runs/48257465223/attempts/1)
deployed, then failed on a single dashboard response containing the prior
digest. Subsequent independent observations matched all 85 new bytes. Its
whole-run rerun then failed before deployment: original-attempt provider
artifacts returned HTTP 404 despite their previously observed January 8
expiration. These distinct failures remain preserved; neither attempt supplies
an eligible seed baseline.

The [exact reviewed native inputs](../../publication/recovery/prior-native-48257465223-1/README.md)
repair only this current deployed point. Hash-pinned original baseline,
binding and proof from the authenticated retained `5fac84e5` ZIP allow fresh
canonical-byte retention at the original native verification epoch. Actual
successful-Deploy lineage, exact served manifest, immutable ancestry/source
epoch, release binding, full native inventory and the Brand Kit guard remain
mandatory. The provider object is labeled deleted and the ZIP not downloaded
now. The original bootstrap and ordinary later handoff admission stay intact.

Separately, live verification has 36 finite passes at the existing five-second
interval within the unchanged 180-second absolute budget. Every pass retains
manifest-first and full inventory/hash checks; the report keeps its first
failure even if later exact bytes pass. Source freshness, TLS, control-file
and publication guards remain unchanged. This source still needs a fresh
root-owned publication and wholly successful manual seed. Use a new dispatch;
do not rerun the failed producer or reuse its baseline. See the [dated review](../evidence/identity-prior-refresh-2026-12-09.json).

## Current Intelligence recovery checkpoint — 2026-12-09

This initial checkpoint predates the actual publication and refresh above;
its original source proof and historical facts remain separately dated.

The served predecessor is publisher `69d55c1caaa5b3959ed2ffdbbcd1fd69357d87dc`
from successful [run 39126442617/1](https://github.com/egohygiene/identity/actions/runs/39126442617).
Its original upload log names 62 files: 40 Brand Kit files, 21 native Intelligence
files including its manifest, and the Decisions alias. Those current HTTPS bytes
were independently captured and natively verified; the expired original ZIP was
not downloaded or rehashed. The October 10
[recovery record](../../publication/decisions-rollback.json) remains unchanged.
Its obsolete JavaScript filename and changed root HTML caused the December 8
publisher failure; `CNAME` still served correctly.

The existing workflow now selects a
[dated Brand Kit bootstrap](../../publication/recovery/decisions-rollback-2026-12-09.json).
The original Brand Kit capture's namespace, hash, size and path guards stay intact.
The separate `capture-prior` operation retains the complete prior composition and
native proof before the new candidate is deployed. It checks the latest actual
successful deploy step, even if a later live check failed the overall attempt.
Older-created reruns and prior successful attempts of an active retry remain
distinct. Actual deploy completion determines order; ambiguous order refuses.

After the first publication, acquisition requires that deploy attempt's unexpired
publication handoff, provider digest, native source binding and exact served
manifest. It derives the current Brand Kit inventory from the authenticated
native baseline, so later script filenames need no stale historical substitution.
Only current declared site bytes and native proof are retained; downloaded ZIPs
and ancestral rollback archives are discarded. An unserved empty `.nojekyll` or
canonical `CNAME` can be retained only from exact authenticated source bytes,
with its size/hash checked and no HTTP-success claim.

The immutable Relay verifier is hash-checked before use. Native validation keeps
the original source epoch and seven-day age policy. An unexpired handoff uses its
actual native verification epoch within the provider attempt; the one exact
historical bootstrap uses a new replay at the original provider completion bound.
Neither is eligibility to deploy historical evidence as a new build. Bootstrap
is restricted to the exact `69d55c1c`/`e5fd09fc` point. Another expired predecessor
requires a reviewed recovery refresh.

The bounded profile requires a complete history of at most 100 publisher runs
and at most 10 attempts per run. The December 9 inspection observed 27 runs and
maximum attempt 1. Exceeding either limit refuses and needs a reviewed profile
update; this is not indefinite discovery. Existing events, jobs, permissions,
concurrency and the single publisher are preserved. Ordinary handoff retention
remains 30 days. No restore or new publication is established by this source
checkpoint; see the [exact source proof](../evidence/identity-publication-recovery-2026-12-09.json).

The combined candidate also includes the coherent current Relay owner,
separate native two-file comparison retention, verified external ADR
declarations and an explicitly partial eight-commit Journey canary. The wider
256-commit failure remains unresolved. The [Intelligence guide](INTELLIGENCE_CANDIDATE.md#combined-publication-preflight--2026-12-09)
and [combined source proof](../evidence/identity-intelligence-integration-2026-12-09.json)
distinguish these local checks from the root-owned actual publication,
artifact-backed successive recovery and live navigation that remain pending.

The unqualified [native v1 publisher draft](NATIVE_V1_DRAFT.md) prepares the
actual self-source handoff under #98. It is opt-in source work, not the current
live path or a new release/deployment. The existing `v1.0.0` compatibility
selection and historical receipts below remain unchanged.

For the native consumer's complete generated kit, use the separate
[assembly and offline verification guide](../consumers/COMPLETE_BRAND_KIT.md).
That command produces a reviewable artifact directory and `kit.json`; it does
not select a stable release, replace this publisher's `site.json`, install an
organization route or publish Intelligence pages.

The accepted publication architecture has two public surfaces with separate
deployment and rollback authority:

| Surface | Purpose | Canonical URL |
| --- | --- | --- |
| Dogfooded product experience | LaunchKit landing plus Zensical docs, architecture, and legal surfaces | `https://egohygiene.io/identity/` |
| Release-backed Brand Kit | Immutable previews, downloads, manifests, and checksums | `https://identity.egohygiene.io/` |

The machine-readable route and lifecycle contract is
[`publication/identity-experience.architecture.json`](../../publication/identity-experience.architecture.json).
The rationale and framework boundary are accepted in
[ADR-0017](../decisions/ADR-0017-zensical-launchkit-publication-architecture.md).

## Dogfooded product experience

`/identity/` is a content-addressed composite based on Holon's exact-pinned
LaunchKit, Zensical, and site-suite v1 profiles. LaunchKit owns the landing;
Zensical owns `/identity/docs/`, `/identity/architecture/`, and
`/identity/legal/`. Identity supplies reviewed content and a bounded
base-path/release-binding extension. The `egohygiene.io` route owner installs
the exact reviewed bytes without rebuilding them. This repository does not own
the organization homepage.

All site adapters consume reviewed Identity release outputs read-only. Product copy
and documentation remain reviewed authored content. Adapter configuration may
select sections, navigation, and layout but may not restate tokens, asset bytes,
Kern's character facts, provenance, or approvals.

The composite's `/identity/publication.json` must expose the selected Identity
release tag and commit, source digest, asset provenance, approval evidence,
framework pins, file inventory, and artifact digest. Deployment verification
compares that release binding to the canonical Brand Kit's `/site.json` and
fails closed if they disagree.

Implementation, local preview, deployment, and live verification belong to
[issue #57](https://github.com/egohygiene/identity/issues/57). The bounded
implementation now lives in [`experience/`](../../experience/README.md), with
reviewed product copy in
[`publication/identity-experience.content.json`](../../publication/identity-experience.content.json)
and an offline builder/verifier pair under `scripts/`.

The build verifies all three accepted Holon blueprint Git blobs and inventories
before materializing the shared LaunchKit `site-suite` variant. It resolves
Kern's exact bytes and alternative text from the governed mascot package,
installs Holon's frozen pnpm graph and hash-locked Zensical graph, applies only
Identity's bounded subpath/release-binding extension, rejects route collisions,
and emits one `/identity/` tree with landing, docs, architecture, and legal
surfaces. `SHA256SUMS` and `publication.json` bind every emitted file. A
deterministic tar handoff is uploaded with browser, accessibility, responsive,
reduced-motion, no-JavaScript, and visual review evidence.

`v1.1.0` is the configured candidate binding until that stable Identity release
exists. Candidate artifacts prove the build and must not be installed at the
canonical route. A tag-triggered build binds the exact stable tag and commit;
the opt-in live gate then compares those fields with the release-backed Brand
Kit `site.json` before route-owner installation is considered verified.

Local build and browser commands are documented in the
[experience README](../../experience/README.md).

## Compatibility routes

The organization route owner redirects `/identity/brand-kit/`, `/brand/`,
`/design/`, and `/brand-kit/` to `https://identity.egohygiene.io/`. It also
normalizes `/identity` to `/identity/`. The Brand Kit host retains its existing
local `/brand-kit/` compatibility redirect to the canonical root.

## Public boundary

The canonical public Brand Kit is `https://identity.egohygiene.io/`.

`egohygiene.io` remains the public website and application surface. Identity
owns the verified `/identity/` artifact but not the host's homepage or route
installation. The local `/brand-kit/` route is a compatibility redirect to this
site's root.

The public page is not a hand-maintained second Brand Kit. The publisher checks
out an annotated, stable Identity release tag, stages only that tag's
`assets/identity/` tree, and generates:

- the static reference renderer;
- release-selected asset downloads;
- release-owned mascot assets and their byte-bound character-package manifest;
- a deterministic `identity-brand-kit-v<version>.zip` archive;
- a public manifest with release tag, commit, source digest, file inventory,
  and archive checksum; and
- a matching checksum sidecar.

The publisher normally reads `publication/identity-brand-kit.config.json` from
the selected immutable release source. `v1.0.0` predates that file, so its exact
tag and commit select a dedicated compatibility configuration through
`publication/release-configs/index.json`. The index binds the fallback config
to a SHA-256 digest, and offline verification confirms that every selected
asset exists in the detached release tree. A newer default-branch configuration
therefore cannot claim an asset absent from that release.

The page visibly links its release and publication manifest. `site.json`
carries the same release, digest, canonical URL, and route-alias information
for a machine check without scraping HTML and for the `/identity/` composite's
cross-host release proof.

### Rights metadata and release selection

The release publisher copies explicitly supplied asset license, origin and
approval metadata. When a legacy configuration omits one of these fields, its
view model now records null and the page reports that information as not
declared. It does not invent MIT permission, attribution, a creator/capture
date or a human approval. A repository's software license is not blanket
permission for its trademarks or third-party assets.

This corrects the metadata representation only. The publisher still packages
the selected immutable release tree under its existing publication contract;
its archive and copied asset bytes are not withheld by a missing-data label.
Unknown permissions remain unresolved and require the rights owner, rather
than the renderer, to establish the evidence. The governed v1 Press Kit has
its separate explicit public/approval selection boundary. Complete consumer
kit readiness and the later #105/#98 release proof must assess the actual
distributed bytes and their rights, not infer approval from a successful build.
Proposed [ADR-0028](../decisions/ADR-0028-asset-rights-projection.md) records this
bounded distinction; implementation does not accept the proposal or adopt a
new legal policy.

### Selected downloads and browser assets

Publication configuration selects assets that actually exist in the immutable
release tree, with explicit labels, paths and source metadata. The page exposes
those selected masters and existing raster/ICO/avatar files; it does not infer
new artwork, variant roles or approval from filenames. Its emitted download
catalog and package links describe the built release files. The separate
generic v1 renderer additionally requires governed approved/public/active/
publicly available usage asset selections; the legacy missing-rights boundary
above is unchanged.

Optional configuration `browserAssets` supplies `icon`, `appleTouchIcon` and
`manifest` bundle-relative paths for actual selected release files. These map
to the static renderer's `--icon-path`, `--apple-touch-icon-path` and
`--web-manifest-path` options. All use the configured asset base and normalized
safe paths. Omitted entries emit no corresponding head link, so publication
does not imply an unselected favicon/PWA profile exists.

The builder and offline verifier check advertised downloads and browser assets
against existing nonempty files confined to the staged artifact root. The
public manifest's inventory/checksums bind actual output bytes and sizes to the
release source digest; they are not replaced by the master asset's source hash.
The verifier also checks the emitted download URLs against the configured base
and local files. These checks do not fetch a CDN or remote download URL and do
not claim live deployment, browser review or human approval. Standalone
model-only previews remain possible without filesystem proof. The
[renderer contract](../contracts/BRAND_KIT_RENDERER_V1.md#browser-metadata-and-local-artifact-verification)
documents the explicit artifact-root/manifest options for consumer bundles.

## Local preview and verification

Install the renderer's locked dependencies once, then build and inspect the
release-backed site:

```bash
cd "renderer"
corepack enable
corepack prepare "pnpm@11.21.0" --activate
pnpm install --frozen-lockfile
pnpm run build:public
pnpm run verify:public
pnpm run preview
```

`build:public` uses the `v1.0.0` source recorded in
`publication/identity-brand-kit.config.json` by default. To review a different
already-published stable release without changing repository state:

```bash
pnpm run build:public -- \
  --source-root "path/to/immutable-identity-release" \
  --release-tag "v1.0.0" \
  --release-commit "aaad8839104704cf57bfa846539b3b875421e03d"
pnpm run verify:public
```

The build intentionally rejects prerelease tags, moving references, unapproved
paths outside `assets/identity/`, and invalid release-commit identifiers.
Approved raster assets use their immutable packaged download paths for previews;
their binary bytes are never coerced into the renderer's text field.

## Deployment

`Publish Identity Brand Kit` runs whenever GitHub publishes a stable Identity
release and after a relevant merge to `main` (the public-site publisher,
publication configuration, renderer, or package generator). It checks out the
Pages publisher from `main`, creates a detached worktree at the selected
annotated stable tag, and builds the Pages artifact from that immutable
worktree.

Every deployment waits for the HTTPS canonical `site.json` to report the
selected release tag and commit, then checks the canonical page metadata. A
failed live-domain proof fails the deployment workflow rather than silently
leaving a stale or misrouted site in place.

The existing `v1.0.0` release predates this workflow. The publisher's initial
deployment selected that recorded stable release through the `main` trigger
and its digest-pinned compatibility configuration. Later publisher revisions
still select the exact stable source without substituting current assets.

GitHub Pages must use **GitHub Actions** as its source. The published artifact
contains `CNAME` with exactly `identity.egohygiene.io`; repository settings own
the domain association and certificate issuance.

Use a manual dispatch only for recovery or rollback: select an earlier stable,
published, annotated tag and the workflow deploys and verifies it exactly like
an automatic run.

## Decisions composition checkpoint — 2026-10-10

The [Intelligence source-adoption packet](INTELLIGENCE_CANDIDATE.md) records
the next public Git Journey/Search extension and its deferred qualification.
The source revisions, file counts and deployment claims in this dated section
remain historical evidence; they do not establish the candidate's publication.

The current implementation adds Repository Intelligence to the existing Brand
Kit publisher and host. [Proposed ADR-0022](../decisions/ADR-0022-decisions-publication-composition.md)
records this consumer choice separately from accepted ADR-0017 and the earlier
R1 disposition. Implementation and deployment authorization do not mark
ADR-0022 accepted.

The latest recorded publication checkpoint is
[PR #97](https://github.com/egohygiene/identity/pull/97), merged at
`55d0339ba5518c7b72154a2aad54a9e5b2bf2fff`, and successful
[publisher run 38073076055](https://github.com/egohygiene/identity/actions/runs/38073076055).
[Organization #30](https://github.com/egohygiene/.github/issues/30) records the
October 10 live proof: 62 matching file hashes (21 Intelligence files, one
alias, and 40 preserved Brand Kit files), visible organization/GitHub marks,
correct destinations, keyboard focus, and the organization favicon. This is
the later deployment/branding checkpoint, not a new observation by this guide.
The Brand Kit release remains `v1.0.0`; the current Decisions source has its
independent full commit binding. ADR-0022 remains proposed and production
rollback has not been established by that proof.

| Component | Route/source boundary |
| --- | --- |
| Existing Brand Kit | Root and every existing file remain byte-preserved from the selected stable release build. The initial binding remains `v1.0.0`. |
| Repository Intelligence | The Relay action pinned to `f19b65b3f8bd8466884dee5529fa77f2430440b6` freshly collects canonical ADRs at a full repository commit and emits `renderer/dist/intelligence`. |
| Decisions | `https://identity.egohygiene.io/intelligence/decisions/` |
| Consumer alias | `https://identity.egohygiene.io/decisions/` redirects to `/intelligence/decisions/`. |
| Organization experience | `/identity/` keeps its independent route owner, stable-release gate and deployment process. |

The publication pin retains [Relay PR #141](https://github.com/egohygiene/relay/pull/141)'s
hidden-card styling fix, verified in the immutable
[filtering checkpoint](../evidence/identity-decisions-filtering-2026-10-10.json).
It also packages the organization logo and GitHub mark with the shared site.
Global navigation uses accessible logo links with the existing destinations;
all Intelligence pages and the consumer Decisions alias select the packaged
organization logo as their favicon. Asset provenance belongs to Relay's
shared action README. This does not replace the release-owned Brand Kit assets.

For this and each later repository adoption, verify the visible marks, link
destinations, keyboard focus, and served favicon bytes after publication.
Historical deployment receipts retain their original source and file counts;
the separate PR #97/run checkpoint above supplies the later branding evidence.

The same `Publish Identity Brand Kit` workflow uploads and deploys one composed
Pages artifact. It records the publisher revision, ADR source revision and
stable Brand Kit release revision separately. The default ADR source is the
exact publisher commit. Manual `intelligence_revision` accepts only a full
ancestor commit and still runs fresh production admission; stale snapshots
and review-only envelopes cannot substitute for that check.

Before composition, capture all Brand Kit paths and byte hashes. Reject any
overwritten or missing baseline file and any route collision; verify the native
Decisions route and consumer alias. Retain the exact composed artifact, shared
composition evidence, source bindings and digest. After Pages deployment,
compare live Decisions and Brand Kit bytes to that retained artifact and keep
the deployment receipt separate from the live-verification result.

The [ratified-source receipt](../evidence/identity-adrs-ratified-2026-10-10.json)
is historical evidence for source `12227dad43c90b02e14971030f22242f3a205c9d`
and 21 accepted records. Adding proposed ADR-0022 required fresh admission and
build evidence for the 22-record corpus. The later publisher and live-proof
checkpoint above records that deployed composition; the earlier receipt remains
unchanged and supplies neither later-source nor exercised-rollback evidence.

The [rollback capture](../../publication/decisions-rollback.json) records the
prior site's complete 40-file inventory and the bytes retrieved over HTTPS on
2026-10-10. Its site digest is
`sha256:c690803f5eda55c7b61d7ae34a1df3e109d2dad9aad9a34ef086207d4cd0fd88`;
the release manifest and package checksums were also verified. The prior
successful [Pages run 37157851822](https://github.com/egohygiene/identity/actions/runs/37157851822)
used publisher `8aae2c6767d07714ea16bf0ea493e1f1ac399b6e`; its old Pages
artifact `11286585084` has expired. The upload logs establish the old file paths;
current HTTP responses supply the new capture's bytes. The original Actions
ZIP was not independently reverified. Retain this new capture with its recorded
digest and the new exact composed artifact for subsequent re-promotion; neither
capture alone proves a rollback deployment. Attach actual deployment and
live-proof results to the owning
[Identity #69](https://github.com/egohygiene/identity/issues/69) handoff.

Before deployment, the consumer's `capture-rollback` operation freshly retrieves
every recorded path and checks its exact bytes and hash. It emits
`rollback-site.tar`, `rollback-record.json` and `rollback-capture.json` under
`.relay/repository-intelligence-deployment/`. The publisher captures them after
Brand Kit verification and before composition, then retains all three with the
composed site in the ordinary
`identity-decisions-publication-<publisher_commit>-<run_id>-<run_attempt>`
workflow artifact for 30 days. The capture receipt records its actual
observation time and new archive digest. A capture failure blocks promotion
rather than silently discarding the recovery point. Artifact expiry remains a
real recovery limit; a later handoff must establish its own retained bytes.
The fixed 40-file recovery record also fails closed if those historical root
bytes change. Before subsequent stable-release changes, refresh that record
from the preceding retained, verified artifact rather than weakening its
checks.

## Rollback and update

To roll back, run `Publish Identity Brand Kit` manually with an earlier stable,
published, annotated tag. It rebuilds the Brand Kit and archive from that tag;
no default-branch asset source is substituted. The composed site's Decisions
source is independent: optionally select a reviewed full ancestor commit with
`intelligence_revision`, which must pass fresh collection and composition gates.
Record both bindings and verify the resulting live bytes. If the Intelligence
path cannot pass its gates, restore a reviewed, byte-verified prior Brand
Kit-only artifact through the existing deployment owner; do not bypass
validation or claim an expired artifact is recoverable.

To update the public Brand Kit, publish a new stable Identity release. The
workflow creates a new release-backed Pages artifact automatically. Do not edit
the live Pages artifact or upload generated files by hand.

The `/identity/` experience rolls back independently by re-promoting its
preceding verified composite. Rolling back one surface does not silently change
the other: post-deployment verification must still report an exact shared
Identity release binding before the pair is considered current.

## Framework updates

LaunchKit, Zensical, and site-suite pins change one at a time in dedicated
review. Update the pin, license/provenance evidence, frozen dependency
resolution, migration notes, visual evidence, and deterministic file inventory
together. Do not track a moving branch or let an adapter update pull new brand
source from the web.

[Holon issue #4](https://github.com/egohygiene/holon/issues/4) owns the merged
reusable profiles. Identity issue #57 consumes those profiles and owns only its
reviewed content, `/identity/` base path, release binding, compatibility
redirects, and consumer proof.
