# Repository release target plan

This is packaging preparation under [Identity #98](https://github.com/egohygiene/identity/issues/98), coordinated by [#116](https://github.com/egohygiene/identity/issues/116). It implements the finite target-plan portion of the [next-release matrix](NEXT_RELEASE_MATRIX.md); every row remains **planned**. It selects no version, tag, supported minimum, published artifact or delivery channel.

The repository-owned [target data](../../release/targets.json) and [JSON Schema](../../release/targets.schema.json) are separate from the project source output profiles under contracts/v1. Consumers must not put Rust target planning into canonical .identity/ source. The schema identifier is identity.release-targets/v1, a repository-local draft format, not an organization-wide registered contract.

## Planned cohorts

| ID | Rust triple | Proposed runner | Archive | State |
| --- | --- | --- | --- | --- |
| macos-aarch64 | aarch64-apple-darwin | macos-15 | tar.gz | planned |
| macos-x86_64 | x86_64-apple-darwin | macos-15-intel | tar.gz | planned |
| linux-x86_64-gnu | x86_64-unknown-linux-gnu | ubuntu-24.04 | tar.gz | planned |
| windows-x86_64-msvc | x86_64-pc-windows-msvc | windows-2025 | zip | planned |
| linux-aarch64-gnu | aarch64-unknown-linux-gnu | unselected | tar.gz | planned, conditional expansion |
| linux-x86_64-musl | x86_64-unknown-linux-musl | unselected | tar.gz | planned, conditional expansion |
| linux-aarch64-musl | aarch64-unknown-linux-musl | unselected | tar.gz | planned, conditional expansion |
| windows-aarch64-msvc | aarch64-pc-windows-msvc | unselected | zip | planned, conditional expansion |

Windows archives contain identity.exe; the other cohorts contain identity. The historical Linux archive name remains identity-<plain package version>-linux-x86_64-gnu.tar.gz, with no additional v prefix. Naming an archive does not admit a release or prove its source.

The four primary runner/architecture mappings were inspected in two official immutable sources:

- [actions/runner-images README at 1ede08b87c78b9a8871f4761a20f9b5fd94796c4](https://github.com/actions/runner-images/blob/1ede08b87c78b9a8871f4761a20f9b5fd94796c4/README.md#available-images).
- [GitHub Docs standard-runner tables at 6dd875c27b0a1262bb71679e979059c80ff8de72](https://github.com/github/docs/blob/6dd875c27b0a1262bb71679e979059c80ff8de72/data/reusables/actions/supported-github-runners.md).

Those sources document macos-15 as arm64 and macos-15-intel as Intel/x64; ubuntu-24.04 and windows-2025 are x64. The selected labels occur in the standard-runner tables; larger-runner labels are not selected. This records scheduling intent only. Labels remain mutable and do not prove the actual host, native rather than translated/emulated execution, minimum supported OS/libc, runner availability or a successful build. No hosted run or paid service is initiated by reading this data.

## Runtime fields and evidence

The prebuilt CLI does not include Python. Python 3.11+ is required for explicit v1 initialization and source preflight, not every command. The runtime purpose identifiers v1-init and v1-source-preflight describe that prerequisite; they do not introduce new CLI verbs. Minimum OS and libc fields are null because this preparation has no corresponding qualified floor.

Static target status is always planned. Build, native execution, downloaded installation, v1/runtime behavior, upgrade, uninstall, rollback and actual publication require separate source/artifact-bound evidence. Neither this helper nor a successful scheduling matrix turns those cells green. The later release bundle/compatibility layer must retain that distinction and the [immutable release contract](../decisions/ADR-0019-immutable-release-contract.md).

## Shared helper interface

The standard-library [reader](../../scripts/release_targets.py) exposes:

    load_targets(repository_root) -> dict
    get_target(repository_root, rust_target) -> dict
    artifact_filename(target, version) -> str
    workflow_matrix(repository_root, cohort="primary") -> {"include": [...]}

Import it as scripts.release_targets from the repository package context or release_targets from the scripts directory. Invalid input raises ReleaseTargetError, a ValueError subclass. The reader rejects unsupported schemas/fields, duplicate JSON keys, missing/duplicate targets, mixed target/architecture/format/binary/runner identities and static support promotion. It reads a bounded regular repository file and never writes, acquires tools, installs dependencies or dispatches jobs.

For validation:

    python3 scripts/release_targets.py validate --repository-root .

For the primary scheduling matrix:

    python3 scripts/release_targets.py matrix --repository-root . --cohort primary

Matrix rows have exactly target, runner, target_id, archive_format and binary_name. Their order is deterministic. Requesting the unscheduled expansion cohort fails explicitly instead of quietly selecting a partial or empty matrix.

The caller owns version and release selection. Reuse package_version and renderer_version from scripts/verify_release.py and require them to match; artifact_filename only checks the existing version grammar and safe finite target identity. For a real release, reuse admit_release from scripts/verify_release_admission.py and its actual tag/tag_object_sha/commit_sha/main_sha/version result. Preserve one admitted selection across every target receipt and aggregate the complete expected cohort before publication. A matrix row's last-completing output is not authoritative admission.

## Decision impact and later qualification

[ADR-0036](../decisions/ADR-0036-evidence-backed-multi-target-releases.md) proposes the durable additive target/artifact/compatibility boundary, related to accepted ADR-0019. It remains proposed with null approval; source implementation or test success does not accept it.

The supplied target-plan tests are intended to exercise input and scheduling rules only. They do not compile a target, qualify Python availability, verify signing or release provenance, test native installation, or modify historical v1.0.0. Actual source/rights, final native cohorts, immutable release/download evidence, site rollback and contrasting-consumer adoption retain their existing #70/#98/#116 gates.

## Validation status — 2026-11-30

**Not run:** Python parsing, the test module, actual CLI commands, repository checks, Cargo builds and hosted workflows. The selected execution environment failed startup before filesystem access. This checkpoint was authored through Git data on an isolated branch. JSON parsing and finite configuration checks performed in the orchestration runtime are structural inspection only; they do not establish Python execution, JSON Schema conformance, platform qualification or release readiness.

### Schema and reader parity followup

The schema matches the reader's existing minimum-string rules, including trim whitespace, ASCII controls and an actual end-of-input assertion. Non-Linux rows require minimumLibc:null. Two supplied standard-library parity tests use the actual schema search patterns and per-target constraints, with terminal-newline, whitespace-only, Unicode-whitespace and positive Linux cases. They remain **not run** after the startup failure and do not implement or claim a complete JSON Schema engine.
