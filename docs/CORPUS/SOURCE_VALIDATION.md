# Postmortems.app Original-Source Validation Protocol

## Purpose and evidence boundary

This protocol records a point-in-time transport check for the original source
URL and, when present, the archive URL associated with each pinned Postmortems.app
record. A successful HTTP response establishes reachability only. It does not
establish that a page is an incident postmortem, supports the record, is
authoritative, or is eligible for reuse.

The automated checker does not inspect page bodies. It sends `HEAD` requests
and uses a `GET` request with a bounded `Range` header only when `HEAD` is
unsupported or lacks a content type. It does not read or persist response
bodies, retry errors, bypass access controls, or make licensing decisions.
URLs containing user information or credential-like query parameters are not
requested; those values are redacted from the report.
Consequently, automated output leaves source type as `unknown` and relevance
as `unverifiable` until a reviewer records content-level evidence separately.

## Classifications

Availability is one of:

`reachable`, `redirected`, `not_found`, `gone`, `access_restricted`,
`rate_limited`, `server_error`, `timeout`, `dns_error`, `tls_error`,
`invalid_url`, or `indeterminate`.

Redirects are followed with a fixed maximum; the final URL and HTTP status are
recorded. HTTP 403 means access restricted, not dead. HTTP 429 means
rate-limited and is not retried. Other client or server responses are not
automatically treated as proof that content is unavailable.

Source type is one of:

`official_postmortem`, `official_incident_update`, `official_status_page`,
`secondary_reporting`, `aggregator`, `unrelated_or_non_incident`, or `unknown`.

Relevance is one of:

`confirmed`, `partially_supported`, `not_supported`, or `unverifiable`.

Verification method distinguishes `transport_only`, `live_original_inspection`,
`archive_inspection`, `dataset_metadata_only`, and `not_inspectable`. A
transport-only run cannot assign a positive relevance or source-type label.

## Per-record evidence and aggregate

The point-in-time JSON report retains one entry for every input record, even
when a URL is absent, malformed, blocked, or fails to resolve. Original and
archive URL checks are stored separately. Each record includes its dataset UUID,
record URL fields, final destination and transport details where available,
source-type and relevance classifications, a short verification note, UTC
check time, and technical limitation.

The aggregate reports the number of records and URLs examined, availability,
source-type and relevance distributions, records requiring manual review, and
records with unavailable or insufficient evidence. The report is a dated
snapshot; HTTP status and redirect behavior may change. It contains no copied
HTML, page text, or generated incident narrative.

## Request limits

The checker uses at most four concurrent workers, a per-host interval between
requests, finite connection/read/write/pool timeouts, a bounded redirect count,
and no retries. It identifies itself with a ReliabilityGraph audit
User-Agent. Automated tests use `httpx.MockTransport` and do not contact live
websites.

## Running a pinned snapshot check

Before checking URLs, verify the local upstream checkout against the pinned
Git commit and the committed inventory report:

```text
uv run python scripts/build_postmortems_audit_report.py \
  --source-repo <pinned-postmortems-checkout> \
  --output reports/postmortems-audit-b784a45.json
```

Then run the point-in-time transport check. The output must be outside the
source data directory:

```text
uv run python scripts/validate_postmortems_sources.py \
  --data-dir <pinned-postmortems-checkout>/data \
  --output reports/postmortems-source-validation-<UTC-timestamp>.json
```

The transport report is not byte-deterministic because reachability and check
time vary. It does retain the pinned repository commit and tree identifiers,
keeps original and archive checks separate, and records the UTC timestamp for
each record and the aggregate run.
