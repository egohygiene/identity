# Reviewed native predecessor inputs

These three files retain exact bytes from actual publication handoff
`16260649496`, ZIP SHA-256
`5fac84e58297050fd5b260651000bf541037a340458f637a46541153ee0b4e34`.
They govern recovery of only run `48257465223`, attempt `1`, source
`8ba5f5a791c901ebb5e5996a7c2e85d34fd3b8cd`, and served native manifest
`a48855578647dd85659a23ff0ce6c72d2ee1ab6a40b7956459f1780e9e15bdc0`.

| Original native input | SHA-256 |
| --- | --- |
| `consumer-route-baseline.json` | `284b1bd624ad72a7d58d832eb7a0a338303b9e72c710633e98918af1d50009b6` |
| `composition-verification.json` | `e9132b87141c8fed6b86426f1616dede382997c59087ad506c405af9c1f188c2` |
| `source-binding.json` | `523c16c3c3ed96138caa62d9f6d1cf0a2aa4b91024232ebe3e29a516cf7c7f50` |

That attempt successfully deployed, then failed its live check because one
dashboard response retained the preceding deployment's digest. The other
84 files passed; subsequent independent normal-TLS observations found all
85 exact current bytes. A whole-run rerun then removed the original attempt's
provider artifacts. Exact artifact metadata now returns HTTP 404 despite the
previously observed January 8, 2027 expiration. The retained ZIP was downloaded
and rehashed before deletion; this refresh creates no artifact ID and does
not claim another download of that missing object.

The helper pins these hashes and requires this exact manifest, actual
successful-Deploy provider lineage and exact deleted-object HTTP 404. It
reacquires the 85 declared public bytes, reproduces the original native proof
at verified epoch `1796803627`, checks immutable source ancestry/epoch and
release binding, and runs the unchanged 40-file Brand Kit recovery guard.
Only current site bytes and native proof enter its recovery archive; the
preceding ZIP and ancestral archives do not. Another source, manifest,
attempt, native input, clock or public byte refuses.

These operational inputs stay outside public site output. The original
historical `69d55c1c` bootstrap remains unchanged. Later publication points
require ordinary authenticated native handoffs or another explicit reviewed
refresh; this record is not a general missing-artifact allowance.

The original binding includes an unmodified seed selection candidate. Its
producer failed and its artifact was subsequently deleted. It remains
ineligible for Compare and fleet baseline admission. Recovering its deployed
site does not make that seed eligible, refresh clocks, approve artwork,
publish a release or establish an exercised restore.

See the [dated source and boundary review](../../../docs/evidence/identity-prior-refresh-2026-12-09.json).
