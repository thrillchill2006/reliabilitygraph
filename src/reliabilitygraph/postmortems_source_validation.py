"""Bounded transport checks for original and archived Postmortems.app URLs."""

from __future__ import annotations

import argparse
import json
import socket
import ssl
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal, cast
from urllib.parse import parse_qsl, urlsplit, urlunsplit

import httpx

from reliabilitygraph.postmortems_audit import AuditError, CorpusRecord, load_record

UPSTREAM_REPOSITORY = "https://github.com/icco/postmortems"
UPSTREAM_COMMIT = "b784a45d3e5df12fd868fecc6f55c19dcf143776"
UPSTREAM_TREE = "3f58190e75a9ef4e292be02a8cf2a0bcda46345a"
USER_AGENT = (
    "ReliabilityGraph-Source-Audit/1.0 "
    "(https://github.com/thrillchill2006/reliabilitygraph)"
)
MAX_WORKERS = 4
PER_HOST_INTERVAL_SECONDS = 0.5
MAX_REDIRECTS = 5
_CREDENTIAL_QUERY_PARTS = (
    "token",
    "secret",
    "password",
    "credential",
    "signature",
    "api_key",
    "apikey",
    "access_key",
    "accesskey",
    "auth",
)

type Availability = Literal[
    "reachable",
    "redirected",
    "not_found",
    "gone",
    "access_restricted",
    "rate_limited",
    "server_error",
    "timeout",
    "dns_error",
    "tls_error",
    "invalid_url",
    "indeterminate",
]
type SourceType = Literal[
    "official_postmortem",
    "official_incident_update",
    "official_status_page",
    "secondary_reporting",
    "aggregator",
    "unrelated_or_non_incident",
    "unknown",
]
type Relevance = Literal[
    "confirmed",
    "partially_supported",
    "not_supported",
    "unverifiable",
]


@dataclass(frozen=True)
class ProbeAttempt:
    method: str
    http_status: int | None
    final_url: str | None
    content_type: str | None
    technical_error: str | None


@dataclass(frozen=True)
class SourceCheck:
    requested_url: str
    final_url: str | None
    availability: Availability
    http_status: int | None
    content_type: str | None
    http_method: str | None
    technical_error: str | None
    attempts: tuple[ProbeAttempt, ...]

    def as_dict(self) -> dict[str, object]:
        return {
            "requested_url": self.requested_url,
            "final_url": self.final_url,
            "availability": self.availability,
            "http_status": self.http_status,
            "content_type": self.content_type,
            "http_method": self.http_method,
            "technical_error": self.technical_error,
            "attempts": [
                {
                    "method": attempt.method,
                    "http_status": attempt.http_status,
                    "final_url": attempt.final_url,
                    "content_type": attempt.content_type,
                    "technical_error": attempt.technical_error,
                }
                for attempt in self.attempts
            ],
        }


@dataclass(frozen=True)
class SourceCandidate:
    record: CorpusRecord | None
    record_uuid: str
    record_path: str
    parse_error: str | None

    @property
    def original_url(self) -> str:
        return self.record.url if self.record is not None else ""

    @property
    def archive_url(self) -> str:
        if self.record is None:
            return ""
        value = self.record.values.get("archive_url", "")
        return value if isinstance(value, str) else ""


class _HostLimiter:
    def __init__(self, interval_seconds: float) -> None:
        self._interval_seconds = interval_seconds
        self._guard = threading.Lock()
        self._locks: dict[str, threading.Lock] = {}
        self._next_request: dict[str, float] = {}

    def wait(self, host: str) -> None:
        with self._guard:
            host_lock = self._locks.setdefault(host, threading.Lock())
        with host_lock:
            delay = self._next_request.get(host, 0.0) - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            self._next_request[host] = time.monotonic() + self._interval_seconds


def _validate_url(raw_url: str) -> tuple[str | None, str | None]:
    try:
        parsed = urlsplit(raw_url.strip())
        if parsed.scheme.casefold() not in {"http", "https"} or not parsed.hostname:
            return None, "URL must include an http or https scheme and host"
        if parsed.username is not None or parsed.password is not None:
            return None, "URLs with embedded credentials are not checked"
        query_names = (name.casefold() for name, _ in parse_qsl(parsed.query))
        if any(
            credential_part in query_name
            for query_name in query_names
            for credential_part in _CREDENTIAL_QUERY_PARTS
        ):
            return None, "URLs with credential-like query parameters are not checked"
        _ = parsed.port
    except ValueError:
        return None, "URL is malformed"
    return parsed.hostname.casefold(), None


def _safe_url_for_report(raw_url: str) -> str:
    try:
        parsed = urlsplit(raw_url.strip())
        has_credentials = parsed.username is not None or parsed.password is not None
        has_sensitive_query = any(
            credential_part in name.casefold()
            for name, _ in parse_qsl(parsed.query)
            for credential_part in _CREDENTIAL_QUERY_PARTS
        )
        if not has_credentials and not has_sensitive_query:
            return raw_url
        host = parsed.hostname or ""
        if ":" in host and not host.startswith("["):
            host = f"[{host}]"
        try:
            port = parsed.port
        except ValueError:
            port = None
        netloc = f"{host}:{port}" if port is not None else host
        return urlunsplit(
            (
                parsed.scheme,
                netloc,
                parsed.path,
                "[redacted]" if parsed.query else "",
                "",
            )
        )
    except ValueError:
        return "[invalid URL redacted]"


def _request_error(error: Exception) -> tuple[Availability, str]:
    if isinstance(error, httpx.TimeoutException):
        return "timeout", "request timed out"
    if isinstance(error, httpx.InvalidURL):
        return "invalid_url", "HTTP client rejected the URL"

    cause: BaseException | None = error
    while cause is not None:
        if isinstance(cause, socket.gaierror):
            return "dns_error", "host name resolution failed"
        if isinstance(cause, ssl.SSLError):
            return "tls_error", "TLS negotiation or certificate validation failed"
        cause = cause.__cause__

    detail = str(error).casefold()
    if any(
        phrase in detail
        for phrase in (
            "name or service not known",
            "getaddrinfo failed",
            "nodename nor servname",
            "temporary failure in name resolution",
        )
    ):
        return "dns_error", "host name resolution failed"
    if any(phrase in detail for phrase in ("certificate", "tls", "ssl")):
        return "tls_error", "TLS negotiation or certificate validation failed"
    return "indeterminate", type(error).__name__


def _classify_response(
    response: httpx.Response,
) -> Availability:
    status = response.status_code
    if 200 <= status < 300:
        redirected = bool(response.history)
        return "redirected" if redirected else "reachable"
    if status == 404:
        return "not_found"
    if status == 410:
        return "gone"
    if status in {401, 403}:
        return "access_restricted"
    if status == 429:
        return "rate_limited"
    if 500 <= status < 600:
        return "server_error"
    return "indeterminate"


def _attempt_from_response(method: str, response: httpx.Response) -> ProbeAttempt:
    return ProbeAttempt(
        method=method,
        http_status=response.status_code,
        final_url=_safe_url_for_report(str(response.url)),
        content_type=response.headers.get("content-type"),
        technical_error=None,
    )


def _local_check(
    raw_url: str,
    availability: Availability,
    reason: str,
) -> SourceCheck:
    return SourceCheck(
        requested_url=_safe_url_for_report(raw_url),
        final_url=None,
        availability=availability,
        http_status=None,
        content_type=None,
        http_method=None,
        technical_error=reason,
        attempts=(),
    )


def check_source_url(
    raw_url: str,
    client: httpx.Client,
    limiter: _HostLimiter | None = None,
) -> SourceCheck:
    request_url = raw_url.strip()
    host, invalid_reason = _validate_url(request_url)
    if invalid_reason is not None:
        return _local_check(raw_url, "invalid_url", invalid_reason)
    if host is None:
        return _local_check(raw_url, "invalid_url", "URL host is missing")
    if limiter is not None:
        limiter.wait(host)

    attempts: list[ProbeAttempt] = []
    try:
        response = client.head(request_url)
    except (httpx.RequestError, httpx.InvalidURL) as error:
        availability, reason = _request_error(error)
        attempt = ProbeAttempt("HEAD", None, None, None, reason)
        return SourceCheck(
            raw_url,
            None,
            availability,
            None,
            None,
            "HEAD",
            reason,
            (attempt,),
        )

    attempts.append(_attempt_from_response("HEAD", response))
    should_fallback = response.status_code in {405, 501} or (
        200 <= response.status_code < 300
        and not response.headers.get("content-type")
    )
    if not should_fallback:
        availability = _classify_response(response)
        return SourceCheck(
            raw_url,
            _safe_url_for_report(str(response.url)),
            availability,
            response.status_code,
            response.headers.get("content-type"),
            "HEAD",
            None,
            tuple(attempts),
        )

    try:
        if limiter is not None:
            limiter.wait(host)
        with client.stream(
            "GET",
            request_url,
            headers={"Range": "bytes=0-4095"},
        ) as fallback:
            attempts.append(_attempt_from_response("GET", fallback))
            availability = _classify_response(fallback)
    except (httpx.RequestError, httpx.InvalidURL) as error:
        availability, reason = _request_error(error)
        attempts.append(ProbeAttempt("GET", None, None, None, reason))
        last_head = attempts[0]
        return SourceCheck(
            raw_url,
            last_head.final_url,
            availability,
            last_head.http_status,
            last_head.content_type,
            "GET",
            reason,
            tuple(attempts),
        )

    final_attempt = attempts[-1]
    return SourceCheck(
        raw_url,
        final_attempt.final_url,
        availability,
        final_attempt.http_status,
        final_attempt.content_type,
        "GET",
        None,
        tuple(attempts),
    )


def load_source_candidates(data_dir: Path) -> list[SourceCandidate]:
    root = data_dir.expanduser().resolve()
    if not root.is_dir():
        raise AuditError(f"data directory does not exist: {root}")
    paths = sorted(root.glob("*.md"))
    if not paths:
        raise AuditError(f"no Markdown records found in: {root}")

    candidates: list[SourceCandidate] = []
    for path in paths:
        relative = path.relative_to(root).as_posix()
        try:
            record = load_record(path, root, require_url=False)
        except AuditError as error:
            candidates.append(
                SourceCandidate(
                    record=None,
                    record_uuid=path.stem,
                    record_path=relative,
                    parse_error=type(error).__name__,
                )
            )
        else:
            candidates.append(
                SourceCandidate(
                    record=record,
                    record_uuid=record.uuid or path.stem,
                    record_path=relative,
                    parse_error=None,
                )
            )
    return candidates


def _checked_at(value: datetime | None) -> str:
    moment = value or datetime.now(UTC)
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError("checked_at must include a timezone")
    return moment.astimezone(UTC).isoformat(timespec="seconds").replace(
        "+00:00",
        "Z",
    )


def _validate_candidate(
    candidate: SourceCandidate,
    client: httpx.Client,
    limiter: _HostLimiter,
    timestamp: str,
) -> dict[str, object]:
    if candidate.parse_error is not None:
        original_check = _local_check(
            "",
            "indeterminate",
            "record frontmatter could not be parsed",
        )
        archive_check = None
        method = "not_inspectable"
        note = "Frontmatter parse failed; no source URL was available to check."
    else:
        original_check = check_source_url(candidate.original_url, client, limiter)
        archive_check = (
            check_source_url(candidate.archive_url, client, limiter)
            if candidate.archive_url
            else None
        )
        method = (
            "transport_only"
            if original_check.availability != "invalid_url"
            else "dataset_metadata_only"
        )
        note = (
            "Transport metadata only; no page content was inspected. "
            "Source type and incident relevance remain unverified."
        )

    return {
        "record_uuid": candidate.record_uuid,
        "record_path": candidate.record_path,
        "original_url": _safe_url_for_report(candidate.original_url),
        "archive_url": (
            _safe_url_for_report(candidate.archive_url)
            if candidate.archive_url
            else None
        ),
        "original_source": original_check.as_dict(),
        "archive_source": archive_check.as_dict() if archive_check else None,
        "source_type": "unknown",
        "relevance": "unverifiable",
        "verification_method": method,
        "evidence_note": note,
        "verified_at_utc": timestamp,
        "technical_error": candidate.parse_error,
    }


def _availability_counts(
    records: list[dict[str, object]],
    key: str,
) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for record in records:
        check_value = record[key]
        if not isinstance(check_value, dict):
            continue
        check = cast(dict[str, object], check_value)
        counts[str(check["availability"])] += 1
    return dict(sorted(counts.items()))


def _attempt_count(record: dict[str, object], key: str) -> int:
    check = record[key]
    if not isinstance(check, dict):
        return 0
    typed_check = cast(dict[str, object], check)
    attempts = typed_check.get("attempts")
    if not isinstance(attempts, list):
        return 0
    return len(cast(list[object], attempts))


def build_validation_report(
    data_dir: Path,
    *,
    checked_at: datetime | None = None,
    transport: httpx.BaseTransport | None = None,
) -> dict[str, object]:
    candidates = load_source_candidates(data_dir)
    timestamp = _checked_at(checked_at)
    timeout = httpx.Timeout(connect=5.0, read=8.0, write=5.0, pool=5.0)
    limits = httpx.Limits(
        max_connections=MAX_WORKERS,
        max_keepalive_connections=MAX_WORKERS,
    )
    limiter = _HostLimiter(PER_HOST_INTERVAL_SECONDS)
    with httpx.Client(
        headers={"User-Agent": USER_AGENT, "Accept": "*/*"},
        timeout=timeout,
        limits=limits,
        follow_redirects=True,
        max_redirects=MAX_REDIRECTS,
        transport=transport,
    ) as client, ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        def validate(candidate: SourceCandidate) -> dict[str, object]:
            return _validate_candidate(candidate, client, limiter, timestamp)

        records = list(
            executor.map(validate, candidates)
        )

    original_counts = _availability_counts(records, "original_source")
    archive_counts = _availability_counts(records, "archive_source")
    source_type_counts = dict(
        sorted(Counter(str(record["source_type"]) for record in records).items())
    )
    relevance_counts = dict(
        sorted(Counter(str(record["relevance"]) for record in records).items())
    )
    manual_review = [
        str(record["record_uuid"])
        for record in records
        if record["source_type"] == "unknown"
        or record["relevance"] != "confirmed"
    ]
    unavailable_or_insufficient = [
        str(record["record_uuid"])
        for record in records
        if record["relevance"] == "unverifiable"
        or (
            isinstance(record["original_source"], dict)
            and record["original_source"]["availability"]
            not in {"reachable", "redirected"}
        )
    ]

    return {
        "schema_version": 1,
        "checked_at_utc": timestamp,
        "dataset_snapshot": {
            "repository": UPSTREAM_REPOSITORY,
            "commit_sha": UPSTREAM_COMMIT,
            "tree_sha": UPSTREAM_TREE,
        },
        "methodology": {
            "user_agent": USER_AGENT,
            "max_concurrent_workers": MAX_WORKERS,
            "per_host_interval_seconds": PER_HOST_INTERVAL_SECONDS,
            "timeout_seconds": {
                "connect": 5,
                "read": 8,
                "write": 5,
                "pool": 5,
            },
            "max_redirects": MAX_REDIRECTS,
            "retries": 0,
            "body_persisted": False,
            "content_inspected": False,
            "limitation": (
                "Transport only. Source type, incident relevance, and licensing "
                "eligibility require separate manual assessment."
            ),
        },
        "aggregate": {
            "records_examined": len(records),
            "original_urls_checked": len(records),
            "original_probe_attempts": sum(
                _attempt_count(record, "original_source") for record in records
            ),
            "archive_urls_present": sum(
                record["archive_source"] is not None for record in records
            ),
            "archive_urls_checked": sum(
                record["archive_source"] is not None for record in records
            ),
            "archive_probe_attempts": sum(
                _attempt_count(record, "archive_source") for record in records
            ),
            "original_availability_distribution": original_counts,
            "archive_availability_distribution": archive_counts,
            "source_type_distribution": source_type_counts,
            "relevance_distribution": relevance_counts,
            "records_requiring_manual_review": len(manual_review),
            "manual_review_record_uuids": manual_review,
            "records_with_unavailable_or_insufficient_evidence": len(
                unavailable_or_insufficient
            ),
            "unavailable_or_insufficient_record_uuids": unavailable_or_insufficient,
        },
        "records": records,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Run bounded, transport-only checks for original and archive URLs "
            "in a local Postmortems.app data directory."
        )
    )
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    try:
        output_path = args.output.expanduser().resolve()
        data_root = args.data_dir.expanduser().resolve()
        if output_path == data_root or data_root in output_path.parents:
            raise AuditError(
                "validation report must be outside the source data directory"
            )
        report = build_validation_report(data_root)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    except (AuditError, OSError, ValueError) as error:
        print(f"source validation failed: {error}", file=sys.stderr)
        return 2

    print(f"wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
