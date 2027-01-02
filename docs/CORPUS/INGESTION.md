# Rights-gated document parsing

`reliabilitygraph.ingestion.parse_eligible_markdown` accepts an
`EligibleRecord` produced by the deterministic rights eligibility gate and
Markdown text already obtained through an authorized process. It is not a
fetcher: it makes no network requests and reads no file paths.

The parser rechecks that the record is reviewed, all four uses are permitted,
the source URL and host agree, and the source version is pinned. When an
original content SHA-256 was reviewed, it must match the exact UTF-8 input
bytes. Parsing preserves section paths, stable source/chunk IDs, source and
upstream-record hashes, rights evidence, attribution, reviewer, timestamp,
permission decisions, and paragraph-local character offsets.

Chunk size and overlap are deterministic character bounds. Markdown heading
hierarchy is retained as section metadata, while paragraphs remain distinct.
The implementation has only been exercised on labelled synthetic fixtures.
No Postmortems.app source body is currently eligible, fetched, or ingested.
