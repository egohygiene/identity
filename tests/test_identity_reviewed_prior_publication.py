# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Refuse reuse of a reviewed deleted handoff for another source, epoch or bytes."""

import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

SPEC = importlib.util.spec_from_file_location(
    "reviewed_prior_publication", Path(__file__).parents[1] / "scripts/identity_decisions_publication.py")
publication = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(publication)


class ReviewedPriorTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repository = Path(__file__).parents[1]
        self.selected = self.repository / "publication/recovery/prior-native-48257465223-1"
        self.manifest_digest = publication.REVIEWED_PRIOR_MANIFEST
        self.lineage = {"run_id": 48257465223, "run_attempt": 1,
                        "head_sha": publication.REVIEWED_PRIOR_REVISION,
                        "event": "workflow_dispatch", "conclusion": "failure",
                        "deploy_step_conclusion": "success"}

    def missing(self, _path):
        raise ValueError("provider request refused: HTTP 404")

    def native_inputs(self):
        destination = self.root / "publication/recovery/prior-native-48257465223-1"
        shutil.copytree(self.selected, destination)
        return destination

    def call(self, *, lineage=None, provider=None, manifest=None, fetcher=None):
        if manifest is None:
            manifest = json.dumps({"bundle": {"files": [
                {"path": "synthetic-" + str(i), "bytes": 1, "sha256": publication.digest(b"a")}
                for i in range(43)]}}).encode()
        with mock.patch.object(publication, "digest", wraps=publication.digest) as digest:
            # Pin only this synthetic manifest parameter; real reviewed native input hashes stay exact.
            digest.side_effect = lambda raw: self.manifest_digest if raw == manifest else "sha256:" + publication.hashlib.sha256(raw).hexdigest()
            return publication.reviewed_prior_handoff(lineage or self.lineage, manifest,
                provider or self.missing, fetcher or mock.Mock(side_effect=ValueError("stop before HTTP")),
                self.root / "handoff")

    def test_other_run_attempt_source_or_served_manifest_never_admits_refresh(self):
        for change in [{"run_id": 48255990095}, {"run_attempt": 2}, {"head_sha": "a" * 40}]:
            provider = mock.Mock()
            self.assertIsNone(self.call(lineage={**self.lineage, **change}, provider=provider))
            provider.assert_not_called()
        self.manifest_digest = "sha256:" + "a" * 64
        provider = mock.Mock()
        self.assertIsNone(self.call(provider=provider))
        provider.assert_not_called()

    def test_nonmatching_actual_deploy_lifecycle_refuses_before_provider_read(self):
        for change in [{"event": "push"}, {"conclusion": "success"}, {"deploy_step_conclusion": "failure"}]:
            provider = mock.Mock()
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "lineage"):
                self.call(lineage={**self.lineage, **change}, provider=provider)
            provider.assert_not_called()

    def test_missing_is_distinct_from_expiry_visibility_and_transient_provider_errors(self):
        providers = [mock.Mock(return_value={"expired": True}), mock.Mock(return_value={"expired": False}),
                     mock.Mock(side_effect=ValueError("provider request refused: HTTP 403")),
                     mock.Mock(side_effect=ValueError("provider request refused: HTTP 500")),
                     mock.Mock(side_effect=ValueError("provider request unavailable within its bounds"))]
        for provider in providers:
            with self.subTest(provider=provider), self.assertRaises(ValueError):
                self.call(provider=provider)
            self.assertFalse((self.root / "handoff").exists())

    def test_changed_reviewed_input_bytes_refuse_before_any_public_payload_request(self):
        destination = self.native_inputs()
        (destination / "composition-verification.json").write_bytes(b"changed original epoch or hash")
        fetcher = mock.Mock()
        with mock.patch.object(publication, "__file__", str(self.root / "scripts/identity_decisions_publication.py")):
            with self.assertRaisesRegex(ValueError, "input bytes"):
                self.call(fetcher=fetcher)
        fetcher.assert_not_called()
        self.assertFalse((self.root / "handoff/site").exists())

    def test_symbolic_link_cannot_substitute_reviewed_native_inputs(self):
        destination = self.native_inputs()
        path = destination / "consumer-route-baseline.json"
        path.unlink()
        path.symlink_to(self.selected / path.name)
        with mock.patch.object(publication, "__file__", str(self.root / "scripts/identity_decisions_publication.py")):
            with self.assertRaisesRegex(ValueError, "symbolic link"):
                self.call()

    def test_original_native_epoch_is_mandatory_even_with_exact_input_bytes(self):
        with mock.patch.object(publication, "REVIEWED_PRIOR_EPOCH", publication.REVIEWED_PRIOR_EPOCH + 1):
            with self.assertRaisesRegex(ValueError, "original verification epoch"):
                self.call()

    def test_changed_current_baseline_bytes_do_not_become_a_new_recovery_record(self):
        fetcher = mock.Mock(return_value=b"different currently served byte")
        with self.assertRaisesRegex(ValueError, "current bytes"):
            self.call(fetcher=fetcher)
        self.assertEqual(fetcher.call_count, 1)
        self.assertFalse((self.root / "handoff/site/index.html").exists())


if __name__ == "__main__":
    unittest.main()
