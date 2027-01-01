# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Bound the consumer's prior-publication acquisition; native semantics stay with Relay."""

import importlib.util
import io
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import unittest
from unittest import mock
from urllib import error, request
import warnings
import zipfile

SPEC = importlib.util.spec_from_file_location(
    "prior_publication", Path(__file__).parents[1] / "scripts/identity_decisions_publication.py")
publication = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(publication)


class PriorPublicationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()

    def lineage(self):
        return {"run_id": 42, "run_attempt": 2, "head_sha": "a" * 40}

    def artifact(self):
        return {"id": 123, "name": "identity-decisions-publication-" + "a" * 40 + "-42-2",
                "expired": False, "expires_at": "2099-01-01T00:00:00Z", "size_in_bytes": 3,
                "digest": publication.digest(b"zip"), "workflow_run": {"id": 42, "head_sha": "a" * 40}}

    def archive(self, extra=(), metadata=True):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            if metadata:
                archive.writestr("renderer/dist/index.html", b"Current declared site")
                for name in ["consumer-route-baseline.json", "composition-verification.json", "source-binding.json"]:
                    archive.writestr(".relay/repository-intelligence-deployment/" + name, b"{}")
            for name, data in extra:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    if isinstance(name, str) and "\\" in name:
                        # ZipInfo's constructor normalizes backslashes on Windows.
                        # Keep the malformed wire name identical on all test hosts.
                        entry = zipfile.ZipInfo()
                        entry.filename = name
                        name = entry
                    archive.writestr(name, data)
        raw = buffer.getvalue()
        return raw, {"size_in_bytes": len(raw), "digest": publication.digest(raw)}

    def run_data(self, conclusion="failure"):
        run = {"id": 42, "run_attempt": 2, "status": "completed", "conclusion": conclusion,
               "workflow_id": publication.PUBLISHER_WORKFLOW, "path": publication.PUBLISHER_PATH,
               "repository": {"full_name": publication.REPOSITORY},
               "head_repository": {"full_name": publication.REPOSITORY, "private": False},
               "event": "push", "head_branch": "main", "head_sha": "a" * 40,
               "created_at": "2026-10-18T12:14:09Z", "updated_at": "2026-10-18T12:15:59Z"}
        jobs = {"total_count": 1, "jobs": [{"name": "Deploy Identity Brand Kit", "steps": [
            {"name": "Deploy GitHub Pages", "conclusion": "success", "completed_at": "2026-10-18T12:15:53Z"}]}]}
        return run, jobs

    def provider(self, run, jobs):
        return self.provider_records([run], {(run["id"], run["run_attempt"]): jobs})

    def provider_records(self, runs, jobs, attempts=None):
        def read(path):
            if path == "/repos/" + publication.REPOSITORY:
                return {"full_name": publication.REPOSITORY, "private": False,
                        "visibility": "public", "default_branch": "main"}
            if "/workflows/" in path:
                return {"total_count": len(runs), "workflow_runs": runs}
            match = re.search(r"/runs/([0-9]+)/attempts/([0-9]+)(/jobs\?|$)", path)
            self.assertIsNotNone(match, path)
            key = (int(match[1]), int(match[2]))
            if match[3]:
                if match[3].startswith("/jobs"):
                    return jobs.get(key, {"total_count": 0, "jobs": []})
            if attempts and key in attempts:
                return attempts[key]
            return {**next(run for run in runs if run["id"] == key[0]),
                    "run_attempt": key[1], "status": "completed"}
        return read

    def test_successful_deploy_is_retained_even_if_later_live_check_failed(self):
        run, jobs = self.run_data()
        found = publication.prior_deployment(self.provider(run, jobs))
        self.assertEqual(found["run_id"], 42)
        self.assertEqual(found["run_attempt"], 2)
        self.assertEqual(found["conclusion"], "failure")
        self.assertEqual(found["deploy_step_conclusion"], "success")

    def test_skipped_or_failed_deploy_does_not_become_a_prior_point(self):
        run, jobs = self.run_data("success")
        for state in ["failure", "skipped", "cancelled", None]:
            jobs["jobs"][0]["steps"][0]["conclusion"] = state
            with self.subTest(state=state), self.assertRaisesRegex(ValueError, "no actual"):
                publication.prior_deployment(self.provider(run, jobs))

    def test_cross_repository_or_untrusted_branch_deploy_refuses(self):
        for field, replacement in [("head_repository", {"full_name": "other/repo", "private": False}),
                                   ("head_branch", "unreviewed"), ("path", ".github/workflows/other.yml"),
                                   ("workflow_id", 1), ("event", "pull_request")]:
            run, jobs = self.run_data()
            run[field] = replacement
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "untrusted"):
                publication.prior_deployment(self.provider(run, jobs))

    def test_incomplete_job_pages_and_ambiguous_deploys_refuse(self):
        run, jobs = self.run_data()
        jobs["total_count"] = 2
        with self.assertRaisesRegex(ValueError, "incomplete"):
            publication.prior_deployment(self.provider(run, jobs))
        jobs["jobs"].append(jobs["jobs"][0])
        with self.assertRaisesRegex(ValueError, "untrusted"):
            publication.prior_deployment(self.provider(run, jobs))

    def test_visibility_is_checked_before_actions_lookup(self):
        provider = mock.Mock(return_value={"full_name": publication.REPOSITORY, "private": True,
                                           "visibility": "private", "default_branch": "main"})
        with self.assertRaisesRegex(ValueError, "public repository"):
            publication.prior_deployment(provider)
        self.assertEqual(provider.call_count, 1)

    def test_rerun_of_older_created_run_is_selected_by_actual_deploy_clock(self):
        newer, first_jobs = self.run_data()
        newer["run_attempt"] = 1
        older = {**newer, "id": 41, "run_attempt": 2, "created_at": "2026-10-18T10:00:00Z",
                 "updated_at": "2026-10-18T12:30:00Z"}
        later_jobs = json.loads(json.dumps(first_jobs))
        later_jobs["jobs"][0]["steps"][0]["completed_at"] = "2026-10-18T12:29:59Z"
        provider = self.provider_records([newer, older], {(42, 1): first_jobs, (41, 2): later_jobs})
        self.assertEqual(publication.prior_deployment(provider)["run_id"], 41)

    def test_active_retry_can_capture_its_own_previous_successful_attempt(self):
        active, jobs = self.run_data()
        active["status"] = "in_progress"
        previous = {**active, "run_attempt": 1, "status": "completed", "conclusion": "success"}
        provider = self.provider_records([active], {(42, 1): jobs}, {(42, 1): previous})
        with mock.patch.dict(os.environ, {"GITHUB_RUN_ID": "42", "GITHUB_RUN_ATTEMPT": "2"}):
            found = publication.prior_deployment(provider)
        self.assertEqual((found["run_id"], found["run_attempt"]), (42, 1))

    def test_tied_deploy_clock_and_attempt_history_overflow_refuse(self):
        first, jobs = self.run_data()
        first["run_attempt"] = 1
        second = {**first, "id": 41}
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            publication.prior_deployment(self.provider_records([first, second], {(42, 1): jobs, (41, 1): jobs}))
        first["run_attempt"] = 11
        with self.assertRaisesRegex(ValueError, "attempt history"):
            publication.prior_deployment(self.provider(first, jobs))

    def test_artifact_must_bind_exact_run_attempt_source_digest_and_expiry(self):
        artifact = self.artifact()
        provider = mock.Mock(return_value={"total_count": 1, "artifacts": [artifact]})
        self.assertEqual(publication.prior_handoff(self.lineage(), provider)["id"], 123)
        for field, value in [("expires_at", "2000-01-01T00:00:00Z"), ("digest", None),
                             ("workflow_run", {"id": 41, "head_sha": "a" * 40}),
                             ("size_in_bytes", publication.MAX_ARCHIVE_BYTES + 1)]:
            broken = {**artifact, field: value}
            with self.subTest(field=field), self.assertRaises(ValueError):
                publication.prior_handoff(self.lineage(), lambda _: {"total_count": 1, "artifacts": [broken]})
        wrong_attempt = {**artifact, "name": artifact["name"].replace("-42-2", "-42-1")}
        self.assertIsNone(publication.prior_handoff(self.lineage(), lambda _: {"total_count": 1, "artifacts": [wrong_attempt]}))
        self.assertIsNone(publication.prior_handoff(self.lineage(), lambda _: {
            "total_count": 1, "artifacts": [{**artifact, "expired": True}]}))

    def test_ambiguous_or_incomplete_artifact_pages_refuse(self):
        artifact = self.artifact()
        for data in [{"total_count": 2, "artifacts": [artifact]},
                     {"total_count": 2, "artifacts": [artifact, {**artifact, "id": 124}]}]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                publication.prior_handoff(self.lineage(), lambda _: data)

    def test_archive_digest_is_checked_before_any_extraction(self):
        raw, artifact = self.archive()
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            publication.extract_prior_handoff(raw + b"changed", artifact, self.root / "result")
        self.assertFalse((self.root / "result").exists())

    def test_only_current_site_and_native_inputs_are_extracted(self):
        raw, artifact = self.archive(extra=[
            (".relay/repository-intelligence-deployment/rollback-site.tar", b"older rollback"),
            (".relay/repository-intelligence-deployment/prior-composed-site.tar", b"ancestral rollback"),
            ("source.zip", b"not current site")])
        result = self.root / "result"
        publication.extract_prior_handoff(raw, artifact, result)
        self.assertEqual(sorted(p.relative_to(result).as_posix() for p in result.rglob("*") if p.is_file()),
                         ["metadata/composition-verification.json", "metadata/consumer-route-baseline.json",
                          "metadata/source-binding.json", "site/index.html"])

    def test_unsafe_archive_paths_and_duplicate_names_refuse(self):
        for index, name in enumerate(["../outside", "/absolute", "renderer/dist/../escape", "renderer\\dist\\escape", "."]):
            raw, artifact = self.archive(extra=[(name, b"no")])
            with self.subTest(name=name), self.assertRaises(ValueError):
                publication.extract_prior_handoff(raw, artifact, self.root / ("result-" + str(index)))
        for index, names in enumerate([["renderer/dist/index.html"], ["RENDERER/DIST/INDEX.HTML"]]):
            raw, artifact = self.archive(extra=[(names[0], b"duplicate")])
            with self.subTest(names=names), self.assertRaisesRegex(ValueError, "unsafe"):
                publication.extract_prior_handoff(raw, artifact, self.root / ("case-result-" + str(index)))

    def test_symlink_and_expansion_limits_refuse(self):
        link = zipfile.ZipInfo("renderer/dist/link")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        raw, artifact = self.archive(extra=[(link, b"outside")])
        with self.assertRaisesRegex(ValueError, "unsafe"):
            publication.extract_prior_handoff(raw, artifact, self.root / "symlink-result")
        raw, artifact = self.archive()
        with mock.patch.object(publication, "MAX_BYTES", 2), self.assertRaisesRegex(ValueError, "expansion"):
            publication.extract_prior_handoff(raw, artifact, self.root / "size-result")
        with mock.patch.object(publication, "MAX_FILES", 2), self.assertRaisesRegex(ValueError, "member limit"):
            publication.extract_prior_handoff(raw, artifact, self.root / "count-result")

    def test_native_helper_is_not_executed_until_exact_source_hash_matches(self):
        marker = self.root / "unexpected-execution"
        helper = self.root / "helper.py"
        helper.write_text("open(" + repr(str(marker)) + ", 'w').write('unsafe')")
        with self.assertRaisesRegex(ValueError, "source drift"):
            publication.native_verifier(helper)
        self.assertFalse(marker.exists())

    def test_storage_redirect_is_anonymous_and_other_origins_refuse(self):
        original = request.Request("https://api.github.com/repos/egohygiene/identity/actions/artifacts/123/zip",
                                   headers={"Authorization": "Bearer SENTINEL", "Cookie": "SENTINEL_COOKIE"})
        original.add_unredirected_header("Authorization", "Bearer PRIVATE_SENTINEL")
        location = "https://results.blob.core.windows.net/artifact?sig=SIGNED_SENTINEL"
        redirected = publication.ProviderRedirect(True).redirect_request(original, None, 302, "Found", {}, location)
        self.assertEqual(redirected.full_url, location)
        self.assertIsNone(redirected.get_header("Authorization"))
        self.assertIsNone(redirected.get_header("Cookie"))
        for location in ["http://results.blob.core.windows.net/file", "https://other.example/file",
                         "https://user:pass@results.blob.core.windows.net/file"]:
            with self.subTest(location=location), self.assertRaises(ValueError):
                publication.ProviderRedirect(True).redirect_request(original, None, 302, "Found", {}, location)
        with self.assertRaises(ValueError):
            publication.ProviderRedirect(False).redirect_request(original, None, 302, "Found", {},
                                                                 "https://results.blob.core.windows.net/file")

    def test_provider_errors_redact_storage_url_and_credential(self):
        location = "https://results.blob.core.windows.net/file?sig=SIGNED_SENTINEL"
        problem = error.HTTPError(location, 403, "PRIVATE_SENTINEL", {}, None)
        self.addCleanup(problem.close)
        opener = mock.Mock()
        opener.open.side_effect = problem
        with mock.patch.object(publication.request, "build_opener", return_value=opener), \
                self.assertRaisesRegex(ValueError, "HTTP 403") as captured:
            publication.provider_bytes("/repos/egohygiene/identity/actions/artifacts/123/zip", archive=True)
        self.assertNotIn("SENTINEL", str(captured.exception))
        self.assertNotIn("blob.core", str(captured.exception))

    def test_malformed_credential_is_rejected_without_echoing_the_value(self):
        for token in ["PRIVATE_SENTINEL\r\nInjected: yes", "PRIVATE_SENTINEL\x7f", "x" * 4097]:
            with self.subTest(length=len(token)), mock.patch.dict(os.environ, {"GH_TOKEN": token}), \
                    mock.patch.object(publication.request, "build_opener") as opener:
                with self.assertRaisesRegex(ValueError, "unsupported format") as refused:
                    publication.provider_bytes("/repos/" + publication.REPOSITORY)
                self.assertNotIn("SENTINEL", str(refused.exception))
                opener.assert_not_called()

    def test_missing_archive_cannot_bootstrap_an_unreviewed_point(self):
        evidence = self.root / "evidence"
        with mock.patch.object(publication, "native_verifier"), \
                mock.patch.object(publication, "fetch", return_value=b"different native manifest"), \
                mock.patch.object(publication, "prior_deployment", return_value=self.lineage()), \
                mock.patch.object(publication, "prior_handoff", return_value=None), \
                mock.patch.object(publication, "capture_rollback") as brand:
            with self.assertRaisesRegex(ValueError, "reviewed recovery refresh"):
                publication.capture_prior_publication(self.root / "missing-record", evidence,
                                                     self.root / "public-site", self.root / "helper")
            brand.assert_not_called()
        self.assertFalse(list(evidence.rglob("*")))

    def test_wrong_repository_and_malformed_json_fail_closed(self):
        with mock.patch.object(publication.request, "build_opener") as opener:
            for path in ["/repos/egohygiene/identity-evil/actions/runs", "/repos/other/repo", "/repos/egohygiene/identity/../other"]:
                with self.subTest(path=path), self.assertRaises(ValueError):
                    publication.provider_bytes(path)
            opener.assert_not_called()
        for raw in [b'{"id":1,"id":2}', b'{"id":NaN}', b'{"id":1e999}', b'[]']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                publication.document(raw)


if __name__ == "__main__":
    unittest.main()
