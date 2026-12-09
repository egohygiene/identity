#!/usr/bin/env python3
# Copyright 2026 Ego Hygiene
# SPDX-License-Identifier: MIT
"""Compose Identity's Decisions alias and verify the exact deployed site bytes."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
from http.client import HTTPException
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
import tarfile
import tempfile
import time
from urllib import error, parse, request
import zipfile

CANONICAL_URL = "https://identity.egohygiene.io/"
MANIFEST = "intelligence/build-manifest.json"
ALIAS = "decisions/index.html"
ALIAS_HTML = b'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Identity Decisions</title>
<link rel="icon" type="image/png" href="/intelligence/egohygiene.png">
<meta http-equiv="refresh" content="0; url=/intelligence/decisions/">
<link rel="canonical" href="https://identity.egohygiene.io/intelligence/decisions/">
</head><body><p><a href="/intelligence/decisions/">Read Identity Decisions</a></p></body></html>
'''
MAX_BYTES = 32 * 1024 * 1024
MAX_FILES = 512
REPOSITORY = "egohygiene/identity"
PUBLISHER_WORKFLOW = 344619491
PUBLISHER_PATH = ".github/workflows/publish-brand-kit.yml"
PROVENANCE_SHA256 = "44ac325eefb25816ab0d45beef324a3b10579b9d565e661bf3b60d0b7a2cd077"
BOOTSTRAP_RUN = 39126442617
BOOTSTRAP_REVISION = "69d55c1caaa5b3959ed2ffdbbcd1fd69357d87dc"
BOOTSTRAP_MANIFEST = "sha256:e5fd09fce2015dca9ee917de12afa12743cd600d19cca60eb5350219c8a1d01e"
REVIEWED_PRIOR_RUN = 48257465223
REVIEWED_PRIOR_REVISION = "8ba5f5a791c901ebb5e5996a7c2e85d34fd3b8cd"
REVIEWED_PRIOR_MANIFEST = "sha256:a48855578647dd85659a23ff0ce6c72d2ee1ab6a40b7956459f1780e9e15bdc0"
REVIEWED_PRIOR_ARTIFACT = 16260649496
REVIEWED_PRIOR_ARCHIVE = "sha256:5fac84e58297050fd5b260651000bf541037a340458f637a46541153ee0b4e34"
REVIEWED_PRIOR_EPOCH = 1796803627
REVIEWED_PRIOR_INPUTS = {
    "consumer-route-baseline.json": "sha256:284b1bd624ad72a7d58d832eb7a0a338303b9e72c710633e98918af1d50009b6",
    "composition-verification.json": "sha256:e9132b87141c8fed6b86426f1616dede382997c59087ad506c405af9c1f188c2",
    "source-binding.json": "sha256:523c16c3c3ed96138caa62d9f6d1cf0a2aa4b91024232ebe3e29a516cf7c7f50",
}
MAX_API_BYTES = 2 * 1024 * 1024
MAX_ARCHIVE_BYTES = 64 * 1024 * 1024
MAX_CAPTURE_BYTES = 128 * 1024 * 1024
PRIOR_MAXIMUM_AGE = 604800
PRIOR_REQUIRED_ROUTES = ["/", "/brand-kit/", "/intelligence/", "/intelligence/decisions/", "/decisions/"]
PRIOR_ALIASES = [{"route": "/decisions/", "target": "/intelligence/decisions/"}]


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def safe_path(root, relative):
    if (not isinstance(relative, str) or len(relative) > 1024 or "\\" in relative
            or any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ValueError("unsafe relative path")
    path = root.absolute() / relative
    if any(item.is_symlink() for item in (path, *path.parents)):
        raise ValueError(f"symbolic link rejected: {relative}")
    return path


def read_bytes(path):
    if not path.is_file():
        raise ValueError(f"regular file required: {path.name}")
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file exceeds verification byte limit")
    return data


def compose(site):
    target = safe_path(site, "intelligence/decisions/index.html")
    alias = safe_path(site, ALIAS)
    if not target.is_file():
        raise ValueError("generated Decisions target is missing")
    if alias.parent.exists():
        raise ValueError("consumer Decisions route already exists")
    alias.parent.mkdir()
    with alias.open("xb") as output:
        output.write(ALIAS_HTML)


def canonical_origin(url):
    parsed = parse.urlsplit(url)
    return (parsed.scheme, parsed.netloc) == ("https", "identity.egohygiene.io")


class CanonicalRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not canonical_origin(newurl):
            raise ValueError("redirect outside canonical HTTPS origin rejected")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(path, size, timeout):
    url = CANONICAL_URL + parse.quote(path, safe="/")
    req = request.Request(url, headers={"Accept-Encoding": "identity", "Cache-Control": "no-cache"})
    deadline = time.monotonic() + timeout
    with request.build_opener(CanonicalRedirect()).open(req, timeout=timeout) as response:
        if not canonical_origin(response.geturl()):
            raise ValueError("response outside canonical HTTPS origin rejected")
        data = bytearray()
        while len(data) <= size:
            if time.monotonic() >= deadline:
                raise TimeoutError("response deadline exceeded")
            chunk = response.read1(min(65536, size + 1 - len(data)))
            if not chunk:
                break
            data.extend(chunk)
        return bytes(data)


def expectations(site, evidence):
    manifest_bytes = read_bytes(safe_path(site, MANIFEST))
    manifest = json.loads(manifest_bytes)
    baseline = json.loads(read_bytes(safe_path(evidence, "consumer-route-baseline.json")))
    binding = json.loads(read_bytes(safe_path(evidence, "source-binding.json")))
    consumer = {"repository": "egohygiene/identity", "revision": binding["intelligence_revision"]}
    if (not re.fullmatch(r"[0-9a-f]{40}", consumer["revision"])
            or binding["repository"] != consumer["repository"]
            or manifest["consumer"] != consumer or baseline["consumer"] != consumer
            or manifest["generator"]["revision"] != binding["relay_revision"]):
        raise ValueError("source binding, baseline, or build manifest revision drift")
    records = [{"path": MANIFEST, "bytes": len(manifest_bytes), "sha256": digest(manifest_bytes)}]
    records += [{**item, "path": "intelligence/" + item["path"]} for item in manifest["bundle"]["files"]]
    records += [{"path": ALIAS, "bytes": len(ALIAS_HTML), "sha256": digest(ALIAS_HTML)}]
    records += baseline["files"]
    if not 1 <= len(records) <= MAX_FILES or len({r["path"] for r in records}) != len(records):
        raise ValueError("invalid or duplicate deployment inventory")
    for item in records:
        data = read_bytes(safe_path(site, item["path"]))
        if not 0 <= item["bytes"] <= MAX_BYTES or len(data) != item["bytes"] or digest(data) != item["sha256"]:
            raise ValueError(f"local composition drift: {item['path']}")
    return consumer, digest(manifest_bytes), records


def check_live(item, deadline):
    checked = {"path": item["path"], "expected_sha256": item["sha256"], "result": "failed"}
    try:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("live verification deadline exceeded")
        data = fetch(item["path"], item["bytes"], min(10, remaining))
        checked.update(observed_sha256=digest(data), observed_bytes=len(data))
        if len(data) != item["bytes"] or digest(data) != item["sha256"]:
            raise ValueError("deployed bytes differ from expected bytes")
        checked["result"] = "passed"
    except error.HTTPError as exc:
        if item["path"] in (".nojekyll", "CNAME") and exc.code == 404:
            checked.update(result="unavailable", http_status=404, optional=True)
        else:
            checked["error"] = f"HTTP {exc.code}"
    except (OSError, ValueError, HTTPException) as exc:
        checked["error"] = str(exc)[:300]
    return checked


def verify_live(site, evidence, attempts=36, delay=5):
    """Poll the exact inventory within the existing 180-second absolute budget."""
    report_path = safe_path(evidence, "live-verification.json")
    if site.resolve() == evidence.resolve() or site.resolve() in evidence.resolve().parents:
        raise ValueError("verification evidence must remain outside the public site")
    report = {"schema": "identity.decisions-live-verification/v1", "canonical_url": CANONICAL_URL,
              "result": "failed", "attempts": 0, "checked_files": [], "first_failure": None}
    deadline = time.monotonic() + 180
    try:
        consumer, manifest_digest, records = expectations(site, evidence)
        report.update(expected_source=consumer, expected_manifest_sha256=manifest_digest)
        for attempt in range(attempts):
            # Admit this deployment's manifest before checking the remaining bounded inventory.
            checked = [check_live(records[0], deadline)]
            report.update(attempts=attempt + 1, checked_files=checked)
            if checked[0]["result"] == "passed":
                with ThreadPoolExecutor(max_workers=8) as pool:
                    checked.extend(pool.map(lambda item: check_live(item, deadline), records[1:]))
            if len(checked) == len(records) and all(r["result"] in ("passed", "unavailable") for r in checked):
                report["result"] = "passed"
                break
            if report["first_failure"] is None:
                report["first_failure"] = {
                    "attempt": attempt + 1,
                    "observed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                    "checked_files": [dict(item) for item in checked if item["result"] == "failed"],
                }
            if time.monotonic() + delay >= deadline:
                break
            if attempt + 1 < attempts and time.monotonic() + delay < deadline:
                time.sleep(delay)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        report["error"] = str(exc)[:300]
    report["observed_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    evidence.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report["result"] == "passed"


def capture_rollback(record_path, evidence, site):
    """Retain a new archive of exact previously observed bytes, never a rebuilt site."""
    archive_path = safe_path(evidence, "rollback-site.tar")
    copied_record = safe_path(evidence, "rollback-record.json")
    if site.resolve() == evidence.resolve() or site.resolve() in evidence.resolve().parents:
        raise ValueError("rollback evidence must remain outside the public site")
    if archive_path.exists() or copied_record.exists():
        raise ValueError("rollback capture already exists")
    record_bytes = read_bytes(safe_path(record_path.parent, record_path.name))
    record = json.loads(record_bytes)
    files = record["files"]
    if (record.get("schema") != "identity.decisions-publication-rollback/v1"
            or record.get("deploymentUrl") != CANONICAL_URL
            or not re.fullmatch(r"[0-9a-f]{40}", record.get("consumerRevision", ""))
            or not isinstance(files, list) or not 1 <= len(files) <= MAX_FILES
            or record.get("capturedFiles") != len(files)):
        raise ValueError("invalid rollback source record")
    seen = set()
    for item in files:
        path = item["path"]
        safe_path(evidence, path)
        if (path in seen or path.split("/")[0] in ("intelligence", "decisions")
                or not isinstance(item["bytes"], int) or not 0 <= item["bytes"] <= MAX_BYTES
                or not re.fullmatch(r"sha256:[0-9a-f]{64}", item["sha256"])):
            raise ValueError("invalid rollback file inventory")
        seen.add(path)
    inventory = (json.dumps(files, ensure_ascii=True, separators=(",", ":"), sort_keys=True) + "\n").encode()
    if digest(inventory) != record.get("siteDigest") or sum(item["bytes"] for item in files) > 128 * 1024 * 1024:
        raise ValueError("rollback inventory digest or byte limit mismatch")
    evidence.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + 180
    with tempfile.TemporaryDirectory(prefix=".rollback-", dir=evidence) as temporary:
        staging = Path(temporary)
        def capture(item):
            for attempt in range(3):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("rollback capture deadline exceeded")
                try:
                    data = fetch(item["path"], item["bytes"], min(30, remaining))
                except error.HTTPError as exc:
                    if (exc.code != 429 and not 500 <= exc.code < 600) or attempt == 2:
                        raise
                except (OSError, HTTPException):
                    if attempt == 2:
                        raise
                else:
                    break
            if len(data) != item["bytes"] or digest(data) != item["sha256"]:
                raise ValueError(f"rollback bytes differ: {item['path']}")
            destination = safe_path(staging / "site", item["path"])
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(capture, files))
        archive = staging / "rollback-site.tar"
        with tarfile.open(archive, "w", format=tarfile.PAX_FORMAT) as output:
            for item in files:  # Preserve the source helper's inventory order and digest semantics.
                info = tarfile.TarInfo(item["path"])
                info.size, info.mode, info.mtime = item["bytes"], 0o644, 0
                with safe_path(staging / "site", item["path"]).open("rb") as source:
                    output.addfile(info, source)
        captured = {"schema": "identity.decisions-rollback-capture/v1", "result": "passed",
                    "observed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                    "consumer_revision": record["consumerRevision"], "site_digest": record["siteDigest"],
                    "files": len(files), "archive_sha256": digest(archive.read_bytes()),
                    "archive_provenance": "new capture; not the original expired Pages artifact"}
        archive.replace(archive_path)
        copied_record.write_bytes(record_bytes)
        safe_path(evidence, "rollback-capture.json").write_text(json.dumps(captured, indent=2) + "\n")


def document(raw):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise ValueError("duplicate JSON member")
            value[key] = item
        return value
    def invalid_number(_value):
        raise ValueError("non-finite JSON number")
    def finite_number(raw):
        value = float(raw)
        if not math.isfinite(value):
            raise ValueError("non-finite JSON number")
        return value
    value = json.loads(raw, object_pairs_hook=unique, parse_constant=invalid_number, parse_float=finite_number)
    if not isinstance(value, dict):
        raise ValueError("JSON object required")
    return value


def epoch(value):
    if not isinstance(value, str):
        raise ValueError("provider timestamp required")
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if instant.tzinfo is None:
        raise ValueError("provider timestamp must include timezone")
    return int(instant.timestamp())


def positive_id(value):
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ValueError("positive provider identifier required")
    return value


class ProviderRedirect(request.HTTPRedirectHandler):
    def __init__(self, archive):
        self.archive = archive

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = parse.urlsplit(newurl)
        host = target.hostname or ""
        if (not self.archive or target.scheme != "https" or target.username or target.password
                or target.port not in (None, 443)
                or not (host.endswith(".blob.core.windows.net")
                        or host.endswith(".actions.githubusercontent.com")
                        or host.endswith(".githubusercontent.com"))):
            raise ValueError("provider redirect outside approved archive storage")
        # A new anonymous request also drops any future API-only headers/cookies.
        return request.Request(newurl, headers={"Accept-Encoding": "identity",
                                               "User-Agent": "Identity-prior-publication/1"})


def provider_bytes(path, *, archive=False, deadline=None):
    prefix = "/repos/" + REPOSITORY
    if ((path != prefix and not path.startswith(prefix + "/")) or "#" in path or "\\" in path
            or any(part in (".", "..") for part in parse.urlsplit(path).path.split("/"))):
        raise ValueError("provider path outside the selected public repository")
    url = "https://api.github.com" + path
    headers = {"Accept": "application/vnd.github+json", "Accept-Encoding": "identity",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "Identity-prior-publication/1"}
    token = os.environ.get("GH_TOKEN", "")
    if token:
        if len(token) > 4096 or any(not 33 <= ord(char) <= 126 for char in token):
            raise ValueError("provider credential has an unsupported format")
        headers["Authorization"] = "Bearer " + token
    limit = MAX_ARCHIVE_BYTES if archive else MAX_API_BYTES
    deadline = min(deadline, time.monotonic() + 60) if deadline is not None else time.monotonic() + 60
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("prior publication acquisition deadline exceeded")
    req = request.Request(url, headers=headers)
    try:
        with request.build_opener(ProviderRedirect(archive)).open(req, timeout=min(15, remaining)) as response:
            if response.status != 200 or (not archive and response.geturl() != url):
                raise ValueError("unexpected provider response")
            raw = bytearray()
            while len(raw) <= limit:
                if time.monotonic() >= deadline:
                    raise TimeoutError("provider response deadline exceeded")
                chunk = response.read1(min(65536, limit + 1 - len(raw)))
                if not chunk:
                    break
                raw.extend(chunk)
    except error.HTTPError as exc:
        raise ValueError("provider request refused: HTTP " + str(exc.code)) from None
    except (OSError, HTTPException):
        raise ValueError("provider request unavailable within its bounds") from None
    if len(raw) > limit:
        raise ValueError("provider response exceeds byte limit")
    return bytes(raw)


def provider_json(path, *, deadline=None):
    return document(provider_bytes(path, deadline=deadline))


def native_verifier(path):
    raw = read_bytes(safe_path(path.parent, path.name))
    if hashlib.sha256(raw).hexdigest() != PROVENANCE_SHA256:
        raise ValueError("native prior-composition verifier source drift")
    specification = importlib.util.spec_from_file_location("identity_native_prior_provenance", path)
    if specification is None or specification.loader is None:
        raise ValueError("native prior-composition verifier unavailable")
    native = importlib.util.module_from_spec(specification)
    sys.modules[specification.name] = native
    specification.loader.exec_module(native)
    return native


def prior_deployment(provider=None):
    provider = provider or provider_json
    repository = provider("/repos/" + REPOSITORY)
    if (repository.get("full_name") != REPOSITORY or repository.get("private") is not False
            or repository.get("visibility") != "public" or repository.get("default_branch") != "main"):
        raise ValueError("prior publication requires the selected public repository")
    listing = provider("/repos/" + REPOSITORY + "/actions/workflows/" + str(PUBLISHER_WORKFLOW)
                            + "/runs?per_page=100&page=1")
    runs = listing.get("workflow_runs")
    if (not isinstance(runs, list) or len(runs) > 100 or listing.get("total_count") != len(runs)
            or isinstance(listing.get("total_count"), bool)):
        raise ValueError("publisher history is not complete within its bounded window")
    candidates = []
    for listed in runs:
        if not isinstance(listed, dict):
            raise ValueError("publisher run metadata is not an object")
        run_id = positive_id(listed.get("id"))
        latest_attempt = positive_id(listed.get("run_attempt"))
        if latest_attempt > 10:
            raise ValueError("prior deployment attempt history exceeds its bound")
        active = str(run_id) == os.environ.get("GITHUB_RUN_ID")
        active_attempt = os.environ.get("GITHUB_RUN_ATTEMPT", "")
        if active and not re.fullmatch(r"[1-9][0-9]*", active_attempt):
            raise ValueError("active publication attempt identity is unavailable")
        for attempt in range(latest_attempt, 0, -1):
            if active and attempt == int(active_attempt):
                continue
            run = listed if attempt == latest_attempt else provider(
                "/repos/" + REPOSITORY + "/actions/runs/" + str(run_id) + "/attempts/" + str(attempt))
            if run.get("id") != run_id or run.get("run_attempt") != attempt:
                raise ValueError("prior workflow attempt identity drift")
            if run.get("status") != "completed":
                continue
            candidate = prior_deploy_attempt(run, provider)
            if candidate is not None:
                candidates.append(candidate)
    if not candidates:
        raise ValueError("no actual prior deployment in the bounded publisher history")
    latest = max(item["deploy_epoch"] for item in candidates)
    selected = [item for item in candidates if item["deploy_epoch"] == latest]
    if len(selected) != 1:
        raise ValueError("prior deployment completion order is ambiguous")
    return selected[0]


def prior_deploy_attempt(run, provider):
    """Admit an actual deploy, independently of overall run or live-check outcome."""
    run_id, attempt = positive_id(run.get("id")), positive_id(run.get("run_attempt"))
    jobs = provider("/repos/" + REPOSITORY + "/actions/runs/" + str(run_id)
                     + "/attempts/" + str(attempt) + "/jobs?per_page=100&page=1")
    if (not isinstance(jobs.get("jobs"), list) or not isinstance(jobs.get("total_count"), int)
            or isinstance(jobs.get("total_count"), bool)
            or jobs["total_count"] != len(jobs["jobs"]) or jobs["total_count"] > 100
            or not all(isinstance(job, dict) for job in jobs["jobs"])):
        raise ValueError("prior deployment job listing is incomplete")
    deploy = [job for job in jobs["jobs"] if job.get("name") == "Deploy Identity Brand Kit"]
    if any(not isinstance(job.get("steps"), list)
           or not all(isinstance(step, dict) for step in job["steps"]) for job in deploy):
        raise ValueError("prior deployment step metadata is incomplete")
    steps = [step for job in deploy for step in job.get("steps", [])
             if step.get("name") == "Deploy GitHub Pages" and step.get("conclusion") == "success"]
    if not steps:
        return None
    if (len(deploy) != 1 or len(steps) != 1 or run.get("workflow_id") != PUBLISHER_WORKFLOW
            or run.get("path") != PUBLISHER_PATH
            or not isinstance(run.get("repository"), dict)
            or not isinstance(run.get("head_repository"), dict)
            or run["repository"].get("full_name") != REPOSITORY
            or run["head_repository"].get("full_name") != REPOSITORY
            or run["head_repository"].get("private") is not False
            or run.get("event") not in {"push", "workflow_dispatch", "release"}
            or (run.get("event") != "release" and run.get("head_branch") != "main")
            or not isinstance(run.get("head_sha"), str)
            or not re.fullmatch(r"[0-9a-f]{40}", run.get("head_sha", ""))):
        raise ValueError("prior deploy has untrusted workflow or source identity")
    lower = epoch(run.get("run_started_at") or run.get("created_at"))
    upper, deployed = epoch(run.get("updated_at")), epoch(steps[0].get("completed_at"))
    if not lower <= deployed <= upper:
        raise ValueError("prior deployment clock mismatch")
    return {"run_id": run_id, "run_attempt": attempt, "event": run["event"],
            "head_sha": run["head_sha"], "conclusion": run.get("conclusion"),
            "created_epoch": lower, "completed_epoch": upper, "deploy_epoch": deployed,
            "deploy_step_conclusion": "success"}


def prior_handoff(lineage, provider=None):
    provider = provider or provider_json
    result = provider("/repos/" + REPOSITORY + "/actions/runs/" + str(lineage["run_id"])
                           + "/artifacts?per_page=100&page=1")
    artifacts = result.get("artifacts")
    if (not isinstance(artifacts, list) or result.get("total_count") != len(artifacts)
            or isinstance(result.get("total_count"), bool)
            or len(artifacts) > 100 or not all(isinstance(item, dict) for item in artifacts)):
        raise ValueError("prior artifact listing is incomplete")
    pattern = (r"identity-decisions-publication-([0-9a-f]{40})-" + str(lineage["run_id"])
               + "-" + str(lineage["run_attempt"]))
    selected = [item for item in artifacts if re.fullmatch(pattern, item.get("name", ""))]
    if len(selected) > 1:
        raise ValueError("ambiguous prior publication handoff")
    if not selected or selected[0].get("expired") is True:
        return None
    artifact = selected[0]
    source = artifact.get("workflow_run", {})
    if (not isinstance(source, dict) or artifact.get("expired") is not False
            or epoch(artifact.get("expires_at")) <= int(time.time())
            or source.get("id") != lineage["run_id"] or source.get("head_sha") != lineage["head_sha"]
            or not isinstance(artifact.get("size_in_bytes"), int)
            or isinstance(artifact.get("size_in_bytes"), bool)
            or not 0 < artifact["size_in_bytes"] <= MAX_ARCHIVE_BYTES
            or not isinstance(artifact.get("digest"), str)
            or not re.fullmatch(r"sha256:[0-9a-f]{64}", artifact.get("digest", ""))):
        raise ValueError("prior handoff expiry, source or digest is invalid")
    positive_id(artifact.get("id"))
    return artifact


def extract_prior_handoff(raw, artifact, destination):
    if len(raw) != artifact["size_in_bytes"] or digest(raw) != artifact["digest"]:
        raise ValueError("prior handoff archive digest mismatch")
    metadata = {"consumer-route-baseline.json", "composition-verification.json", "source-binding.json"}
    seen, total = set(), 0
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = archive.infolist()
        if not 1 <= len(members) <= MAX_FILES:
            raise ValueError("prior handoff member limit")
        for member in members:
            name = member.filename.rstrip("/")
            safe_path(destination, name)
            kind = stat.S_IFMT(member.external_attr >> 16)
            if (member.filename != member.orig_filename or name.casefold() in seen
                    or member.flag_bits & 1 or kind not in (0, stat.S_IFREG, stat.S_IFDIR)
                    or member.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                raise ValueError("unsafe prior handoff member")
            seen.add(name.casefold())
            total += member.file_size
            if member.file_size > MAX_BYTES or total > MAX_CAPTURE_BYTES:
                raise ValueError("prior handoff expansion limit")
            if member.is_dir():
                continue
            if name.startswith("renderer/dist/"):
                relative = "site/" + name.removeprefix("renderer/dist/")
            elif name.startswith(".relay/repository-intelligence-deployment/") and name.rsplit("/", 1)[-1] in metadata:
                relative = "metadata/" + name.rsplit("/", 1)[-1]
            else:
                # Never retain the preceding handoff ZIP, diagnostics or ancestral rollback archives.
                continue
            target = safe_path(destination, relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as output:
                output.write(archive.read(member))
    if not all(safe_path(destination / "metadata", name).is_file() for name in metadata):
        raise ValueError("prior handoff lacks native composition evidence")


def require_main_ancestry(revision, main, provider=None):
    provider = provider or provider_json
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("prior source revision is invalid")
    if revision != main:
        # GitHub includes potentially huge patches only on page one. Ancestry metadata
        # is retained on page two; no file patches or commit messages are needed here.
        comparison = provider("/repos/" + REPOSITORY + "/compare/" + revision + "..." + main
                              + "?per_page=1&page=2")
        if (comparison.get("status") not in {"ahead", "identical"}
                or comparison.get("base_commit", {}).get("sha") != revision):
            raise ValueError("prior source is not on the declared main lineage")


def exact_site_records(native, site, baseline, manifest):
    files = native.file_inventory(site)
    expected = {row["path"] for row in baseline["files"]}
    expected |= {"intelligence/" + row["path"] for row in manifest["bundle"]["files"]}
    expected |= {MANIFEST, ALIAS}
    if (len(files) > MAX_FILES or sum(row["bytes"] for row in files) > MAX_CAPTURE_BYTES
            or {row["path"] for row in files} != expected):
        raise ValueError("prior composition has missing or undeclared site files")
    return files


def reviewed_prior_handoff(lineage, live_manifest, provider, fetcher, destination):
    """Use only the exact reviewed native inputs whose actual prior ZIP was deleted."""
    if ((lineage.get("run_id"), lineage.get("run_attempt"), lineage.get("head_sha"))
            != (REVIEWED_PRIOR_RUN, 1, REVIEWED_PRIOR_REVISION)
            or digest(live_manifest) != REVIEWED_PRIOR_MANIFEST):
        return None
    if (lineage.get("event") != "workflow_dispatch" or lineage.get("conclusion") != "failure"
            or lineage.get("deploy_step_conclusion") != "success"):
        raise ValueError("reviewed prior deployment lineage differs")
    try:
        provider("/repos/" + REPOSITORY + "/actions/artifacts/" + str(REVIEWED_PRIOR_ARTIFACT))
    except ValueError as exc:
        if str(exc) != "provider request refused: HTTP 404":
            raise
    else:
        raise ValueError("reviewed prior refresh requires the exact deleted provider artifact")
    source = Path(__file__).resolve().parents[1] / "publication/recovery/prior-native-48257465223-1"
    metadata = destination / "metadata"
    metadata.mkdir(parents=True)
    for name, expected in REVIEWED_PRIOR_INPUTS.items():
        raw = read_bytes(safe_path(source, name))
        if digest(raw) != expected:
            raise ValueError("reviewed prior native input bytes differ")
        document(raw)
        (metadata / name).write_bytes(raw)
    baseline = document(read_bytes(metadata / "consumer-route-baseline.json"))
    retained = document(read_bytes(metadata / "composition-verification.json"))
    if retained.get("verified_epoch") != REVIEWED_PRIOR_EPOCH:
        raise ValueError("reviewed prior original verification epoch differs")
    manifest = document(live_manifest)
    records = list(baseline["files"])
    records += [{**row, "path": "intelligence/" + row["path"]} for row in manifest["bundle"]["files"]]
    records += [{"path": MANIFEST, "bytes": len(live_manifest), "sha256": digest(live_manifest)},
                {"path": ALIAS, "bytes": len(ALIAS_HTML), "sha256": digest(ALIAS_HTML)}]
    if (len(records) != 85 or len({row["path"] for row in records}) != 85
            or any(not isinstance(row["bytes"], int) or isinstance(row["bytes"], bool)
                   or not 0 <= row["bytes"] <= MAX_BYTES for row in records)
            or sum(row["bytes"] for row in records) > MAX_CAPTURE_BYTES):
        raise ValueError("reviewed prior declared inventory differs")
    site = destination / "site"
    for row in records:
        target = safe_path(site, row["path"])
        raw = fetcher(row["path"], row["bytes"])
        if len(raw) != row["bytes"] or digest(raw) != row["sha256"]:
            raise ValueError("reviewed prior current bytes differ from retained native evidence")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    return {"id": REVIEWED_PRIOR_ARTIFACT, "digest": REVIEWED_PRIOR_ARCHIVE,
            "provider_availability": "deleted: exact artifact metadata HTTP404 after whole-run rerun",
            "original_archive_downloaded_now": False,
            "native_input_sha256": REVIEWED_PRIOR_INPUTS.copy()}


def capture_prior_publication(record_path, evidence, site, helper_path, github_output=None):
    """Recover current bytes using a native prior handoff, or one exact historical bootstrap."""
    if site.resolve() == evidence.resolve() or site.resolve() in evidence.resolve().parents:
        raise ValueError("prior evidence must remain outside the public site")
    if github_output is not None:
        safe_path(github_output.parent, github_output.name)
        if site.resolve() == github_output.resolve() or site.resolve() in github_output.resolve().parents:
            raise ValueError("runner output must remain outside the public site")
    native = native_verifier(helper_path)
    deadline = time.monotonic() + 180
    def api(path):
        return provider_json(path, deadline=deadline)
    def current_bytes(path, size):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("prior publication acquisition deadline exceeded")
        return fetch(path, size, min(10, remaining))
    live_manifest = current_bytes(MANIFEST, MAX_API_BYTES)
    if len(live_manifest) > MAX_API_BYTES:
        raise ValueError("prior native manifest exceeds byte limit")
    lineage = prior_deployment(api)
    artifact = prior_handoff(lineage, api)
    evidence.mkdir(parents=True, exist_ok=True)
    targets = ["prior-composed-site.tar", "prior-composition-capture.json", "prior-composition-verification.json",
               "rollback-site.tar", "rollback-record.json", "rollback-capture.json"]
    if any(safe_path(evidence, name).exists() for name in targets):
        raise ValueError("prior recovery output already exists")
    with tempfile.TemporaryDirectory(prefix=".prior-", dir=evidence) as temporary:
        staging = Path(temporary)
        prior_site = staging / "site"
        reviewed = (reviewed_prior_handoff(lineage, live_manifest, api, current_bytes, staging / "handoff")
                    if artifact is None else None)
        retained_inputs = artifact is not None or reviewed is not None
        if not retained_inputs:
            if (lineage["run_id"] != BOOTSTRAP_RUN or lineage["run_attempt"] != 1
                    or lineage["head_sha"] != BOOTSTRAP_REVISION or digest(live_manifest) != BOOTSTRAP_MANIFEST):
                raise ValueError("unavailable or expired prior handoff requires a separately reviewed recovery refresh")
            original = document(read_bytes(safe_path(record_path.parent, record_path.name)))
            if original.get("consumerRevision") != BOOTSTRAP_REVISION:
                raise ValueError("historical bootstrap source mismatch")
            capture_rollback(record_path, staging / "brand", site)
            with tarfile.open(staging / "brand/rollback-site.tar") as archive:
                for row in original["files"]:
                    member = archive.getmember(row["path"])
                    if not member.isfile():
                        raise ValueError("bootstrap Brand Kit archive member is not regular")
                    target = safe_path(prior_site, row["path"])
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.extractfile(member).read())
            baseline = native.capture_baseline(site=prior_site, repository=REPOSITORY,
                                               revision=BOOTSTRAP_REVISION, managed_route_prefix="/intelligence/")
            manifest = document(live_manifest)
            records = [{"path": MANIFEST, "bytes": len(live_manifest), "sha256": digest(live_manifest)}]
            records += [{**row, "path": "intelligence/" + row["path"]} for row in manifest["bundle"]["files"]]
            records += [{"path": ALIAS, "bytes": len(ALIAS_HTML), "sha256": digest(ALIAS_HTML)}]
            for row in records:
                raw = current_bytes(row["path"], row["bytes"])
                if len(raw) != row["bytes"] or digest(raw) != row["sha256"]:
                    raise ValueError("historical native payload differs from the selected current bytes")
                target = safe_path(prior_site, row["path"])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(raw)
            verified_epoch = lineage["completed_epoch"]
            publisher = BOOTSTRAP_REVISION
            mode = "exact-historical-bootstrap; original archive expired and not rehashed"
        else:
            if artifact is not None:
                raw = provider_bytes("/repos/" + REPOSITORY + "/actions/artifacts/"
                                     + str(artifact["id"]) + "/zip", archive=True, deadline=deadline)
                extract_prior_handoff(raw, artifact, staging / "handoff")
            source_site = staging / "handoff/site"
            metadata = staging / "handoff/metadata"
            binding = document(read_bytes(metadata / "source-binding.json"))
            baseline = document(read_bytes(metadata / "consumer-route-baseline.json"))
            retained = document(read_bytes(metadata / "composition-verification.json"))
            manifest = document(read_bytes(source_site / MANIFEST))
            manifest_consumer = native.require_object(manifest.get("consumer"), "prior native consumer")
            manifest_generator = native.require_object(manifest.get("generator"), "prior native generator")
            publisher = (re.fullmatch(r"identity-decisions-publication-([0-9a-f]{40})-\d+-\d+", artifact["name"])[1]
                         if artifact is not None else REVIEWED_PRIOR_REVISION)
            if (binding.get("repository") != REPOSITORY or binding.get("publisher_revision") != publisher
                    or binding.get("intelligence_revision") != manifest_consumer.get("revision")
                    or binding.get("relay_revision") != manifest_generator.get("revision")
                    or read_bytes(source_site / MANIFEST) != live_manifest):
                raise ValueError("prior handoff source binding or actual served native manifest differs")
            release = native.require_object(binding.get("brand_kit_release"), "prior release binding")
            public_site = document(read_bytes(source_site / "site.json"))
            public_release = native.require_object(public_site.get("release"), "prior public release")
            if (set(release) != {"tag", "revision"}
                    or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", release.get("tag", ""))
                    or not re.fullmatch(r"[0-9a-f]{40}", release.get("revision", ""))
                    or public_site.get("canonicalUrl") != CANONICAL_URL
                    or public_release.get("tag") != release["tag"]
                    or public_release.get("commit") != release["revision"]):
                raise ValueError("prior stable Brand Kit release binding differs")
            verified_epoch = retained.get("verified_epoch")
            if (not isinstance(verified_epoch, int) or isinstance(verified_epoch, bool)
                    or not lineage["created_epoch"] <= verified_epoch <= lineage["deploy_epoch"]
                    or retained.get("maximum_source_age_seconds") != PRIOR_MAXIMUM_AGE):
                raise ValueError("prior native verification clock or age policy drift")
            source_records = exact_site_records(native, source_site, baseline, manifest)
            if native.inventory_digest(source_records) != retained.get("composition", {}).get("site_digest"):
                raise ValueError("prior handoff native site digest differs")
            controls = []
            for row in source_records:
                try:
                    data = current_bytes(row["path"], row["bytes"])
                except error.HTTPError as exc:
                    selected = read_bytes(safe_path(source_site, row["path"]))
                    expected = {".nojekyll": b"", "CNAME": b"identity.egohygiene.io\n"}
                    if exc.code != 404 or row["path"] not in expected or selected != expected[row["path"]]:
                        raise
                    data = selected
                    controls.append(row["path"])
                if len(data) != row["bytes"] or digest(data) != row["sha256"]:
                    raise ValueError("current prior-site bytes differ from the authenticated handoff")
                target = safe_path(prior_site, row["path"])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            mode = ("current-HTTPS capture authenticated by an unexpired same-attempt publication handoff"
                    if artifact is not None else "source-reviewed current-HTTPS capture with exact retained native inputs; original handoff deleted, not downloaded now")
        native_manifest = document(read_bytes(prior_site / MANIFEST))
        consumer = native.require_object(native_manifest.get("consumer"), "prior native consumer")
        generator = native.require_object(native_manifest.get("generator"), "prior native generator")
        if consumer.get("repository") != REPOSITORY or generator.get("repository") != "egohygiene/relay":
            raise ValueError("prior native repository identity differs")
        native.validate_revision(generator.get("revision"), "prior native generator revision")
        main = api("/repos/" + REPOSITORY + "/git/ref/heads/main").get("object", {}).get("sha")
        if not re.fullmatch(r"[0-9a-f]{40}", main or ""):
            raise ValueError("public main revision unavailable")
        require_main_ancestry(publisher, main, api)
        require_main_ancestry(consumer.get("revision", ""), publisher, api)
        commit = api("/repos/" + REPOSITORY + "/git/commits/" + consumer["revision"])
        if commit.get("sha") != consumer["revision"] or epoch(commit.get("committer", {}).get("date")) != native_manifest.get("source_epoch"):
            raise ValueError("prior native source epoch differs from its immutable commit")
        baseline_path = staging / "consumer-route-baseline.json"
        native.write_json(baseline_path, baseline)
        verification = native.verify_composition(site=prior_site, intelligence=prior_site / "intelligence",
            manifest_path=prior_site / MANIFEST, baseline_path=baseline_path, repository=REPOSITORY,
            consumer_revision=consumer["revision"], relay_revision=generator.get("revision", ""),
            verified_epoch=verified_epoch, maximum_age=PRIOR_MAXIMUM_AGE,
            required_routes=PRIOR_REQUIRED_ROUTES, aliases=PRIOR_ALIASES)
        records = exact_site_records(native, prior_site, baseline, native_manifest)
        if retained_inputs and verification != retained:
            raise ValueError("prior native composition proof is not reproducible")
        if current_bytes(MANIFEST, MAX_API_BYTES) != live_manifest:
            raise ValueError("served native prior manifest changed during capture")
        if artifact is not None and epoch(artifact["expires_at"]) <= int(time.time()):
            raise ValueError("prior handoff expired during capture")
        if retained_inputs:
            brand = [row for row in records if row["path"].split("/")[0] not in {"intelligence", "decisions"}
                     and row["path"] not in controls]
            current = {"schema": "identity.decisions-publication-rollback/v1", "deploymentUrl": CANONICAL_URL,
                       "consumerRevision": publisher, "capturedFiles": len(brand), "files": brand,
                       "siteDigest": native.inventory_digest(brand), "sourceDeployment": lineage,
                       "captureMethod": mode, "observedAt": datetime.now(timezone.utc).isoformat(),
                       "unservedControlsRetainedOnlyInCompleteArchive": controls}
            selected = staging / "current-brand-record.json"
            selected.write_text(json.dumps(current, indent=2) + "\n")
            capture_rollback(selected, staging / "brand", site)
        archive_path = staging / "prior-composed-site.tar"
        with tarfile.open(archive_path, "w", format=tarfile.PAX_FORMAT) as archive:
            for row in records:
                info = tarfile.TarInfo(row["path"])
                info.size, info.mode, info.mtime = row["bytes"], 0o644, 0
                with safe_path(prior_site, row["path"]).open("rb") as source:
                    archive.addfile(info, source)
        receipt = {"schema": "identity.decisions-rollback-capture/v1", "result": "passed",
                   "observed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                   "consumer_revision": consumer["revision"], "publisher_revision": publisher,
                   "generator_revision": generator["revision"], "site_digest": native.inventory_digest(records),
                   "files": len(records), "archive_sha256": digest(archive_path.read_bytes()),
                   "archive_provenance": mode, "provider": lineage,
                   "prior_manifest_sha256": digest(live_manifest), "historical_verified_epoch": verified_epoch,
                   "verification_epoch_role": "Retained native verification epoch" if retained_inputs
                   else "New native historical replay at the original provider completed bound; not the expired private receipt epoch",
                   "maximum_source_age_seconds": PRIOR_MAXIMUM_AGE, "new_deployment_eligibility": "not-established",
                   "retained_source_controls_not_claimed_as_HTTP": controls if retained_inputs else [],
                   "prior_handoff": {key: artifact[key] for key in ("id", "name", "digest", "expires_at")}
                   if artifact is not None else None,
                   "retained_content": "Only current declared site bytes and native proof; no prior ZIP or ancestral recovery archives"}
        if reviewed is not None:
            receipt["reviewed_deleted_handoff"] = reviewed
        native.write_json(staging / "prior-composition-verification.json", verification)
        (staging / "prior-composition-capture.json").write_text(json.dumps(receipt, indent=2) + "\n")
        for name in targets:
            source = staging / name if name.startswith("prior-") else staging / "brand" / name
            source.replace(safe_path(evidence, name))
        if github_output is not None:
            brand_record = document(read_bytes(evidence / "rollback-record.json"))
            with github_output.open("a", encoding="utf-8") as output:
                output.write("revision=" + brand_record["consumerRevision"] + "\n")
                output.write("site-digest=" + brand_record["siteDigest"] + "\n")
                output.write("url=" + CANONICAL_URL + "\n")
        print("Verified current prior composition and Brand Kit recovery; no deployment performed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--operation", choices=("compose", "verify-live", "capture-rollback", "capture-prior"), required=True)
    parser.add_argument("--site-directory", type=Path, default=Path("renderer/dist"))
    parser.add_argument("--canonical-url", required=True)
    parser.add_argument("--evidence-directory", type=Path, default=Path(".relay/repository-intelligence-deployment"))
    parser.add_argument("--rollback-record", type=Path)
    parser.add_argument("--provenance-helper", type=Path)
    parser.add_argument("--github-output", type=Path)
    args = parser.parse_args()
    try:
        if args.canonical_url != CANONICAL_URL:
            raise ValueError("only the configured Identity HTTPS origin is supported")
        if args.operation == "capture-prior":
            if args.rollback_record is None or args.provenance_helper is None:
                raise ValueError("capture-prior requires a bootstrap record and native provenance helper")
            capture_prior_publication(args.rollback_record, args.evidence_directory, args.site_directory,
                                      args.provenance_helper, args.github_output)
            return 0
        if args.operation == "capture-rollback":
            if args.rollback_record is None:
                raise ValueError("--rollback-record is required for capture-rollback")
            capture_rollback(args.rollback_record, args.evidence_directory, args.site_directory)
            return 0
        if args.operation == "compose":
            compose(args.site_directory)
            return 0
        return 0 if verify_live(args.site_directory, args.evidence_directory) else 1
    except (OSError, ValueError, KeyError, TypeError, HTTPException, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Publication verification failed: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
