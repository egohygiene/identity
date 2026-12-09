#!/usr/bin/env python3
# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Print only bounded core-quota facts after an existing source-capture failure."""

from datetime import datetime, timezone
import json
import math
import multiprocessing
import os
import ssl
import time
from urllib import request

ENDPOINT = "https://api.github.com/rate_limit"
MAX_BODY = 64 * 1024
MAX_OUTPUT = 512
REQUEST_SECONDS = 10


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def valid_token(value):
    return (type(value) is str and 0 < len(value) <= 4096
            and all(33 <= ord(character) <= 126 for character in value))


def unique_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError()
        result[key] = value
    return result


def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError()
    return number


def core_projection(value):
    try:
        core = value["resources"]["core"]
        limit, remaining, reset = (core[key] for key in ("limit", "remaining", "reset"))
        if (any(type(number) is not int for number in (limit, remaining, reset))
                or not 1 <= limit <= 2147483647 or not 0 <= remaining <= limit
                or not 0 <= reset <= 253402300799):
            return None
        reset_utc = datetime.fromtimestamp(reset, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        return {"state": "exhausted" if remaining == 0 else "available",
                "core": {"limit": limit, "remaining": remaining, "reset": reset, "reset_utc": reset_utc}}
    except Exception:
        return None


def request_core(token):
    """Exactly one fixed-origin request. Raw errors, headers and bodies never escape."""
    if token is not None and not valid_token(token):
        return None
    try:
        headers = {"Accept": "application/vnd.github+json", "Accept-Encoding": "identity", "Cache-Control": "no-cache",
                   "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "Identity-failure-quota-probe/1"}
        if token is not None:
            headers["Authorization"] = "Bearer " + token
        opener = request.build_opener(NoRedirect(), request.HTTPSHandler(context=ssl.create_default_context()))
        with opener.open(request.Request(ENDPOINT, headers=headers), timeout=REQUEST_SECONDS) as response:
            if response.status != 200 or response.geturl() != ENDPOINT:
                return None
            size = response.headers.get("Content-Length")
            if size is not None and (not size.isascii() or not size.isdigit() or len(size) > 8
                                     or int(size) > MAX_BODY):
                return None
            raw = response.read(MAX_BODY)
            # Refuse at the cap without reading another byte to prove completion.
            if len(raw) >= MAX_BODY or size is not None and len(raw) != int(size):
                return None
        value = json.loads(raw, object_pairs_hook=unique_pairs, parse_float=finite_float,
                           parse_constant=lambda _value: (_ for _ in ()).throw(ValueError()))
        return core_projection(value)
    except Exception:
        return None


def _worker(connection, token):
    try:
        descriptor = os.open(os.devnull, os.O_WRONLY)
        try:
            os.dup2(descriptor, 1)
            os.dup2(descriptor, 2)
        finally:
            if descriptor not in (1, 2):
                os.close(descriptor)
        result = request_core(token)
        raw = json.dumps(result, separators=(",", ":")).encode("ascii")
        if len(raw) <= MAX_OUTPUT:
            connection.send_bytes(raw)
    except BaseException:
        pass
    finally:
        try:
            connection.close()
        except Exception:
            pass


def probe(token):
    """The Linux runner parent stops the request even if DNS or body reads stall."""
    if token is not None and not valid_token(token):
        return None
    process = receiver = sender = None
    try:
        context = multiprocessing.get_context("fork")
        receiver, sender = context.Pipe(duplex=False)
        process = context.Process(target=_worker, args=(sender, token), daemon=True)
        deadline = time.monotonic() + REQUEST_SECONDS
        process.start()
        sender.close()
        process.join(max(0, deadline - time.monotonic()))
        if process.is_alive() or process.exitcode != 0 or not receiver.poll():
            return None
        result = json.loads(receiver.recv_bytes(MAX_OUTPUT))
        # Cross the process boundary with the same closed projection only.
        projected = core_projection({"resources": {"core": result.get("core")}}) if isinstance(result, dict) else None
        return projected if projected == result else None
    except Exception:
        return None
    finally:
        try:
            if process is not None and process.pid is not None:
                if process.is_alive():
                    process.kill()
                process.join(timeout=0.2)
                process.close()
        except Exception:
            pass
        for connection in (receiver, sender):
            try:
                if connection is not None:
                    connection.close()
            except Exception:
                pass


def main():
    token = os.environ.get("GITHUB_TOKEN", "")
    for bucket, selected in (("anonymous", None), ("authenticated", token)):
        try:
            result = probe(selected)
            projected = core_projection({"resources": {"core": result.get("core")}}) if isinstance(result, dict) else None
            result = projected if projected == result else None
        except Exception:
            result = None
        output = {"bucket": bucket, **(result or {"state": "unavailable"})}
        print(json.dumps(output, separators=(",", ":"), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
