"""Bounded transport checks for original and archived Postmortems.app URLs."""

from __future__ import annotations

import argparse
import http.client
import ipaddress
import json
import socket
import ssl
import sys
import threading
import time
from collections import Counter
from collections.abc import Callable, Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal, cast
from urllib.parse import parse_qsl, urljoin, urlsplit, urlunsplit

import httpx

from reliabilitygraph.postmortems_audit import (
    AuditError,
    CorpusRecord,
    load_record,
    parse_record_content,
)
from reliabilitygraph.postmortems_snapshot import (
    SnapshotIdentity,
    SnapshotVerificationError,
    verify_pinned_snapshot,
)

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
CONNECT_TIMEOUT_SECONDS = 5.0
READ_TIMEOUT_SECONDS = 8.0
EXPECTED_RECORDS = 242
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
    "blocked_destination",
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


def _normalized_host(host: str) -> str:
    try:
        return ipaddress.ip_address(host).compressed.casefold()
    except ValueError:
        return host.rstrip(".").encode("idna").decode("ascii").casefold()


@dataclass(frozen=True)
class ProbeAttempt:
    method: str
    http_status: int | None
    final_url: str | None
    content_type: str | None
    technical_error: str | None
    redirect_url: str | None = None
    redirect_blocked_reason: str | None = None
    destination_addresses: tuple[str, ...] = ()
    request_attempted: bool = True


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
                    "redirect_url": attempt.redirect_url,
                    "redirect_blocked_reason": attempt.redirect_blocked_reason,
                    "destination_addresses": list(attempt.destination_addresses),
                    "request_attempted": attempt.request_attempted,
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


class HostLimiter:
    def __init__(
        self,
        interval_seconds: float,
        *,
        clock: Callable[[], float] = time.monotonic,
        wait: Callable[[float], None] = time.sleep,
    ) -> None:
        self._interval_seconds = interval_seconds
        self._clock = clock
        self._wait = wait
        self._guard = threading.Lock()
        self._locks: dict[str, threading.Lock] = {}
        self._next_request: dict[str, float] = {}

    @contextmanager
    def request_slot(self, host: str, port: int) -> Iterator[None]:
        key = f"{_normalized_host(host)}:{port}"
        with self._guard:
            host_lock = self._locks.setdefault(key, threading.Lock())
        with host_lock:
            now = self._clock()
            delay = self._next_request.get(key, now) - now
            if delay > 0:
                self._wait(delay)
            self._next_request[key] = self._clock() + self._interval_seconds
            yield


def _validate_url(
    raw_url: str,
) -> tuple[str | None, int | None, str | None]:
    try:
        parsed = urlsplit(raw_url.strip())
        if parsed.scheme.casefold() not in {"http", "https"} or not parsed.hostname:
            return None, None, "URL must include an http or https scheme and host"
        if parsed.username is not None or parsed.password is not None:
            return None, None, "URLs with embedded credentials are not checked"
        query_names = (name.casefold() for name, _ in parse_qsl(parsed.query))
        if any(
            credential_part in query_name
            for query_name in query_names
            for credential_part in _CREDENTIAL_QUERY_PARTS
        ):
            return (
                None,
                None,
                "URLs with credential-like query parameters are not checked",
            )
        port = parsed.port
        if port is None:
            port = 443 if parsed.scheme.casefold() == "https" else 80
        if port == 0:
            return None, None, "URL port must be between 1 and 65535"
    except ValueError:
        return None, None, "URL is malformed"
    return parsed.hostname.rstrip(".").casefold(), port, None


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


class _UnsafeDestination(ValueError):
    pass


class _ResolutionFailure(_UnsafeDestination):
    pass


AddressResolver = Callable[[str, int], Sequence[str]]
SnapshotVerifier = Callable[[Path], SnapshotIdentity]


def _system_resolver(host: str, port: int) -> tuple[str, ...]:
    try:
        results = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror:
        raise
    addresses = {str(result[4][0]) for result in results}
    if not addresses:
        raise socket.gaierror(f"DNS returned no addresses for {host}")
    return tuple(sorted(addresses))


def _is_public_address(raw_address: str) -> bool:
    try:
        address = ipaddress.ip_address(raw_address)
    except ValueError:
        return False
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped is not None:
        address = address.ipv4_mapped
    return (
        address.is_global
        and not address.is_private
        and not address.is_loopback
        and not address.is_link_local
        and not address.is_multicast
        and not address.is_reserved
        and not address.is_unspecified
    )


def resolve_public_addresses(
    host: str,
    port: int,
    resolver: AddressResolver,
) -> tuple[str, ...]:
    try:
        literal = ipaddress.ip_address(host)
    except ValueError:
        try:
            addresses = tuple(sorted(set(resolver(host, port))))
        except (OSError, UnicodeError) as error:
            raise _ResolutionFailure("hostname resolution failed") from error
        if not addresses:
            raise _ResolutionFailure("hostname resolved to no addresses") from None
    else:
        addresses = (str(literal),)

    invalid = [address for address in addresses if not _is_public_address(address)]
    if invalid:
        raise _UnsafeDestination(
            "destination has non-public address answer(s)"
        )
    return addresses


class _PinnedHTTPConnection(http.client.HTTPConnection):
    def __init__(
        self,
        host: str,
        port: int,
        address: str,
        *,
        connect_timeout: float,
        read_timeout: float,
    ) -> None:
        super().__init__(host, port, timeout=connect_timeout)
        self._pinned_address = address
        self._read_timeout = read_timeout

    def connect(self) -> None:
        self.sock = socket.create_connection(
            (self._pinned_address, self.port),
            self.timeout,
        )
        self.sock.settimeout(self._read_timeout)


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    def __init__(
        self,
        host: str,
        port: int,
        address: str,
        *,
        connect_timeout: float,
        read_timeout: float,
    ) -> None:
        self._tls_context = ssl.create_default_context()
        super().__init__(
            host,
            port,
            timeout=connect_timeout,
            context=self._tls_context,
        )
        self._pinned_address = address
        self._read_timeout = read_timeout

    def connect(self) -> None:
        raw_socket = socket.create_connection(
            (self._pinned_address, self.port),
            self.timeout,
        )
        try:
            self.sock = self._tls_context.wrap_socket(
                raw_socket,
                server_hostname=self.host,
            )
            self.sock.settimeout(self._read_timeout)
        except BaseException:
            raw_socket.close()
            raise


class PinnedHTTPTransport(httpx.BaseTransport):
    """Direct HTTP transport that connects only to a previously validated IP."""

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        pinned_address = request.extensions.get("reliabilitygraph_pinned_address")
        if not isinstance(pinned_address, str) or not _is_public_address(
            pinned_address
        ):
            raise httpx.ConnectError(
                "request lacks a validated public destination address",
                request=request,
            )
        host = request.url.host
        port = request.url.port or (443 if request.url.scheme == "https" else 80)
        timeout_value = request.extensions.get("timeout")
        timeout_options = (
            cast(dict[str, object], timeout_value)
            if isinstance(timeout_value, dict)
            else {}
        )
        raw_connect_timeout = timeout_options.get("connect")
        raw_read_timeout = timeout_options.get("read")
        connect_timeout = (
            float(raw_connect_timeout)
            if isinstance(raw_connect_timeout, float | int)
            else CONNECT_TIMEOUT_SECONDS
        )
        read_timeout = (
            float(raw_read_timeout)
            if isinstance(raw_read_timeout, float | int)
            else READ_TIMEOUT_SECONDS
        )
        connection: http.client.HTTPConnection
        if request.url.scheme == "https":
            connection = _PinnedHTTPSConnection(
                host,
                port,
                pinned_address,
                connect_timeout=connect_timeout,
                read_timeout=read_timeout,
            )
        else:
            connection = _PinnedHTTPConnection(
                host,
                port,
                pinned_address,
                connect_timeout=connect_timeout,
                read_timeout=read_timeout,
            )
        target = request.url.raw_path.decode("ascii") or "/"
        request_headers = dict(request.headers.multi_items())
        try:
            connection.request(request.method, target, headers=request_headers)
            raw_response = connection.getresponse()
            status = raw_response.status
            response_headers = raw_response.getheaders()
            version = raw_response.version
            raw_response.close()
        except ssl.SSLError as error:
            connection.close()
            raise httpx.ConnectError(str(error), request=request) from error
        except TimeoutError as error:
            connection.close()
            raise httpx.ReadTimeout(str(error), request=request) from error
        except OSError as error:
            connection.close()
            raise httpx.ConnectError(str(error), request=request) from error
        except http.client.HTTPException as error:
            connection.close()
            raise httpx.ProtocolError(str(error), request=request) from error
        finally:
            connection.close()
        return httpx.Response(
            status,
            headers=response_headers,
            stream=httpx.ByteStream(b""),
            request=request,
            extensions={
                "http_version": {10: b"HTTP/1.0", 11: b"HTTP/1.1", 20: b"HTTP/2"}.get(
                    version,
                    b"HTTP/1.1",
                )
            },
        )


def _classify_status(status: int, *, redirected: bool = False) -> Availability:
    if 200 <= status < 300:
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


@dataclass(frozen=True)
class _MethodResult:
    availability: Availability
    requested_url: str
    final_url: str | None
    http_status: int | None
    content_type: str | None
    technical_error: str | None
    attempts: tuple[ProbeAttempt, ...]
    redirected: bool


def _canonical_redirect_key(raw_url: str) -> str:
    parsed = urlsplit(raw_url)
    scheme = parsed.scheme.casefold()
    host = _normalized_host(parsed.hostname or "")
    port = parsed.port
    default_port = 443 if scheme == "https" else 80
    netloc = f"[{host}]" if ":" in host else host
    if port is not None and port != default_port:
        netloc = f"{netloc}:{port}"
    return urlunsplit((scheme, netloc, parsed.path or "/", parsed.query, ""))


def _method_result(
    method: str,
    start_url: str,
    transport: httpx.BaseTransport,
    limiter: HostLimiter,
    resolver: AddressResolver,
) -> _MethodResult:
    attempts: list[ProbeAttempt] = []
    current_url = start_url
    pending_addresses: tuple[str, ...] | None = None
    visited: set[str] = set()
    redirects = 0
    was_redirected = False

    while True:
        host, port, invalid_reason = _validate_url(current_url)
        if invalid_reason is not None or host is None or port is None:
            reason = invalid_reason or "URL host is missing"
            attempts.append(
                ProbeAttempt(
                    method,
                    None,
                    _safe_url_for_report(current_url),
                    None,
                    reason,
                    redirect_blocked_reason=reason if was_redirected else None,
                    request_attempted=False,
                )
            )
            return _MethodResult(
                "blocked_destination" if was_redirected else "invalid_url",
                start_url,
                _safe_url_for_report(current_url),
                None,
                None,
                reason,
                tuple(attempts),
                was_redirected,
            )

        key = _canonical_redirect_key(current_url)
        if key in visited:
            reason = "redirect loop detected"
            attempts.append(
                ProbeAttempt(
                    method,
                    None,
                    _safe_url_for_report(current_url),
                    None,
                    reason,
                    redirect_blocked_reason=reason,
                    request_attempted=False,
                )
            )
            return _MethodResult(
                "indeterminate",
                start_url,
                _safe_url_for_report(current_url),
                None,
                None,
                reason,
                tuple(attempts),
                was_redirected,
            )
        visited.add(key)

        if pending_addresses is None:
            try:
                addresses = resolve_public_addresses(host, port, resolver)
            except _UnsafeDestination as error:
                reason = str(error)
                availability: Availability = (
                    "dns_error"
                    if isinstance(error, _ResolutionFailure)
                    else "blocked_destination"
                )
                attempts.append(
                    ProbeAttempt(
                        method,
                        None,
                        _safe_url_for_report(current_url),
                        None,
                        reason,
                        redirect_blocked_reason=reason if was_redirected else None,
                        request_attempted=False,
                    )
                )
                return _MethodResult(
                    availability,
                    start_url,
                    _safe_url_for_report(current_url),
                    None,
                    None,
                    reason,
                    tuple(attempts),
                    was_redirected,
                )
        else:
            addresses = pending_addresses
            pending_addresses = None

        request_headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
        if method == "GET":
            request_headers["Range"] = "bytes=0-4095"
        request = httpx.Request(
            method,
            current_url,
            headers=request_headers,
            extensions={
                "reliabilitygraph_pinned_address": addresses[0],
                "timeout": {
                    "connect": CONNECT_TIMEOUT_SECONDS,
                    "read": READ_TIMEOUT_SECONDS,
                    "write": CONNECT_TIMEOUT_SECONDS,
                    "pool": CONNECT_TIMEOUT_SECONDS,
                },
            },
        )
        try:
            with limiter.request_slot(host, port):
                response = transport.handle_request(request)
        except (httpx.RequestError, OSError) as error:
            availability, reason = _request_error(error)
            attempts.append(
                ProbeAttempt(
                    method,
                    None,
                    _safe_url_for_report(current_url),
                    None,
                    reason,
                    destination_addresses=addresses,
                )
            )
            return _MethodResult(
                availability,
                start_url,
                _safe_url_for_report(current_url),
                None,
                None,
                reason,
                tuple(attempts),
                was_redirected,
            )

        try:
            status = response.status_code
            content_type = response.headers.get("content-type")
            location = response.headers.get("location")
            response_url = str(response.url)
        finally:
            response.close()

        if status not in {301, 302, 303, 307, 308}:
            attempts.append(
                ProbeAttempt(
                    method,
                    status,
                    _safe_url_for_report(response_url),
                    content_type,
                    None,
                    destination_addresses=addresses,
                )
            )
            return _MethodResult(
                _classify_status(status, redirected=was_redirected),
                start_url,
                _safe_url_for_report(response_url),
                status,
                content_type,
                None,
                tuple(attempts),
                was_redirected,
            )

        if not location:
            reason = "redirect response has no Location header"
            attempts.append(
                ProbeAttempt(
                    method,
                    status,
                    _safe_url_for_report(response_url),
                    content_type,
                    reason,
                    destination_addresses=addresses,
                )
            )
            return _MethodResult(
                "indeterminate",
                start_url,
                _safe_url_for_report(response_url),
                status,
                content_type,
                reason,
                tuple(attempts),
                was_redirected,
            )

        redirect_url = urljoin(current_url, location)
        safe_redirect_url = _safe_url_for_report(redirect_url)
        if redirects >= MAX_REDIRECTS:
            reason = "redirect hop limit exceeded"
            attempts.append(
                ProbeAttempt(
                    method,
                    status,
                    _safe_url_for_report(response_url),
                    content_type,
                    reason,
                    redirect_url=safe_redirect_url,
                    redirect_blocked_reason=reason,
                    destination_addresses=addresses,
                )
            )
            return _MethodResult(
                "indeterminate",
                start_url,
                _safe_url_for_report(response_url),
                status,
                content_type,
                reason,
                tuple(attempts),
                was_redirected,
            )

        current_parts = urlsplit(current_url)
        target_parts = urlsplit(redirect_url)
        if (
            current_parts.scheme.casefold() == "https"
            and target_parts.scheme.casefold() == "http"
        ):
            reason = "HTTPS-to-HTTP redirect downgrade blocked"
            attempts.append(
                ProbeAttempt(
                    method,
                    status,
                    _safe_url_for_report(response_url),
                    content_type,
                    reason,
                    redirect_url=safe_redirect_url,
                    redirect_blocked_reason=reason,
                    destination_addresses=addresses,
                )
            )
            return _MethodResult(
                "blocked_destination",
                start_url,
                _safe_url_for_report(response_url),
                status,
                content_type,
                reason,
                tuple(attempts),
                was_redirected,
            )

        target_host, target_port, invalid_reason = _validate_url(redirect_url)
        if invalid_reason is not None or target_host is None or target_port is None:
            reason = invalid_reason or "redirect destination is invalid"
            attempts.append(
                ProbeAttempt(
                    method,
                    status,
                    _safe_url_for_report(response_url),
                    content_type,
                    reason,
                    redirect_url=safe_redirect_url,
                    redirect_blocked_reason=reason,
                    destination_addresses=addresses,
                )
            )
            return _MethodResult(
                "blocked_destination",
                start_url,
                _safe_url_for_report(response_url),
                status,
                content_type,
                reason,
                tuple(attempts),
                was_redirected,
            )

        if _canonical_redirect_key(redirect_url) in visited:
            reason = "redirect loop detected"
            attempts.append(
                ProbeAttempt(
                    method,
                    status,
                    _safe_url_for_report(response_url),
                    content_type,
                    reason,
                    redirect_url=safe_redirect_url,
                    redirect_blocked_reason=reason,
                    destination_addresses=addresses,
                )
            )
            return _MethodResult(
                "indeterminate",
                start_url,
                _safe_url_for_report(response_url),
                status,
                content_type,
                reason,
                tuple(attempts),
                was_redirected,
            )

        try:
            pending_addresses = resolve_public_addresses(
                target_host,
                target_port,
                resolver,
            )
        except _UnsafeDestination as error:
            reason = str(error)
            attempts.append(
                ProbeAttempt(
                    method,
                    status,
                    _safe_url_for_report(response_url),
                    content_type,
                    reason,
                    redirect_url=safe_redirect_url,
                    redirect_blocked_reason=reason,
                    destination_addresses=addresses,
                )
            )
            return _MethodResult(
                "blocked_destination",
                start_url,
                _safe_url_for_report(response_url),
                status,
                content_type,
                reason,
                tuple(attempts),
                was_redirected,
            )

        attempts.append(
            ProbeAttempt(
                method,
                status,
                _safe_url_for_report(response_url),
                content_type,
                None,
                redirect_url=safe_redirect_url,
                destination_addresses=addresses,
            )
        )
        current_url = redirect_url
        redirects += 1
        was_redirected = True


def check_source_url(
    raw_url: str,
    transport: httpx.BaseTransport,
    limiter: HostLimiter,
    resolver: AddressResolver,
) -> SourceCheck:
    request_url = raw_url.strip()
    host, _, invalid_reason = _validate_url(request_url)
    if invalid_reason is not None:
        return _local_check(raw_url, "invalid_url", invalid_reason)
    if host is None:
        return _local_check(raw_url, "invalid_url", "URL host is missing")

    head_result = _method_result("HEAD", request_url, transport, limiter, resolver)
    should_fallback = head_result.http_status in {405, 501} or (
        head_result.http_status is not None
        and 200 <= head_result.http_status < 300
        and not head_result.content_type
    )
    if not should_fallback:
        return SourceCheck(
            requested_url=_safe_url_for_report(raw_url),
            final_url=head_result.final_url,
            availability=head_result.availability,
            http_status=head_result.http_status,
            content_type=head_result.content_type,
            http_method="HEAD",
            technical_error=head_result.technical_error,
            attempts=head_result.attempts,
        )

    get_url = head_result.final_url or request_url
    get_result = _method_result("GET", get_url, transport, limiter, resolver)
    return SourceCheck(
        requested_url=_safe_url_for_report(raw_url),
        final_url=get_result.final_url,
        availability=get_result.availability,
        http_status=get_result.http_status,
        content_type=get_result.content_type,
        http_method="GET",
        technical_error=get_result.technical_error,
        attempts=head_result.attempts + get_result.attempts,
    )


def load_source_candidates(
    data_dir: Path,
    *,
    verified_record_blobs: tuple[tuple[str, bytes], ...] | None = None,
) -> list[SourceCandidate]:
    root = data_dir.expanduser().resolve()
    if not root.is_dir():
        raise AuditError(f"data directory does not exist: {root}")
    candidates: list[SourceCandidate] = []
    if verified_record_blobs is None:
        records = (
            (path.relative_to(root).as_posix(), None, path)
            for path in sorted(root.glob("*.md"))
        )
    else:
        records = (
            (relative, content, root / relative)
            for relative, content in verified_record_blobs
        )

    for relative, content, path in records:
        if content is not None:
            pure_path = Path(relative)
            if (
                pure_path.is_absolute()
                or ".." in pure_path.parts
                or pure_path.suffix != ".md"
            ):
                raise AuditError(
                    f"verified snapshot has an invalid record path: {relative}"
                )
        try:
            record = (
                parse_record_content(relative, content, require_url=False)
                if content is not None
                else load_record(path, root, require_url=False)
            )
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
    if not candidates:
        raise AuditError(f"no Markdown records found in: {root}")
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
    transport: httpx.BaseTransport,
    limiter: HostLimiter,
    resolver: AddressResolver,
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
        original_check = check_source_url(
            candidate.original_url,
            transport,
            limiter,
            resolver,
        )
        archive_check = (
            check_source_url(
                candidate.archive_url,
                transport,
                limiter,
                resolver,
            )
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


def _request_attempt_count(record: dict[str, object], key: str) -> int:
    check = record[key]
    if not isinstance(check, dict):
        return 0
    typed_check = cast(dict[str, object], check)
    attempts = typed_check.get("attempts")
    if not isinstance(attempts, list):
        return 0
    return sum(
        isinstance(attempt, dict)
        and cast(dict[str, object], attempt).get("request_attempted") is True
        for attempt in cast(list[object], attempts)
    )


def build_validation_report(
    repository_root: Path,
    *,
    checked_at: datetime | None = None,
    transport: httpx.BaseTransport | None = None,
    resolver: AddressResolver = _system_resolver,
    snapshot_verifier: SnapshotVerifier | None = None,
) -> dict[str, object]:
    verifier = snapshot_verifier or verify_pinned_snapshot
    snapshot = verifier(repository_root.expanduser().resolve())
    if (
        snapshot.repository != UPSTREAM_REPOSITORY
        or snapshot.commit_sha != UPSTREAM_COMMIT
        or snapshot.tree_sha != UPSTREAM_TREE
        or snapshot.markdown_records != EXPECTED_RECORDS
    ):
        raise SnapshotVerificationError(
            "snapshot verifier returned an identity that does not match "
            "the pinned dataset"
        )
    candidates = load_source_candidates(
        repository_root / "data",
        verified_record_blobs=snapshot.verified_record_blobs,
    )
    timestamp = _checked_at(checked_at)
    limiter = HostLimiter(PER_HOST_INTERVAL_SECONDS)
    selected_transport = (
        transport if transport is not None else PinnedHTTPTransport()
    )
    with selected_transport, ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        def validate(candidate: SourceCandidate) -> dict[str, object]:
            return _validate_candidate(
                candidate,
                selected_transport,
                limiter,
                resolver,
                timestamp,
            )

        records = list(executor.map(validate, candidates))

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
        "schema_version": 2,
        "checked_at_utc": timestamp,
        "dataset_snapshot": {
            "repository": snapshot.repository,
            "commit_sha": snapshot.commit_sha,
            "tree_sha": snapshot.tree_sha,
            "markdown_records": snapshot.markdown_records,
        },
        "methodology": {
            "user_agent": USER_AGENT,
            "max_concurrent_workers": MAX_WORKERS,
            "per_host_interval_seconds": PER_HOST_INTERVAL_SECONDS,
            "timeout_seconds": {
                "connect": CONNECT_TIMEOUT_SECONDS,
                "read": READ_TIMEOUT_SECONDS,
            },
            "max_redirects": MAX_REDIRECTS,
            "retries": 0,
            "automatic_redirects": False,
            "destination_addresses_pinned": True,
            "public_destination_required": True,
            "body_persisted": False,
            "content_inspected": False,
            "limitation": (
                "Transport only. Source type, incident relevance, and licensing "
                "eligibility require separate manual assessment. DNS lookup uses "
                "the system resolver without a separately bounded DNS timeout."
            ),
        },
        "aggregate": {
            "records_examined": len(records),
            "original_urls_checked": len(records),
            "original_request_attempts": sum(
                _request_attempt_count(record, "original_source")
                for record in records
            ),
            "archive_urls_present": sum(
                record["archive_source"] is not None for record in records
            ),
            "archive_urls_checked": sum(
                record["archive_source"] is not None for record in records
            ),
            "archive_request_attempts": sum(
                _request_attempt_count(record, "archive_source")
                for record in records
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
            "from a verified pinned Postmortems.app checkout."
        )
    )
    parser.add_argument("--source-repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    try:
        output_path = args.output.expanduser().resolve()
        repository_root = args.source_repo.expanduser().resolve()
        data_root = (repository_root / "data").resolve()
        if output_path == data_root or data_root in output_path.parents:
            raise AuditError(
                "validation report must be outside the source data directory"
            )
        report = build_validation_report(repository_root)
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
