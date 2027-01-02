from __future__ import annotations

import io
import json
import socket
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import cast

import httpx
import pytest

from reliabilitygraph.postmortems_snapshot import (
    SnapshotIdentity,
    SnapshotVerificationError,
)
from reliabilitygraph.postmortems_source_validation import (
    MAX_REDIRECTS,
    MAX_WORKERS,
    PER_HOST_INTERVAL_SECONDS,
    HostLimiter,
    PinnedHTTPTransport,
    SourceCheck,
    build_validation_report,
    check_source_url,
    load_source_candidates,
    main,
    resolve_public_addresses,
)

PUBLIC_V4 = "93.184.216.34"
PUBLIC_V6 = "2606:4700:4700::1111"
FIXED_TIME = datetime(2026, 12, 30, 10, 0, tzinfo=UTC)
SNAPSHOT = SnapshotIdentity(
    repository="https://github.com/icco/postmortems",
    commit_sha="b784a45d3e5df12fd868fecc6f55c19dcf143776",
    tree_sha="3f58190e75a9ef4e292be02a8cf2a0bcda46345a",
    markdown_records=242,
)


class FakeClock:
    def __init__(self) -> None:
        self._now = 0.0
        self._lock = threading.Lock()

    def now(self) -> float:
        with self._lock:
            return self._now

    def wait(self, delay: float) -> None:
        with self._lock:
            self._now += delay


class FakeResolver:
    def __init__(self, values: dict[str, tuple[str, ...]] | None = None) -> None:
        self.values = values or {}
        self.calls: list[tuple[str, int]] = []
        self._lock = threading.Lock()

    def __call__(self, host: str, port: int) -> tuple[str, ...]:
        with self._lock:
            self.calls.append((host, port))
        return self.values.get(host, (PUBLIC_V4,))


def response(
    request: httpx.Request,
    status: int = 200,
    *,
    headers: dict[str, str] | None = None,
) -> httpx.Response:
    return httpx.Response(
        status,
        headers=headers if headers is not None else {"content-type": "text/html"},
        request=request,
    )


def make_limiter(clock: FakeClock | None = None) -> HostLimiter:
    fake_clock = clock or FakeClock()
    return HostLimiter(
        PER_HOST_INTERVAL_SECONDS,
        clock=fake_clock.now,
        wait=fake_clock.wait,
    )


def run_check(
    url: str,
    handler: httpx.MockTransport,
    *,
    resolver: FakeResolver | None = None,
    limiter: HostLimiter | None = None,
) -> SourceCheck:
    return check_source_url(
        url,
        handler,
        limiter or make_limiter(),
        resolver or FakeResolver(),
    )


def report_dict(value: object) -> dict[str, object]:
    assert isinstance(value, dict)
    return cast(dict[str, object], value)


def report_records(value: object) -> list[dict[str, object]]:
    assert isinstance(value, list)
    items = cast(list[object], value)
    assert all(isinstance(item, dict) for item in items)
    return cast(list[dict[str, object]], items)


def write_record(
    root: Path,
    name: str,
    *,
    url: str = "https://example.test/incident",
    archive_url: str = "",
) -> None:
    data = root / "data"
    data.mkdir(exist_ok=True)
    archive_line = f"archive_url: {archive_url}\n" if archive_url else ""
    (data / name).write_text(
        f"""---
uuid: {name.removesuffix(".md")}
url: {url}
{archive_line}company: Example
title: Example incident
---
Short fixture body.
""",
        encoding="utf-8",
    )


def snapshot_verifier(root: Path) -> SnapshotIdentity:
    content = (root / "data" / "one.md").read_bytes()
    return SnapshotIdentity(
        repository=SNAPSHOT.repository,
        commit_sha=SNAPSHOT.commit_sha,
        tree_sha=SNAPSHOT.tree_sha,
        markdown_records=SNAPSHOT.markdown_records,
        verified_record_blobs=(("one.md", content),),
    )


def test_http_status_classifications() -> None:
    for status, expected in [
        (200, "reachable"),
        (404, "not_found"),
        (410, "gone"),
        (403, "access_restricted"),
        (429, "rate_limited"),
        (503, "server_error"),
        (418, "indeterminate"),
    ]:
        transport = httpx.MockTransport(
            lambda request, status=status: response(request, status)
        )
        result = run_check("https://example.test/page", transport)
        assert result.availability == expected


@pytest.mark.parametrize(
    ("address", "family"),
    [
        ("127.0.0.1", "IPv4"),
        ("10.0.0.1", "IPv4"),
        ("169.254.169.254", "IPv4"),
        ("224.0.0.1", "IPv4"),
        ("240.0.0.1", "IPv4"),
        ("0.0.0.0", "IPv4"),
        ("::1", "IPv6"),
        ("fe80::1", "IPv6"),
        ("ff02::1", "IPv6"),
        ("2001:db8::1", "IPv6"),
    ],
)
def test_private_or_local_ip_literals_are_blocked_without_request(
    address: str,
    family: str,
) -> None:
    called = False

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal called
        called = True
        return response(request)

    transport = httpx.MockTransport(handler)
    url = f"https://[{address}]/" if family == "IPv6" else f"http://{address}/"
    result = run_check(url, transport)

    assert result.availability == "blocked_destination"
    assert len(result.attempts) == 1
    assert result.attempts[0].http_status is None
    assert result.attempts[0].request_attempted is False
    assert not called


def test_public_ipv4_and_ipv6_addresses_are_accepted() -> None:
    assert resolve_public_addresses(PUBLIC_V4, 443, FakeResolver()) == (PUBLIC_V4,)
    assert resolve_public_addresses(PUBLIC_V6, 443, FakeResolver()) == (PUBLIC_V6,)


def test_public_ipv6_literal_can_be_probed_without_dns() -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.extensions["reliabilitygraph_pinned_address"]))
        return response(request)

    result = run_check(
        f"https://[{PUBLIC_V6}]/",
        httpx.MockTransport(handler),
    )

    assert result.availability == "reachable"
    assert seen == [PUBLIC_V6]


def test_hostname_resolving_to_private_address_is_not_requested() -> None:
    called = False

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal called
        called = True
        return response(request)

    resolver = FakeResolver({"private.example": ("10.0.0.7",)})
    result = run_check(
        "https://private.example/path",
        httpx.MockTransport(handler),
        resolver=resolver,
    )

    assert result.availability == "blocked_destination"
    assert not called


def test_hostname_resolution_failure_is_not_requested() -> None:
    called = False

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal called
        called = True
        return response(request)

    def failed_resolver(host: str, port: int) -> tuple[str, ...]:
        del host, port
        raise socket.gaierror("injected DNS failure")

    result = check_source_url(
        "https://unresolved.example/path",
        httpx.MockTransport(handler),
        make_limiter(),
        failed_resolver,
    )

    assert result.availability == "dns_error"
    assert result.attempts[0].request_attempted is False
    assert not called


def test_mixed_public_and_private_dns_answers_block_all_requests() -> None:
    called = False

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal called
        called = True
        return response(request)

    resolver = FakeResolver(
        {"mixed.example": (PUBLIC_V4, "10.0.0.9", PUBLIC_V6)}
    )
    result = run_check(
        "https://mixed.example/path",
        httpx.MockTransport(handler),
        resolver=resolver,
    )

    assert result.availability == "blocked_destination"
    assert not called


def test_redirect_to_private_ip_is_blocked_without_requesting_target() -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return response(request, 302, headers={"location": "http://127.0.0.1/admin"})

    result = run_check(
        "https://origin.example/incident",
        httpx.MockTransport(handler),
    )

    assert result.availability == "blocked_destination"
    assert seen == ["https://origin.example/incident"]
    assert result.attempts[0].http_status == 302
    assert result.attempts[0].redirect_blocked_reason
    assert result.attempts[0].request_attempted is True


def test_redirect_to_different_public_host_is_validated_and_followed() -> None:
    seen: list[str] = []
    resolver = FakeResolver(
        {"origin.example": (PUBLIC_V4,), "cdn.example": (PUBLIC_V6,)}
    )

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.host)
        if request.url.host == "origin.example":
            return response(
                request,
                301,
                headers={"location": "https://cdn.example/final"},
            )
        return response(request)

    result = run_check(
        "https://origin.example/start",
        httpx.MockTransport(handler),
        resolver=resolver,
    )

    assert result.availability == "redirected"
    assert seen == ["origin.example", "cdn.example"]
    assert resolver.calls == [
        ("origin.example", 443),
        ("cdn.example", 443),
    ]
    assert result.attempts[0].http_status == 301
    assert result.attempts[0].redirect_url == "https://cdn.example/final"
    assert result.attempts[1].destination_addresses == (PUBLIC_V6,)


def test_redirect_loop_is_detected_before_repeating_request() -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        location = "/b" if request.url.path == "/a" else "/a"
        return response(request, 302, headers={"location": location})

    result = run_check(
        "https://loop.example/a",
        httpx.MockTransport(handler),
    )

    assert result.availability == "indeterminate"
    assert seen == ["https://loop.example/a", "https://loop.example/b"]
    assert result.attempts[-1].redirect_blocked_reason == "redirect loop detected"


def test_redirect_hop_limit_is_enforced() -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        next_hop = int(request.url.path.removeprefix("/hop/")) + 1
        return response(
            request,
            302,
            headers={"location": f"/hop/{next_hop}"},
        )

    result = run_check(
        "https://hops.example/hop/0",
        httpx.MockTransport(handler),
    )

    assert len(seen) == MAX_REDIRECTS + 1
    assert result.availability == "indeterminate"
    assert result.attempts[-1].redirect_blocked_reason == "redirect hop limit exceeded"


@pytest.mark.parametrize(
    ("source", "location", "reason"),
    [
        (
            "https://origin.example/start",
            "http://public.example/downgrade",
            "HTTPS-to-HTTP redirect downgrade blocked",
        ),
        (
            "https://origin.example/start",
            "file:///etc/passwd",
            "URL must include an http or https scheme and host",
        ),
    ],
)
def test_unsupported_or_downgrade_redirect_is_not_requested(
    source: str,
    location: str,
    reason: str,
) -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return response(request, 302, headers={"location": location})

    result = run_check(source, httpx.MockTransport(handler))

    assert result.availability == "blocked_destination"
    assert len(seen) == 1
    assert result.attempts[0].redirect_blocked_reason == reason


def test_redirects_with_credentials_or_sensitive_query_are_not_requested() -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return response(
            request,
            302,
            headers={
                "location": "https://user:pass@target.example/"
                "?access_token=secret"
            },
        )

    result = run_check(
        "https://origin.example/start",
        httpx.MockTransport(handler),
    )

    assert result.availability == "blocked_destination"
    assert len(seen) == 1
    assert "secret" not in json.dumps(result.as_dict())


def test_every_redirect_hop_uses_per_host_limiter() -> None:
    clock = FakeClock()
    limiter = make_limiter(clock)
    request_times: list[tuple[str, float]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        request_times.append((request.url.host, clock.now()))
        if request.url.path == "/start":
            return response(request, 302, headers={"location": "/middle"})
        if request.url.path == "/middle":
            return response(request, 302, headers={"location": "/final"})
        return response(request)

    result = run_check(
        "https://same.example/start",
        httpx.MockTransport(handler),
        limiter=limiter,
    )

    assert result.availability == "redirected"
    assert request_times == [
        ("same.example", 0.0),
        ("same.example", PER_HOST_INTERVAL_SECONDS),
        ("same.example", 2 * PER_HOST_INTERVAL_SECONDS),
    ]


def test_head_and_fallback_get_each_use_limiter() -> None:
    clock = FakeClock()
    limiter = make_limiter(clock)
    observed: list[tuple[str, float, str | None]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        observed.append(
            (request.method, clock.now(), request.headers.get("range"))
        )
        if request.method == "HEAD":
            return response(request, 405)
        return response(request)

    result = run_check(
        "https://same.example/page",
        httpx.MockTransport(handler),
        limiter=limiter,
    )

    assert result.availability == "reachable"
    assert observed == [
        ("HEAD", 0.0, None),
        ("GET", PER_HOST_INTERVAL_SECONDS, "bytes=0-4095"),
    ]


def test_limiter_normalizes_host_and_port_and_separates_ports() -> None:
    clock = FakeClock()
    limiter = make_limiter(clock)
    with limiter.request_slot("Example.TEST.", 443):
        assert clock.now() == 0
    with limiter.request_slot("example.test", 443):
        assert clock.now() == PER_HOST_INTERVAL_SECONDS
    with limiter.request_slot("example.test", 8443):
        assert clock.now() == PER_HOST_INTERVAL_SECONDS
    with limiter.request_slot("bücher.example", 443):
        assert clock.now() == PER_HOST_INTERVAL_SECONDS
    with limiter.request_slot("xn--bcher-kva.example", 443):
        assert clock.now() == 2 * PER_HOST_INTERVAL_SECONDS
    with limiter.request_slot("2606:4700:4700::1111", 443):
        assert clock.now() == 2 * PER_HOST_INTERVAL_SECONDS
    with limiter.request_slot("2606:4700:4700:0:0:0:0:1111", 443):
        assert clock.now() == 3 * PER_HOST_INTERVAL_SECONDS


def test_concurrent_requests_to_same_host_obey_interval() -> None:
    clock = FakeClock()
    limiter = make_limiter(clock)
    starts: list[float] = []
    starts_lock = threading.Lock()

    def request_once(_: int) -> None:
        with limiter.request_slot("parallel.example", 443), starts_lock:
            starts.append(clock.now())

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        list(executor.map(request_once, range(12)))

    ordered = sorted(starts)
    assert len(ordered) == 12
    assert all(
        later - earlier >= PER_HOST_INTERVAL_SECONDS
        for earlier, later in zip(ordered, ordered[1:], strict=False)
    )


def test_transport_uses_prevalidated_ip_instead_of_resolving_again() -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.extensions["reliabilitygraph_pinned_address"]))
        return response(request)

    resolver = FakeResolver({"origin.example": (PUBLIC_V4,)})
    result = run_check(
        "https://origin.example/",
        httpx.MockTransport(handler),
        resolver=resolver,
    )

    assert result.availability == "reachable"
    assert seen == [PUBLIC_V4]
    assert resolver.calls == [("origin.example", 443)]


def test_pinned_transport_rejects_unvalidated_ip_before_socket_creation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forbidden_socket(*args: object, **kwargs: object) -> object:
        pytest.fail("unsafe address must be rejected before socket creation")

    monkeypatch.setattr(socket, "create_connection", forbidden_socket)
    request = httpx.Request(
        "GET",
        "http://example.test/",
        extensions={"reliabilitygraph_pinned_address": "127.0.0.1"},
    )

    with pytest.raises(httpx.ConnectError, match="validated public"):
        PinnedHTTPTransport().handle_request(request)


def test_pinned_transport_connects_to_validated_ip_without_live_network(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    connected: list[tuple[str, int]] = []

    class FakeSocket:
        def settimeout(self, timeout: float | None) -> None:
            del timeout

        def sendall(self, data: bytes) -> None:
            del data

        def makefile(self, mode: str) -> io.BytesIO:
            del mode
            return io.BytesIO(
                b"HTTP/1.1 200 OK\r\n"
                b"Content-Type: text/html\r\n"
                b"Content-Length: 0\r\n\r\n"
            )

        def close(self) -> None:
            return

    def fake_connection(
        address: tuple[str, int],
        timeout: float | None = None,
    ) -> FakeSocket:
        del timeout
        connected.append(address)
        return FakeSocket()

    monkeypatch.setattr(socket, "create_connection", fake_connection)
    request = httpx.Request(
        "HEAD",
        "http://origin.example/",
        extensions={"reliabilitygraph_pinned_address": PUBLIC_V4},
    )

    result = PinnedHTTPTransport().handle_request(request)

    assert result.status_code == 200
    assert connected == [(PUBLIC_V4, 80)]


def test_pinned_https_keeps_original_host_for_tls_sni_without_live_network(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    connected: list[tuple[str, int]] = []
    server_names: list[str] = []

    class FakeSocket:
        def settimeout(self, timeout: float | None) -> None:
            del timeout

        def sendall(self, data: bytes) -> None:
            del data

        def makefile(self, mode: str) -> io.BytesIO:
            del mode
            return io.BytesIO(b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n")

        def close(self) -> None:
            return

    class FakeTLSContext:
        def wrap_socket(
            self,
            raw_socket: FakeSocket,
            *,
            server_hostname: str,
        ) -> FakeSocket:
            server_names.append(server_hostname)
            return raw_socket

    def fake_connection(
        address: tuple[str, int],
        timeout: float | None = None,
    ) -> FakeSocket:
        del timeout
        connected.append(address)
        return FakeSocket()

    monkeypatch.setattr(socket, "create_connection", fake_connection)
    monkeypatch.setattr(
        "reliabilitygraph.postmortems_source_validation.ssl.create_default_context",
        FakeTLSContext,
    )
    request = httpx.Request(
        "HEAD",
        "https://origin.example/",
        extensions={"reliabilitygraph_pinned_address": PUBLIC_V4},
    )

    result = PinnedHTTPTransport().handle_request(request)

    assert result.status_code == 200
    assert connected == [(PUBLIC_V4, 443)]
    assert server_names == ["origin.example"]


def test_http_transport_tests_do_not_use_system_dns(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forbidden_dns(*args: object, **kwargs: object) -> object:
        pytest.fail("tests must inject a resolver and never query live DNS")

    monkeypatch.setattr(socket, "getaddrinfo", forbidden_dns)
    result = run_check(
        "https://mock.example/",
        httpx.MockTransport(lambda request: response(request)),
        resolver=FakeResolver(),
    )
    assert result.availability == "reachable"


def test_report_requires_snapshot_verification_before_http(
    tmp_path: Path,
) -> None:
    write_record(tmp_path, "one.md")
    called = False

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal called
        called = True
        return response(request)

    def reject_snapshot(root: Path) -> SnapshotIdentity:
        del root
        raise SnapshotVerificationError("pinned commit mismatch")

    with pytest.raises(SnapshotVerificationError, match="pinned commit mismatch"):
        build_validation_report(
            tmp_path,
            transport=httpx.MockTransport(handler),
            resolver=FakeResolver(),
            snapshot_verifier=reject_snapshot,
        )

    assert not called


def test_report_rejects_verifier_identity_not_matching_pinned_values(
    tmp_path: Path,
) -> None:
    write_record(tmp_path, "one.md")
    called = False

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal called
        called = True
        return response(request)

    def mismatched_snapshot(root: Path) -> SnapshotIdentity:
        del root
        return SnapshotIdentity(
            repository=SNAPSHOT.repository,
            commit_sha="0" * 40,
            tree_sha=SNAPSHOT.tree_sha,
            markdown_records=SNAPSHOT.markdown_records,
        )

    with pytest.raises(SnapshotVerificationError, match="identity"):
        build_validation_report(
            tmp_path,
            transport=httpx.MockTransport(handler),
            resolver=FakeResolver(),
            snapshot_verifier=mismatched_snapshot,
        )

    assert not called


def test_report_uses_verified_identity_and_keeps_body_out(
    tmp_path: Path,
) -> None:
    write_record(
        tmp_path,
        "one.md",
        archive_url="https://archive.example/snapshot",
    )
    source_file = tmp_path / "data" / "one.md"
    original = source_file.read_bytes()
    report = build_validation_report(
        tmp_path,
        checked_at=FIXED_TIME,
        transport=httpx.MockTransport(lambda request: response(request)),
        resolver=FakeResolver(),
        snapshot_verifier=snapshot_verifier,
    )

    assert report["schema_version"] == 2
    assert report["dataset_snapshot"] == {
        "repository": SNAPSHOT.repository,
        "commit_sha": SNAPSHOT.commit_sha,
        "tree_sha": SNAPSHOT.tree_sha,
        "markdown_records": 242,
    }
    records = report_records(report["records"])
    assert len(records) == 1
    aggregate = report_dict(report["aggregate"])
    assert aggregate["records_examined"] == 1
    assert aggregate["original_request_attempts"] == 1
    assert aggregate["archive_urls_present"] == 1
    assert aggregate["archive_request_attempts"] == 1
    assert "Short fixture body." not in json.dumps(report)
    assert source_file.read_bytes() == original
    methodology = report_dict(report["methodology"])
    assert methodology["automatic_redirects"] is False
    assert methodology["destination_addresses_pinned"] is True
    assert methodology["public_destination_required"] is True


def test_report_uses_verified_blob_after_worktree_changes(
    tmp_path: Path,
) -> None:
    write_record(tmp_path, "one.md")
    source_file = tmp_path / "data" / "one.md"

    def snapshot_then_mutate(root: Path) -> SnapshotIdentity:
        del root
        content = source_file.read_bytes()
        source_file.write_text(
            source_file.read_text(encoding="utf-8").replace(
                "https://example.test/incident",
                "http://127.0.0.1/changed",
            ),
            encoding="utf-8",
        )
        return SnapshotIdentity(
            repository=SNAPSHOT.repository,
            commit_sha=SNAPSHOT.commit_sha,
            tree_sha=SNAPSHOT.tree_sha,
            markdown_records=SNAPSHOT.markdown_records,
            verified_record_blobs=(("one.md", content),),
        )

    requested: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requested.append(str(request.url))
        return response(request)

    report = build_validation_report(
        tmp_path,
        checked_at=FIXED_TIME,
        transport=httpx.MockTransport(handler),
        resolver=FakeResolver(),
        snapshot_verifier=snapshot_then_mutate,
    )

    assert requested == ["https://example.test/incident"]
    assert "127.0.0.1" not in json.dumps(report)


def test_load_record_retains_missing_url_for_source_review(
    tmp_path: Path,
) -> None:
    data = tmp_path / "data"
    data.mkdir()
    path = data / "no-url.md"
    path.write_text("---\ncompany: Example\n---\nBody\n", encoding="utf-8")

    candidate = load_source_candidates(data)[0]
    result = run_check(
        candidate.original_url,
        httpx.MockTransport(lambda request: response(request)),
    )

    assert candidate.record_uuid == "no-url"
    assert candidate.parse_error is None
    assert result.availability == "invalid_url"
    assert result.attempts == ()


def test_cli_rejects_output_inside_source_data_before_verification(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_record(tmp_path, "one.md")
    source_file = tmp_path / "data" / "one.md"
    original = source_file.read_bytes()

    def should_not_verify(root: Path) -> SnapshotIdentity:
        pytest.fail("output safety must be validated before snapshot verification")

    monkeypatch.setattr(
        "reliabilitygraph.postmortems_source_validation.verify_pinned_snapshot",
        should_not_verify,
    )
    result = main(
        [
            "--source-repo",
            str(tmp_path),
            "--output",
            str(tmp_path / "data" / "report.json"),
        ]
    )

    captured = capsys.readouterr()
    assert result == 2
    assert "must be outside the source data directory" in captured.err
    assert source_file.read_bytes() == original
