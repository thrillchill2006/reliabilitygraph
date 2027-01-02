# Postmortems.app Original-Source Validation Protocol

## Purpose and evidence boundary

This protocol records a point-in-time transport check for original source URLs
and, when present, archive URLs in the pinned Postmortems.app snapshot. A
successful HTTP response establishes reachability only. It does not establish
that a page is an incident postmortem, supports the record, is authoritative,
or is eligible for reuse.

Before any URL request, the checker verifies the explicit source repository
root: its `origin` must identify `icco/postmortems`, `HEAD` must be the pinned
commit, its Git tree must match the pinned tree SHA, and the aggregate
inventory report must match its committed version in ReliabilityGraph's
current `HEAD`. The complete tracked Markdown path/blob/size inventory must
match `reports/postmortems-audit-b784a45.json`. Every checked-out record is
compared byte-for-byte with its Git blob after normalizing checkout CRLF to LF.
Missing, extra, or modified records abort validation. Parsing uses the verified
Git blob bytes captured by the snapshot check, rather than rereading mutable
working-tree files after verification. Having 242 files alone is not sufficient.

The checker does not inspect page bodies. It sends `HEAD` requests and uses
`GET` with `Range: bytes=0-4095` only if `HEAD` is unsupported or lacks a
content type. It closes the connection after response headers and does not
read or persist page bodies, retry errors, bypass access controls, or make
licensing decisions. URLs containing user information or credential-like
query parameters are not requested; those values are redacted from the report.
Consequently, automated output leaves source type as `unknown` and relevance
as `unverifiable` until a reviewer records content-level evidence separately.

## Classifications

Availability is one of:

`reachable`, `redirected`, `not_found`, `gone`, `access_restricted`,
`rate_limited`, `server_error`, `timeout`, `dns_error`, `tls_error`,
`invalid_url`, `blocked_destination`, or `indeterminate`.

Redirects are not followed automatically. Each supported redirect response
(301, 302, 303, 307, or 308) is inspected, its status and destination are
recorded, and the destination is validated before a new request. Only HTTP(S)
destinations without embedded credentials or credential-like query parameters
are accepted. HTTPS-to-HTTP downgrades, redirect loops, and destinations
exceeding five redirect hops are not followed. An unsafe redirect is recorded
as `blocked_destination`; loops and hop-limit exhaustion are
`indeterminate`.

Every initial URL and redirect destination is resolved before connecting. All
returned IPv4 and IPv6 addresses must be globally routable according to Python's
`ipaddress` classification; loopback, private, link-local, multicast,
reserved, unspecified, and mixed public/non-public answers are rejected. IP
literals receive the same checks. No request is made when validation fails.
The selected validated address is passed to the direct HTTP transport, which
connects to that IP while retaining the original hostname for the HTTP Host
header and TLS certificate/SNI validation. This pins the socket destination
against a DNS answer changing between validation and connection.

HTTP 403 means access restricted, not dead. HTTP 429 means rate-limited and is
not retried. Other client or server responses are not automatically treated as
proof that content is unavailable.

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
archive URL checks are stored separately. Each request attempt includes its
method, status, checked destination addresses, redirect target and block reason
where applicable, plus whether a transport request attempt was made. Each record
includes its dataset UUID, record URL fields,
final destination and transport details where available, source-type and
relevance classifications, a short verification note, UTC check time, and
technical limitation.

The aggregate reports the number of records and URLs examined, availability,
source-type and relevance distributions, records requiring manual review, and
records with unavailable or insufficient evidence. The report is a dated
snapshot; HTTP status and redirect behavior may change. It contains no copied
HTML, page text, or generated incident narrative.

## Request limits

The checker uses at most four workers. A thread-safe limiter keys requests by
normalized hostname and port, serializes requests to each key, and enforces a
0.5-second interval between request starts. Every HEAD, fallback GET, and
redirect hop obtains its own limiter slot. It uses finite connect and read
timeouts and no retries. The direct socket transport does not use environment
proxy settings. It identifies itself with a ReliabilityGraph audit
User-Agent. Tests use injected resolvers, fake clocks, fake Git results, and
`httpx.MockTransport`; tests do not contact live websites or live DNS.

This is not a complete network sandbox or a general SSRF defense for other
callers. The system DNS resolver has no separately enforced timeout, global
address classification cannot enforce network egress policy or account for
unusual local routing, and the transport only constrains requests made through
this checker. Operators should still use outbound network controls when running
it in an environment that can reach sensitive networks.

## Running a pinned snapshot check

The CLI requires the upstream repository root (not an arbitrary data directory).
It verifies the source checkout and inventory before making requests:

```text
uv run python scripts/build_postmortems_audit_report.py \
  --source-repo <pinned-postmortems-checkout> \
  --output reports/postmortems-audit-b784a45.json
```

Then run the point-in-time transport check. The output must be outside the
source data directory:

```text
uv run python scripts/validate_postmortems_sources.py \
  --source-repo <pinned-postmortems-checkout> \
  --output reports/postmortems-source-validation-<UTC-timestamp>.json
```

The transport report is not byte-deterministic because reachability and check
time vary. It does retain the pinned repository commit and tree identifiers,
keeps original and archive checks separate, and records the UTC timestamp for
each record and the aggregate run. Schema version 2 adds per-hop redirect
evidence, resolved destination addresses, block reasons, per-record
`request_attempted` flags, and `original_request_attempts` /
`archive_request_attempts` aggregates that exclude validation-blocked
destinations. An attempt can include a connection failure before an HTTP
request reaches the remote server. The pre-existing schema-version-1
historical report is retained unchanged; consumers must branch on
`schema_version` and must not reinterpret its recorded fields using the
version-2 meanings.
