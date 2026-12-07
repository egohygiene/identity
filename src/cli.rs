// Copyright 2026 Ego Hygiene
// SPDX-License-Identifier: MIT

use std::path::PathBuf;

use clap::{Args, Parser, Subcommand, ValueEnum};

#[derive(Debug, Parser)]
#[command(
    name = "identity",
    version,
    about = "Plan and compile a project's visual identity from a versioned specification"
)]
pub struct Cli {
    #[command(subcommand)]
    pub command: Command,
}

#[derive(Debug, Subcommand)]
pub enum Command {
    /// Initialize legacy v0 source; use v1-init for a separate v1 review candidate.
    Init(InitArguments),
    /// Prepare a separate v1 source candidate from a local request, without adopting it.
    V1Init(V1InitArguments),
    /// Check this executable and its selected Python runtime without installing anything.
    Doctor(DoctorArguments),
    /// Exercise this exact installed executable in a new, explicitly synthetic consumer directory.
    SelfTest(SelfTestArguments),
    /// Validate legacy v0 source and profiles; v1-generate and v1-verify preflight v1 source.
    Validate(RepositoryArguments),
    /// Resolve selected profiles into an explainable asset plan.
    Plan(PlanArguments),
    /// Build a deterministic creative handoff for a human or external tool.
    Handoff(HandoffArguments),
    /// Verify an approved local studio handoff against an immutable release and resolve its CLI plan.
    StudioReview(StudioReviewArguments),
    /// Generate selected v1 Brand Kit projections from validated consumer-owned source.
    V1Generate(V1CompilationArguments),
    /// Verify that selected v1 Brand Kit projections are present and free of drift.
    V1Verify(V1CompilationArguments),
    /// Inspect interrupted v1 transactions without creating, changing, or cleaning files.
    #[command(
        after_help = "Inspection reports retained transaction state without source validation or Python. Use the same --repository-root and --output-root with v1-recover; recovery revalidates under exclusive ownership."
    )]
    V1Inspect(V1CompilationArguments),
    /// Explicitly roll back interrupted v1 transactions beneath the authorized output root.
    #[command(
        after_help = "Review v1-inspect first. Recovery restores validated prior generated state; it does not resume generation. Then run v1-generate and v1-verify with the same --repository-root and --output-root."
    )]
    V1Recover(V1CompilationArguments),
}

#[derive(Debug, Args)]
pub struct RepositoryArguments {
    /// Root of the consumer repository.
    #[arg(long, default_value = ".")]
    pub repository_root: PathBuf,
}

#[derive(Debug, Args)]
pub struct InitArguments {
    /// Root of the consumer repository.
    #[arg(long, default_value = ".")]
    pub repository_root: PathBuf,
    /// Stable lowercase project identifier.
    #[arg(long)]
    pub project_id: String,
    /// Human-facing project name.
    #[arg(long)]
    pub display_name: String,
    /// Replace identity files that already exist.
    #[arg(long, default_value_t = false)]
    pub force: bool,
}

#[derive(Debug, Args)]
pub struct V1InitArguments {
    /// Existing consumer repository root.
    #[arg(long, default_value = ".")]
    pub repository_root: PathBuf,
    /// Repository-relative local initialization request JSON.
    #[arg(long)]
    pub request: PathBuf,
    /// New repository-relative candidate directory; never canonical source or generated output.
    #[arg(long)]
    pub output_directory: PathBuf,
}

#[derive(Clone, Copy, Debug, ValueEnum)]
pub enum PlanFormat {
    Json,
    Markdown,
}

#[derive(Debug, Args)]
pub struct PlanArguments {
    /// Root of the consumer repository.
    #[arg(long, default_value = ".")]
    pub repository_root: PathBuf,
    /// Serialization used for the resolved plan.
    #[arg(long, value_enum, default_value = "markdown")]
    pub format: PlanFormat,
    /// Optional repository-relative output file. Stdout is used when omitted.
    #[arg(long)]
    pub output: Option<PathBuf>,
}

#[derive(Debug, Args)]
pub struct HandoffArguments {
    /// Root of the consumer repository.
    #[arg(long, default_value = ".")]
    pub repository_root: PathBuf,
    /// Repository-relative destination for generated handoff files.
    #[arg(long, default_value = ".cache/identity/handoff")]
    pub output_directory: PathBuf,
}

#[derive(Debug, Args)]
pub struct StudioReviewArguments {
    /// Root of the consumer repository.
    #[arg(long, default_value = ".")]
    pub repository_root: PathBuf,
    /// Repository-relative approved handoff exported by the local Brand Kit studio.
    #[arg(long)]
    pub handoff: PathBuf,
    /// Repository-relative immutable Brand Kit view model loaded by the studio.
    #[arg(long)]
    pub release_view_model: PathBuf,
    /// Serialization used for the reconciled plan.
    #[arg(long, value_enum, default_value = "json")]
    pub format: PlanFormat,
    /// Optional repository-relative output file. Stdout is used when omitted.
    #[arg(long)]
    pub output: Option<PathBuf>,
}

#[derive(Debug, Args)]
pub struct V1CompilationArguments {
    /// Root of the consumer repository.
    #[arg(long, default_value = ".")]
    pub repository_root: PathBuf,
    /// Repository-relative authorized root for generated Identity projections.
    #[arg(long, default_value = "assets/identity")]
    pub output_root: PathBuf,
}

#[derive(Clone, Copy, Debug, ValueEnum)]
pub enum HealthFormat {
    Human,
    Json,
}

#[derive(Debug, Args)]
pub struct DoctorArguments {
    /// Diagnostic presentation. Reports omit absolute paths and make no platform-support claim.
    #[arg(long, value_enum, default_value = "human")]
    pub format: HealthFormat,
}

#[derive(Debug, Args)]
pub struct SelfTestArguments {
    /// New private test directory; its parent must exist and an existing destination is refused.
    #[arg(long)]
    pub output_directory: PathBuf,
}
