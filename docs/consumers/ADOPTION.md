# Identity v1 consumer adoption

This is the golden path for adding a repository, product, or publication to the
Identity system after `v1.0.0`. It turns a one-off branding exercise into a
reviewable source-and-projection lifecycle.

To acquire a current tool, start with the [pinned source quickstart](SOURCE_QUICKSTART.md).
The [December 24 Linux rehearsal](../work/176/ADOPTION_READINESS_2026-12-24.md)
records a fresh installation and five real source-consumer lifecycles. It is
source-candidate evidence; the historical release and native Mac trial retain
their separate status.

Start with the [authoring worksheet](AUTHORING.md) and the
[minimal/expanded examples](../../examples/v1/README.md). They map existing
fields to their authorities and selected consumers. The
[#99 checkpoint 1 field review](../reviews/identity-fields-2026-10-18.md) retains
the dated audit; its output gaps remain tracked separately from source authoring.
The [Mantle walkthrough](MANTLE_AUTHORING_PROOF.md) records a pinned real-consumer
rehearsal. [Initialization and validation handoffs](INITIALIZATION_AND_VALIDATION_HANDOFFS.md)
explain the supported manual v1 route and remaining integration owners.

## Outcome and authority

```text
consumer-owned .identity/ intent
          ↓ validate
human approval boundary
          ↓ generate
assets/identity/ projections
          ↓ verify
README, docs, release, site, and social consumers
```

The consumer owns canonical intent beneath `.identity/`. Identity owns the
compiler and projection contracts. Generated assets remain generated even when
committed or published. A renderer, website, agent, or downstream framework may
consume the package but may not silently redefine brand facts or approvals.

## 1. Define the bounded identity

Before selecting colors or drawing a mark, record:

- project ID, display name, repository, tagline, and product kind;
- purpose, audience, positioning, personality, and prohibited implications;
- the relationship to Ego Hygiene family defaults;
- required output profiles and explicitly inapplicable surfaces; and
- who has authority to approve source assets, token overrides, voice, and use.

Keep the result in `.identity/brief.md`. Branding should clarify the product's
actual boundary, not compensate for an unclear one.

## 2. Create canonical source

Adopt the v1 topology documented by
[`IDENTITY_V1.md`](../contracts/IDENTITY_V1.md):

```text
.identity/
├── identity.json
├── brief.md
├── defaults/organization.tokens.json
├── overrides/product.tokens.json
├── targets/profiles.json
├── governance/{approvals,provenance}.json
├── guidance/{voice,usage}.json
├── sources/
├── candidates/
└── references/
```

Snapshot organization defaults locally and pin their SHA-256 digest. Product
differences belong in the final override layer and require a reason plus an
approval identifier. Candidates and references are separate trust zones; do
not promote either by copying it into generated output.

The `documents.guidance.voice` and `usage` keys stay required; use explicit
`null` independently for guidance that is not adopted. A supplied document still
needs its full existing governance and validation. Other optional document
properties are omitted until selected. Empty or malformed paths are errors.
See the [source/producer capability table](../contracts/IDENTITY_V1.md#source-authority-and-producer-capabilities)
before treating a validated asset format as compiler-supported input.

## 3. Preserve human creative authority

Every public source asset requires first-party or licensed provenance, an exact
digest, meaningful alternative text, usage constraints, and a human approval
for the same subject. Token overrides, public voice, and usage guidance require
their own decisions.

Automation can validate evidence and render a candidate. It cannot invent an
approval, infer consent from a passing test, or turn an unreviewed candidate
into canonical intent.

## 4. Pin and validate the toolchain

Select an immutable reviewed Identity implementation that supports the source
fields, operations and projections the consumer selects. The examples' nullable
guidance and the explicit `v1-init` operation require later source than published
`v1.0.0`; the source schema identifier or Cargo package version alone does not
establish compatibility. Use matching binary, scripts and schemas. See
[authoring compatibility](AUTHORING.md) and
[initializer acceptance](../work/133/CLOSEOUT.md).

For consumers selecting only the older `v1.0.0` capabilities, install from its
locked source tag or verify the attached Linux archive as described in the
[release guide](../releases/V1.md).

Run the standard-library validator from the same immutable implementation:

```bash
python3 scripts/validate_identity.py \
  --repository-root "path/to/consumer" \
  --format "human"
```

If a consumer adopts source/runtime features or projections merged after its
selected stable release, pin the exact reviewed Identity commit and the SHA-256
digest of every consumed script until those capabilities ship in a compatible
release. Never curl a mutable default branch in CI.

## 5. Generate and verify the Brand Kit

```bash
identity v1-generate --repository-root "path/to/consumer"
identity v1-verify --repository-root "path/to/consumer"
```

Generation writes transactionally beneath `assets/identity/` and never mutates
`.identity/`. Verification is read-only and fails when selected output is
missing, stale, or drifted.

If generation was interrupted, follow the [inspection and recovery guide](RECOVERY.md).
`v1-inspect` is read-only; `v1-recover` explicitly rolls back validated generated
state before regeneration. Use the same `--repository-root` and `--output-root`
throughout. These commands are in current source; select an exact reviewed
commit or a later release that includes them.

Select only profiles the consumer needs. A repository-only tool commonly uses
`core`, `github`, `docs`, `tokens`, `metadata`, and `archive`, while declaring
`web`, `pwa`, and `social` inapplicable until those surfaces exist.

## 6. Add optional projections deliberately

Handbooks, Press Kits, social-surface packages, repository presentation, and
mascots are opt-in v1 extensions. Each has an independent source contract,
approval boundary, deterministic output, and consumer owner. Do not enable a
surface merely because Identity can render it.

Repository presentation additionally pins the exact proposed or active Hygiene
profile and consumes explicit evidence supplied by the repository. Identity
renders that state; it never evaluates conformance or claims certification.

## 7. Integrate downstream consumers

README files, documentation, release packaging, sites, and applications should
read generated descriptors or assets only. Keep authored prose outside
generated regions. Link machine claims to evidence, provide textual fallbacks,
and never make color, imagery, or animation the only carrier of meaning.

## 8. Block drift in CI

A consumer CI job should:

1. download or install the immutable Identity release;
2. verify release and any pinned-script digests before execution;
3. validate `.identity/`;
4. run `identity v1-verify` against committed generated output;
5. regenerate optional projections into a temporary directory;
6. compare their complete file trees or checksums with the committed package;
7. fail on any mismatch without rewriting the branch.

This keeps local generation, code review, and CI on the same contracts.

## 9. Upgrade and rollback atomically

For an upgrade, review upstream release notes and contract diffs, update the
immutable tool/profile pins and digests together, regenerate into a separate
directory, inspect visual and machine-readable differences, and publish only
after human approval.

For rollback, restore the prior `.identity/` source, external profile snapshots,
explicit evidence, and `assets/identity/` projections as one set. Re-run
validation and verification. Never repair generated output by hand.

## Consumer proof

Empathy and OptiFlow are the stable-release pilots. Mantle issue
[#27](https://github.com/egohygiene/mantle/issues/27) is the first post-v1
repository-fleet adoption: it uses governed source, the released compiler,
digest-pinned additive presentation scripts, explicit Hygiene evidence, and CI
drift detection without importing Identity internals.
