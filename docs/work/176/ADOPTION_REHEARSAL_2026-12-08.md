# Five-consumer adoption rehearsal

Refs [Identity #176](https://github.com/egohygiene/identity/issues/176), with
release/public-kit acceptance retained by [#98](https://github.com/egohygiene/identity/issues/98)
and coordination by [#116](https://github.com/egohygiene/identity/issues/116).

The existing offline `verify_consumer_authoring.py` now offers an explicit
`--exercise-lifecycle` option. It continues to call the native CLI and canonical
validator; it is not another identity validator, adoption policy or fleet audit
engine. Its default proof behavior remains unchanged.

## Exact current source and runtime

The immutable functional proof/installer source is
`5918521415911ee89079c319af4b2aab7f950c85`, based on the browser-pack draft
`e8ea1f8c85aab17bfa192355569728a68b2c6f2b` ([#186](https://github.com/egohygiene/identity/pull/186)).
The current native executable is the previously built and hash-verified
`2501d5fc25d5216519be0dfdf211f1736c032b53` compiler, SHA256
`c543e292cdf00bc543730f40ac92401d67529241176798da2df0b7b8269d3758`.
Its native source is unchanged by this Python-only checkpoint. Package version
`1.0.0` does not distinguish it from the historical release; the immutable source
and binary digest do. No tag, release, asset or support row was promoted.

Current execution used Linux x86_64 and CPython3.12.14. It provides no physical
hardware or native Mac/Windows claim. A copied exact executable also ran doctor
and all 18 installed self-test steps from a new empty consumer directory with a
minimal PATH and explicit Python interpreter. That is a standalone candidate
smoke, not a managed/downloaded-release installation.

## Actual real consumers

| Consumer draft | Exact observed source | Selected outputs | Lifecycle |
| --- | --- | --- | --- |
| [Identity #186](https://github.com/egohygiene/identity/pull/186) | `e8ea1f8c85aab17bfa192355569728a68b2c6f2b` |21| Passed |
| [Mantle #63](https://github.com/egohygiene/mantle/pull/63) | `e526ea6586218493eec7e0709ec65dbf39e637cc` |25| Passed |
| [EgoLint #138](https://github.com/egohygiene/egolint/pull/138) | `1518a30ea6713aa2e0e077be37eb6010d1bae6b3` |25| Passed |
| [Empathy #162](https://github.com/egohygiene/empathy/pull/162) | `165fa69e63e6542649d8b8667fe7caaf692235a1` |26| Passed |
| [Optiflow #245](https://github.com/egohygiene/optiflow/pull/245) | `000fe991f2c847cda8a14bbec002fb47a5b32686` |25| Passed |

All consumed source files match raw Git blobs at those draft heads. All 122
selected outputs match the native manifest and two fresh generations per
consumer. Original `.identity/`, master, human-approval, declared external input
and unrelated consumer bytes are preserved. These are actual source candidates,
not new released-consumer or live-site observations.

Each lifecycle rehearses the following in disposable copies:

1. Prepare an incomplete candidate from an empty request. No canonical source,
   generated assets or human decisions are invented; repeating initialization
   refuses without changing the existing candidate.
2. Import the real validated `.identity/` and declared external inputs into a
   separate candidate. Source, approvals and external bytes remain exact;
   generated and unrelated files are excluded. Generate/verify that candidate
   and compare the full fresh output tree to the baseline.
3. Alter an ordinary generated artifact. Verification and replacement without
   approval both refuse and preserve the edited state. Restore only this
   probe's captured bytes and verify exact recovery; no user edit is approved.
4. Add JSON whitespace to canonical source while retaining old outputs.
   Verification refuses without mutation. Restore the captured source bytes and
   verify again.
5. Inspect and explicitly run clean no-op recovery with Python deliberately
   unavailable. Both preserve the complete disposable consumer. Repeat native
   generation and verification and compare the original generated tree.

The existing three negative probes (missing output, output drift and valid
source drift) remain present. Clean no-op recovery is explicitly different from
an interrupted journal, power-loss durability or released upgrade/rollback.

## Reproduced installer defect and repair

The current 40 installer controls initially reported 39 passes and one error:
tracked `export-ignore` could strip a pinned Git export into a tar stream that
raises `tarfile.ReadError`. That exception escaped the installer's normal
`InstallError` refusal path instead of producing its bounded diagnostic.

`source_archive()` now translates tar parsing/EOF failures into the existing
installer error type for both verification and extraction. Exact Git blob,
executable-bit, member, path, link and resource checks remain unchanged. A valid
empty tar cannot satisfy a nonempty pinned tree; no source omission is accepted.
The existing counterfactual export test now passes, along with a new malformed/
truncated archive test. All 41 installer controls pass. The exact new functional
installer-repair commit `5fe7e188…`'s 18,329,600-byte Git archive also passes raw tree/blob verification.

This fixes error reporting and refusal consistency; it does not add a source
format, permission, installation mode or release channel.

## Verification and reproduction

The [summary](ADOPTION_REHEARSAL_2026-12-08.json) records exact source/binary/proof
hashes, current outcomes and limits. Full public-safe per-consumer receipts live
under [adoption-rehearsal](adoption-rehearsal/). No raw unrestricted error log or
local absolute path is copied into these records.

Use a clean consumer at the exact recorded head, the exact selected native
binary outside that consumer and an existing trusted Python3.11+:

```sh
python scripts/verify_consumer_authoring.py \
  --repository-root /review/consumer \
  --identity-binary /review/tools/identity \
  --consumer-repository egohygiene/mantle \
  --consumer-revision e526ea6586218493eec7e0709ec65dbf39e637cc \
  --identity-revision 5918521415911ee89079c319af4b2aab7f950c85 \
  --exercise-lifecycle \
  --receipt /review/new-mantle-lifecycle.json
```

The implementation checkout revision must match the supplied revision; consumed
validator/release-smoke files are compared with raw blobs. The proof script's
actual hash is recorded separately. The caller still supplies binary build
provenance; this proof does not attest that a binary came from a commit.

Focused controls: 14 authoring-proof tests, 41 installer tests and 5 self-test
controls pass. The new lifecycle controls refuse candidate auto-adoption,
altered imports, unselected imported output, overwritten drift, mutating
inspection/recovery, missing Python dependence and wrong failure statuses.

## Remaining gates and decision impact

Managed-install source acquisition/build, real downloaded release provenance,
full native Mac/Windows execution, actual interrupted-transaction qualification,
dependency advisory reachability, optional-package/publication acceptance and
broader #176 M2/M3 work retain their existing owners. The five source drafts and
this checkpoint do not close #98/#116 or establish live adoption.

ADR not required: this applies existing source/onboarding/recovery contracts and
repairs a local error translation. Reference accepted ADR0012/0019 and proposed
ADR0026/0033 without altering their lifecycle or approval state.
