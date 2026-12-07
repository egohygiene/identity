# Local pilot and XDG follow-up - December 7, 2026

[Draft #184](https://github.com/egohygiene/identity/pull/184) follows [draft #183](https://github.com/egohygiene/identity/pull/183).
The [current Mac guide](../../consumers/MAC_PILOT.md) pins functional source `fadfdf9436e39dd9d59222784bbafe39bd791837` and tree `5dc82b015729ee7a954746749b6236d82d0a7ec4`.
[Preparation record](MAC_CANDIDATE_XDG_2026-12-07.json). The earlier preparation receipt remains unchanged and retains its original source.

The pilot now uses repository-local `.cache/identity/pilot`; check results live in sibling `.cache/identity/checks`.
The installer never owns the entire cache container. Existing compiler coordination files and unrelated siblings remain outside prefix ownership; the existing ignore rule already covers this layout.

Direct installer prefix precedence is CLI, nonempty environment prefix, selected strict TOML config, then XDG data default.
Config is explicitly selected or read from XDG config; project/cwd discovery is absent. Explicit overrides short-circuit unused lower layers.
Durable normal installs use XDG data rather than cache. Task wrappers intentionally select the local disposable pilot, and support environment/CLI overrides.
Source/version/tree trust pins remain explicit. No profile edits, runtime bootstrap or migration/deletion of older home-prefix payloads occur.

Missing prefix parents are admitted during read-only preflight and created only after payload/host validation, preserving existing ancestor modes and leaving parents/siblings after uninstall.
Static peer review found no installer blocker; root corrected Task tilde/parent normalization and development unittest isolation.
The new guide provides installation, default/overridden checks, configuration, rollback and uninstall commands.

**Forty installer controls are prepared (fourteen new); zero are executed here. Python, Task, build, zipapp, schema-engine and native Mac checks are NOT RUN because executor startup failed.**
Static source/JSON/hash/reference/readback checks are narrower than executable qualification.
Historical December 6 results remain source-bound. No tag/release, support-row promotion or ADR acceptance is inferred; ADR-0037 stays proposed.

Next: run the pinned guide, retain doctor and self-test reports, fix failures and remaining audit findings, then qualify the real release/cohort/download/site/released-consumer acceptance under #176/#98/#116.
Decision impact: update proposed ADR-0037 and reference the prior immutable-release/managed-prefix boundaries. Task/navigation changes require no additional ADR.
