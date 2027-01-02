# Postmortems.app — Rights and Provenance Register

> **Assessment type:** engineering eligibility register; not legal advice or legal clearance.  
> **Snapshot:** `icco/postmortems` commit `b784a45d3e5df12fd868fecc6f55c19dcf143776`, tree `3f58190e75a9ef4e292be02a8cf2a0bcda46345a`.  
> **Register generated from:** ReliabilityGraph transport report checked at `2026-12-30T10:39:27Z`.  
> **Coverage:** 242 of 242 pinned source records; exact UUID-set match verified against the aggregate inventory.

## Decision

**No original source in this register is approved for ingestion or redistribution yet.** All 242 rows are marked `blocked_pending_source_level_review`. This is deliberate: a transport check is not a content review, and neither public accessibility nor an upstream repository's license establishes permission to copy a separately hosted incident report.

The register is a controlled work queue. It preserves the source URL, optional archive URL, pinned Postmortems.app record path/blob identity, and the dated transport outcome while leaving rights and provenance claims explicitly unassessed.

## What the transport report establishes

The report is dated 2026-12-30T10:39:27Z and checks URLs without reading or persisting page bodies.

### Original-source availability (historical point-in-time result)

| Result | Records |
|---|---:|
| `access_restricted` | 7 |
| `dns_error` | 8 |
| `not_found` | 21 |
| `rate_limited` | 1 |
| `reachable` | 123 |
| `redirected` | 68 |
| `server_error` | 4 |
| `timeout` | 6 |
| `tls_error` | 4 |

### Archive URL availability (where an archive URL was present)

| Result | Records |
|---|---:|
| `indeterminate` | 18 |
| `reachable` | 21 |
| `timeout` | 13 |

- Records examined: 242
- Original URL checks: 242
- Archive URLs present/checked: 52/52
- Source type classified as `unknown`: 242
- Relevance classified as `unverifiable`: 242
- Records requiring manual review: 242

These are historical transport outcomes, not current availability claims. Redirected, reachable, or archived URLs still require human content inspection. A 403/429 or a network error must not be interpreted as a rights conclusion.

## Rights are separate permissions

For each original publisher/source, reviewers must assess and record independently:

1. **Automated retrieval:** whether automated access is permitted under applicable terms, robots policy, API terms, and technical restrictions.
2. **Processing:** whether local parsing, indexing, embedding, and model-assisted analysis are permitted.
3. **Local storage:** whether retaining the source text or derived extracts is permitted, and for how long.
4. **Public redistribution:** whether publishing source text, excerpts, embeddings, or derived material is permitted, including required attribution and license notices.

A source may be eligible for link-only discovery while being ineligible for text storage or public redistribution. Do not collapse these permissions into one generic `licensed` boolean.

### Upstream license boundary

- The `icco/postmortems` repository declares GPL-3 for its project/code. That does not relicense third-party linked pages or guarantee rights in imported descriptions.
- The upstream `danluu/post-mortems` index has no declared license in the inspected snapshot. Public availability is not a blanket redistribution grant.
- Every original publisher's page has its own rights/terms context. A Wayback copy does not automatically grant additional reuse rights.
- The Postmortems.app description may be an imported blurb or model-expanded summary. It is not a substitute for inspecting the original source and does not become primary evidence merely by being stored in Markdown.

## Provenance gaps and required evidence

The pinned inventory provides a source-record UUID, path, Git blob SHA, and original URL; the historical transport report provides checked/final URLs and timestamps. These identify the *index record* and the transport observation, not the exact original page bytes.

Before a row can be promoted, record:

- original publisher/author and source type;
- the exact license or terms URL, version/date checked, and relevant permission basis;
- attribution text/notice requirements;
- separate retrieval, processing, local-storage, and redistribution decisions;
- source revision/last-modified/archival timestamp where available;
- hash of the exact original content representation actually acquired;
- acquisition time, method, parser/version, and any transformation/model provenance;
- content inspection result and passage-level evidence references;
- reviewer, review date, and rationale for the eligibility decision.

The `source_record_git_blob_sha` column is only the SHA of the Postmortems.app Markdown record in the pinned Git snapshot. It is **not** a hash of the original linked page. The `original_content_sha256` field is therefore `not_captured` in this register.

## Register fields and current policy

The CSV at `reports/postmortems-rights-register-b784a45.csv` contains one row for each pinned record. All rights-permission fields are `not_assessed`; content review is `not_inspected`; every decision is `blocked_pending_source_level_review`. Empty terms/reviewer fields mean no evidence was recorded, not that no license or owner exists.

Allowed future decisions should be constrained to explicit states such as:

- `eligible_link_only`
- `eligible_processing_and_storage`
- `eligible_public_redistribution`
- `blocked`
- `needs_clarification`

A decision must identify its scope and supporting evidence. Do not infer permission from HTTP status, robots.txt alone, an aggregator's license, or the mere presence of an archive URL.

## Promotion gate

A record may enter the ReliabilityGraph evidence corpus only after:
1. the original page has been inspected and classified as relevant;
2. its source identity and exact acquired representation are recorded;
3. retrieval, processing, and storage permissions are supported by documented terms or another reviewed basis;
4. redistribution is separately approved before any public source text is included;
5. claims and relations are grounded in original-source passages, not solely in Postmortems.app descriptions;
6. an accountable reviewer records the decision and date.

**Current result: 0/242 eligible; 242/242 blocked pending review.** This is a conservative gate state, not a finding that every source prohibits reuse.
