// Copyright 2026 Ego Hygiene
// SPDX-License-Identifier: MIT

//! One interpreter selection for initialization, source preflight and diagnostics.

use std::ffi::OsString;

pub(crate) fn executable() -> OsString {
    std::env::var_os("IDENTITY_PYTHON")
        .unwrap_or_else(|| if cfg!(windows) { "python" } else { "python3" }.into())
}
