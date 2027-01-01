# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Keep the quota diagnostic fixed-origin, finite, failure-only and non-leaking."""

from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
import multiprocessing
import os
from pathlib import Path
import ssl
import sys
import tempfile
import time
import unittest
from unittest import mock

SPEC = importlib.util.spec_from_file_location(
    "identity_quota", Path(__file__).parents[1] / "scripts/identity_github_quota_probe.py")
quota = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(quota)
SENTINEL = "ghs_PRIVATE_QUOTA_SENTINEL"


class QuotaTests(unittest.TestCase):
    def document(self, **changes):
        return {"resources": {"core": {"limit": 60, "remaining": 2, "reset": 1700000000, **changes},
                              "search": {"login": SENTINEL}}, "user": SENTINEL}

    def response(self, raw=None, **changes):
        raw = json.dumps(self.document()).encode() if raw is None else raw
        response = mock.MagicMock()
        response.__enter__.return_value = response
        response.status = changes.get("status", 200)
        response.geturl.return_value = changes.get("url", quota.ENDPOINT)
        response.headers = changes.get("headers", {"Content-Length": str(len(raw))})
        response.read.return_value = raw
        return response

    def request(self, token=None, response=None, error=None):
        opener = mock.Mock()
        opener.open.side_effect = error
        if error is None:
            opener.open.return_value = response or self.response()
        with mock.patch.object(quota.request, "build_opener", return_value=opener) as build:
            output, errors = io.StringIO(), io.StringIO()
            with redirect_stdout(output), redirect_stderr(errors):
                result = quota.request_core(token)
        self.assertEqual(output.getvalue(), "")
        self.assertEqual(errors.getvalue(), "")
        return result, opener, build

    def test_only_closed_core_fields_cross_response_boundary(self):
        result, opener, build = self.request()
        self.assertEqual(result, {"state": "available", "core": {
            "limit": 60, "remaining": 2, "reset": 1700000000, "reset_utc": "2023-11-14T22:13:20Z"}})
        self.assertNotIn(SENTINEL, json.dumps(result))
        self.assertEqual(opener.open.call_count, 1)
        self.assertEqual(opener.open.call_args.kwargs["timeout"], 10)
        self.assertTrue(any(isinstance(item, quota.NoRedirect) for item in build.call_args.args))
        https = next(item for item in build.call_args.args if isinstance(item, quota.request.HTTPSHandler))
        self.assertEqual(https._context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(https._context.check_hostname)

    def test_exact_fixed_origin_and_anonymous_request_has_no_token(self):
        _, opener, _ = self.request()
        req = opener.open.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.github.com/rate_limit")
        self.assertFalse(req.has_header("Authorization"))
        self.assertFalse(req.has_header("Cookie"))
        self.assertEqual(req.get_header("Accept-encoding"), "identity")
        self.assertEqual(req.get_header("Cache-control"), "no-cache")
        _, opener, _ = self.request(SENTINEL)
        self.assertEqual(opener.open.call_args.args[0].full_url, quota.ENDPOINT)
        self.assertEqual(opener.open.call_args.args[0].get_header("Authorization"), "Bearer " + SENTINEL)

    def test_no_redirect_target_is_accepted_or_receives_authorization(self):
        handler = quota.NoRedirect()
        req = quota.request.Request(quota.ENDPOINT, headers={"Authorization": "Bearer " + SENTINEL})
        for target in ["https://api.github.com/rate_limit", "https://untrusted.invalid/", "http://api.github.com/rate_limit"]:
            self.assertIsNone(handler.redirect_request(req, None, 302, "redirect", {}, target))
        result, _, _ = self.request(response=self.response(url="https://untrusted.invalid/"))
        self.assertIsNone(result)

    def test_invalid_tokens_refuse_before_header_or_network_construction(self):
        class StringSubclass(str):
            pass
        for token in ["", "bad\n" + SENTINEL, "bad\r" + SENTINEL, "bad\t" + SENTINEL,
                      "bad " + SENTINEL, "x" * 4097, "é" + SENTINEL, StringSubclass(SENTINEL)]:
            with self.subTest(token_type=type(token).__name__):
                result, opener, build = self.request(token)
                self.assertIsNone(result)
                opener.open.assert_not_called()
                build.assert_not_called()

    def test_builtin_integer_and_range_admission_rejects_token_shaped_numbers(self):
        for change in [{"limit": True}, {"remaining": False}, {"reset": True}, {"limit": "60"},
                       {"remaining": SENTINEL}, {"reset": SENTINEL}, {"limit": 60.0},
                       {"remaining": -1}, {"remaining": 61}, {"limit": 0},
                       {"limit": 2147483648}, {"reset": -1}, {"reset": 253402300800}]:
            self.assertIsNone(quota.core_projection(self.document(**change)))
        self.assertEqual(quota.core_projection(self.document(remaining=0))["state"], "exhausted")

    def test_malformed_missing_duplicate_and_nonfinite_json_is_unavailable(self):
        for raw in [b"not JSON " + SENTINEL.encode(), b"{}", b'{"resources":[]}', b'{"resources":{"core":{}}}',
                    b'{"resources":{},"resources":{}}', b'{"unused":NaN}', b'{"unused":1e999}']:
            result, opener, _ = self.request(response=self.response(raw))
            self.assertIsNone(result)
            self.assertEqual(opener.open.call_count, 1)

    def test_response_read_stays_below_64KiB_without_retry(self):
        response = self.response(b"x" * quota.MAX_BODY, headers={})
        result, opener, _ = self.request(response=response)
        self.assertIsNone(result)
        response.read.assert_called_once_with(64 * 1024)
        self.assertEqual(opener.open.call_count, 1)
        for size in [str(quota.MAX_BODY + 1), SENTINEL, "１", "-1"]:
            response = self.response(headers={"Content-Length": size})
            result, _, _ = self.request(response=response)
            self.assertIsNone(result)
            response.read.assert_not_called()

    def test_http_socket_and_raw_exception_cases_never_render_exception(self):
        for error in [OSError(SENTINEL), ValueError(SENTINEL), TimeoutError(SENTINEL)]:
            result, opener, _ = self.request(SENTINEL, error=error)
            self.assertIsNone(result)
            self.assertEqual(opener.open.call_count, 1)
        result, _, _ = self.request(response=self.response(status=403))
        self.assertIsNone(result)
        result, _, _ = self.request(response=self.response(headers={"Content-Length": "1"}))
        self.assertIsNone(result)

    def test_main_probes_only_two_closed_buckets_and_sanitizes_again(self):
        output, errors = io.StringIO(), io.StringIO()
        available = quota.core_projection(self.document())
        with mock.patch.dict(quota.os.environ, {"GITHUB_TOKEN": SENTINEL}):
            with mock.patch.object(quota, "probe", side_effect=[available, ValueError(SENTINEL)]) as probe:
                with redirect_stdout(output), redirect_stderr(errors):
                    self.assertEqual(quota.main(), 0)
        self.assertEqual(probe.call_args_list, [mock.call(None), mock.call(SENTINEL)])
        lines = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual([line["bucket"] for line in lines], ["anonymous", "authenticated"])
        self.assertEqual(lines[1], {"bucket": "authenticated", "state": "unavailable"})
        self.assertNotIn(SENTINEL, output.getvalue() + errors.getvalue())
        self.assertEqual(errors.getvalue(), "")
        with mock.patch.dict(quota.os.environ, {"GITHUB_TOKEN": SENTINEL}):
            with mock.patch.object(quota, "probe", return_value={**available, "private": SENTINEL}):
                output = io.StringIO()
                with redirect_stdout(output):
                    quota.main()
                self.assertTrue(all(json.loads(line)["state"] == "unavailable" for line in output.getvalue().splitlines()))
                self.assertNotIn(SENTINEL, output.getvalue())

    def test_parent_deadline_terminates_stalled_DNS_or_body_worker(self):
        before = {child.pid for child in multiprocessing.active_children()}
        def stalled(_connection, _token):
            time.sleep(2)
        start = time.monotonic()
        with mock.patch.object(quota, "_worker", stalled), mock.patch.object(quota, "REQUEST_SECONDS", 0.05):
            self.assertIsNone(quota.probe(None))
        self.assertLess(time.monotonic() - start, 0.5)
        self.assertEqual({child.pid for child in multiprocessing.active_children()}, before)

    def test_process_boundary_admits_only_closed_bounded_output(self):
        if "fork" not in multiprocessing.get_all_start_methods():
            # The Linux-only quota diagnostic must fail closed on other hosts.
            with mock.patch.object(quota, "request_core") as request:
                self.assertIsNone(quota.probe(None))
                request.assert_not_called()
            return
        available = quota.core_projection(self.document())
        with mock.patch.object(quota, "request_core", return_value=available):
            self.assertEqual(quota.probe(None), available)
        def oversized(connection, _token):
            connection.send_bytes(b"x" * (quota.MAX_OUTPUT + 1))
            connection.close()
        with mock.patch.object(quota, "_worker", oversized):
            self.assertIsNone(quota.probe(None))

    def test_child_file_descriptors_cannot_forward_prints_or_raw_exceptions(self):
        def noisy(_token):
            os.write(1, SENTINEL.encode())
            os.write(2, SENTINEL.encode())
            print(SENTINEL, flush=True)
            print(SENTINEL, file=sys.stderr, flush=True)
            raise ValueError(SENTINEL)
        sys.stdout.flush()
        sys.stderr.flush()
        with tempfile.TemporaryFile() as observed:
            saved = os.dup(1), os.dup(2)
            try:
                os.dup2(observed.fileno(), 1)
                os.dup2(observed.fileno(), 2)
                with mock.patch.object(quota, "request_core", noisy):
                    result = quota.probe(SENTINEL)
            finally:
                os.dup2(saved[0], 1)
                os.dup2(saved[1], 2)
                os.close(saved[0])
                os.close(saved[1])
            observed.seek(0)
            leaked = observed.read()
        self.assertIsNone(result)
        self.assertEqual(leaked, b"")

    def test_process_cleanup_errors_cannot_escape_or_leak(self):
        context = mock.Mock()
        receiver, sender = mock.Mock(), mock.Mock()
        receiver.close.side_effect = ValueError(SENTINEL)
        sender.close.side_effect = ValueError(SENTINEL)
        context.Pipe.return_value = receiver, sender
        process = context.Process.return_value
        process.pid = 123
        process.start.side_effect = ValueError(SENTINEL)
        process.is_alive.side_effect = ValueError(SENTINEL)
        output, errors = io.StringIO(), io.StringIO()
        with mock.patch.object(quota.multiprocessing, "get_context", return_value=context):
            with redirect_stdout(output), redirect_stderr(errors):
                self.assertIsNone(quota.probe(SENTINEL))
        self.assertEqual(output.getvalue() + errors.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
