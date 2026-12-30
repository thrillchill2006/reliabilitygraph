from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import cast

import httpx
import pytest

from reliabilitygraph.postmortems_source_validation import (
    MAX_WORKERS,
    build_validation_report,
    check_source_url,
    load_source_candidates,
    main,
)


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


def client_for(handler: httpx.MockTransport) -> httpx.Client:
    return httpx.Client(
        transport=handler,
        follow_redirects=True,
        max_redirects=5,
        timeout=httpx.Timeout(1.0),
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
    archive_line = f"archive_url: {archive_url}\n" if archive_url else ""
    (root / name).write_text(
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


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (200, "reachable"),
        (404, "not_found"),
        (410, "gone"),
        (403, "access_restricted"),
        (429, "rate_limited"),
        (503, "server_error"),
        (418, "indeterminate"),
    ],
)
def test_http_status_classifications(status: int, expected: str) -> None:
    transport = httpx.MockTransport(lambda request: response(request, status))
    with client_for(transport) as client:
        result = check_source_url("https://example.test/page", client)

    assert result.availability == expected


def test_redirect_is_followed_and_recorded() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/old":
            return response(request, 301, headers={"location": "/new"})
        return response(request)

    with client_for(httpx.MockTransport(handler)) as client:
        result = check_source_url("https://example.test/old", client)

    assert result.availability == "redirected"
    assert result.final_url == "https://example.test/new"
    assert result.http_status == 200


def test_head_unsupported_falls_back_to_bounded_get() -> None:
    seen: list[tuple[str, str | None]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.headers.get("range")))
        if request.method == "HEAD":
            return response(request, 405)
        return response(request, 200)

    with client_for(httpx.MockTransport(handler)) as client:
        result = check_source_url("https://example.test/page", client)

    assert result.availability == "reachable"
    assert result.http_method == "GET"
    assert [attempt.method for attempt in result.attempts] == ["HEAD", "GET"]
    assert seen == [("HEAD", None), ("GET", "bytes=0-4095")]


def test_head_without_content_type_uses_get_fallback() -> None:
    methods: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        methods.append(request.method)
        return (
            response(request, headers={})
            if request.method == "HEAD"
            else response(request, headers={"content-type": "text/html"})
        )

    with client_for(httpx.MockTransport(handler)) as client:
        result = check_source_url("https://example.test/page", client)

    assert methods == ["HEAD", "GET"]
    assert result.content_type == "text/html"


@pytest.mark.parametrize(
    ("exception", "expected"),
    [
        (httpx.ReadTimeout("timed out"), "timeout"),
        (httpx.ConnectError("Name or service not known"), "dns_error"),
        (httpx.ConnectError("certificate verify failed"), "tls_error"),
    ],
)
def test_transport_failures_are_classified(
    exception: Exception,
    expected: str,
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise exception

    with client_for(httpx.MockTransport(handler)) as client:
        result = check_source_url("https://example.test/page", client)

    assert result.availability == expected
    assert result.technical_error is not None


@pytest.mark.parametrize(
    "url",
    ["", "not a URL", "ftp://example.test/file", "https:///missing-host"],
)
def test_invalid_urls_do_not_send_requests(url: str) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        pytest.fail("invalid URL should not reach the transport")

    with client_for(httpx.MockTransport(handler)) as client:
        result = check_source_url(url, client)

    assert result.availability == "invalid_url"
    assert result.attempts == ()


@pytest.mark.parametrize(
    ("url", "safe_url"),
    [
        (
            "https://user:example@example.test/incident",
            "https://example.test/incident",
        ),
        (
            "https://example.test/incident?access_token=demo-value",
            "https://example.test/incident?[redacted]",
        ),
        (
            "https://example.test/incident?api_key=demo-value",
            "https://example.test/incident?[redacted]",
        ),
    ],
)
def test_credentialed_url_is_not_requested_or_written_to_report(
    tmp_path: Path,
    url: str,
    safe_url: str,
) -> None:
    write_record(
        tmp_path,
        "credentialed.md",
        url=url,
    )

    def handler(request: httpx.Request) -> httpx.Response:
        pytest.fail("credential-like URL should not reach the transport")

    report = build_validation_report(
        tmp_path,
        checked_at=datetime(2026, 12, 30, 10, 0, tzinfo=UTC),
        transport=httpx.MockTransport(handler),
    )
    record = report_records(report["records"])[0]
    original_source = report_dict(record["original_source"])

    assert record["original_url"] == safe_url
    assert original_source["availability"] == "invalid_url"
    assert original_source["requested_url"] == record["original_url"]
    assert "demo-value" not in json.dumps(report)


def test_unhandled_redirect_limit_is_an_inconclusive_request_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return response(request, 302, headers={"location": "/loop"})

    with client_for(httpx.MockTransport(handler)) as client:
        result = check_source_url("https://example.test/loop", client)

    assert result.availability == "indeterminate"
    assert result.technical_error == "TooManyRedirects"


def test_report_retains_invalid_and_unparseable_records_and_missing_archive(
    tmp_path: Path,
) -> None:
    write_record(
        tmp_path,
        "valid.md",
        url="https://example.test/incident",
    )
    write_record(tmp_path, "invalid-url.md", url="missing-scheme")
    (tmp_path / "malformed.md").write_text("---\nurl: [broken\n---\n", encoding="utf-8")
    source_bytes = {
        path.name: path.read_bytes() for path in tmp_path.glob("*.md")
    }
    fixed_time = datetime(2026, 12, 30, 10, 0, tzinfo=UTC)

    transport = httpx.MockTransport(lambda request: response(request))
    report = build_validation_report(
        tmp_path,
        checked_at=fixed_time,
        transport=transport,
    )

    aggregate = report_dict(report["aggregate"])
    records = report_records(report["records"])
    assert len(records) == 3
    assert aggregate["records_examined"] == 3
    assert aggregate["original_urls_checked"] == 3
    assert aggregate["original_probe_attempts"] == 1
    assert aggregate["archive_urls_checked"] == 0
    assert aggregate["archive_probe_attempts"] == 0
    assert aggregate["records_requiring_manual_review"] == 3
    assert aggregate["relevance_distribution"] == {"unverifiable": 3}
    by_id = {str(record["record_uuid"]): record for record in records}
    assert (
        report_dict(by_id["invalid-url"]["original_source"])["availability"]
        == "invalid_url"
    )
    assert by_id["invalid-url"]["archive_source"] is None
    assert by_id["malformed"]["verification_method"] == "not_inspectable"
    assert by_id["valid"]["relevance"] == "unverifiable"
    assert by_id["valid"]["verified_at_utc"] == "2026-12-30T10:00:00Z"
    assert report_dict(report["methodology"])["content_inspected"] is False
    assert "Short fixture body." not in json.dumps(report)
    assert all("body" not in record for record in records)
    assert {
        path.name: path.read_bytes() for path in tmp_path.glob("*.md")
    } == source_bytes
    assert MAX_WORKERS == 4


def test_archive_url_is_checked_separately_and_aggregation_is_deterministic(
    tmp_path: Path,
) -> None:
    write_record(
        tmp_path,
        "incident.md",
        url="https://original.test/incident",
        archive_url="https://archive.test/snapshot",
    )
    fixed_time = datetime(2026, 12, 30, 10, 0, tzinfo=UTC)

    def make_report() -> dict[str, object]:
        transport = httpx.MockTransport(lambda request: response(request))
        return build_validation_report(
            tmp_path,
            checked_at=fixed_time,
            transport=transport,
        )

    first = make_report()
    second = make_report()

    assert first == second
    aggregate = report_dict(first["aggregate"])
    assert aggregate["archive_urls_present"] == 1
    assert aggregate["archive_urls_checked"] == 1
    assert aggregate["original_probe_attempts"] == 1
    assert aggregate["archive_probe_attempts"] == 1
    record = report_records(first["records"])[0]
    assert report_dict(record["original_source"])["availability"] == "reachable"
    assert report_dict(record["archive_source"])["availability"] == "reachable"


def test_load_record_can_retain_missing_url_for_source_review(
    tmp_path: Path,
) -> None:
    path = tmp_path / "no-url.md"
    path.write_text("---\ncompany: Example\n---\nBody\n", encoding="utf-8")

    candidate = load_source_candidates(tmp_path)[0]
    transport = httpx.MockTransport(lambda request: response(request))
    with client_for(transport) as client:
        result = check_source_url(candidate.original_url, client)

    assert candidate.record_uuid == "no-url"
    assert candidate.parse_error is None
    assert result.availability == "invalid_url"
    assert result.attempts == ()


def test_cli_rejects_output_inside_source_directory_before_network_checks(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    record_path = tmp_path / "record.md"
    record_path.write_text(
        "---\nurl: https://example.test\n---\nBody\n",
        encoding="utf-8",
    )
    original = record_path.read_bytes()

    def should_not_build_report(*args: object, **kwargs: object) -> dict[str, object]:
        pytest.fail("output safety must be validated before network checks")

    monkeypatch.setattr(
        "reliabilitygraph.postmortems_source_validation.build_validation_report",
        should_not_build_report,
    )
    result = main(
        ["--data-dir", str(tmp_path), "--output", str(tmp_path / "report.json")]
    )

    captured = capsys.readouterr()
    assert result == 2
    assert "must be outside the source data directory" in captured.err
    assert record_path.read_bytes() == original
