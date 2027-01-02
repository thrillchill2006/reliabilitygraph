# Postmortems.app — Corpus Source Audit

> **Audit date:** 30 December 2026
> **Status:** Pinned 242-record inventory and duplicate-candidate analysis completed. Source-by-source availability and rights clearance remain open.
> **Candidate role:** Conditional primary incident-discovery index for ReliabilityGraph v1.  
> **Candidate repository:** https://github.com/icco/postmortems  
> **Published site and JSON index:** https://postmortems.app/ and https://postmortems.app/output/

## 1. Executive decision

Postmortems.app is a compact index of public software incident material. The pinned Git snapshot contains **242 UUID-named Markdown records** under the data directory. The records provide discovery metadata and links to original incident sources.

It is **not a self-contained archive of 242 complete original incident reports**. The repository stores YAML metadata and a Markdown body. That body may be a short description imported from Dan Luu's index or an expanded narrative produced by the Postmortems.app enrichment workflow. The enrichment workflow fetches linked pages and uses Gemini to generate or expand descriptions. The fetched source HTML is transient in the fetch workflow and is not part of the persisted Postmortem record.

The rights position is mixed. The Postmortems.app repository contains a GNU GPL version 3 license file, but the upstream Dan Luu repository has no declared license in its current GitHub metadata or tree. The original pages linked by individual records are independently hosted works with their own terms. The Postmortems.app record schema does not contain a source-level license or reuse-permission field.

**Decision: conditionally accept Postmortems.app as a discovery and metadata index. Do not treat all 242 descriptions as authoritative primary evidence, and do not bulk redistribute linked source text or narrative descriptions until source-level rights and evidence-quality checks are complete.** Use it to shortlist candidate incidents. For an incident to become evidence in ReliabilityGraph, inspect the original source, establish its reuse status, preserve provenance, and ground claims and relationships in passages from that source.

This is an engineering source audit, not legal advice or a rights clearance.

## 2. Repositories, version, and snapshot

| Item | Audited value |
|---|---|
| Candidate repository | https://github.com/icco/postmortems |
| Default branch | main |
| Audited Git commit SHA | b784a45d3e5df12fd868fecc6f55c19dcf143776 |
| Audited Git tree SHA | 3f58190e75a9ef4e292be02a8cf2a0bcda46345a |
| Truncated tree response | No |
| Tracked files under data/ | 242 |
| Data file format | 242 Markdown files; no tracked JSON files in data/ |
| Combined size of data Markdown Git blobs | 545,634 bytes |
| Median Markdown Git blob size | 2,531.5 bytes |
| Smallest / largest Markdown Git blob | 212 / 4,310 bytes |
| Files smaller than 500 bytes | 31 |
| Files smaller than 1,000 bytes | 45 |

The read-only inventory and duplicate audit was run against this exact commit.
The commit resolves to the tree SHA above. All 242 Markdown blob paths, object
IDs, and byte sizes were enumerated with `git ls-tree -rl`; the sizes were read
and verified against `git cat-file --batch` blob contents. Every checked-out
file matched its Git blob after CRLF-to-LF normalization. The earlier total of
553,008 bytes was the Windows working-tree representation: its 7,374 additional
CR bytes correspond exactly to the 7,374 LF bytes expanded by Git's
`core.autocrlf` checkout conversion. It is not the Git blob total.

The aggregate-only artifact is
[`reports/postmortems-audit-b784a45.json`](../../reports/postmortems-audit-b784a45.json),
SHA-256 `303f150202ef8f45fce2ee35ce8117a02268420cb72ec0f04481df504688d41e`.
It contains aggregate metrics and each included file's path, Git blob SHA, and
byte size; it contains no Markdown body or source-page content. Generate it
from a clean checkout of the pinned upstream commit with:

```text
uv run python scripts/build_postmortems_audit_report.py \
  --source-repo <checkout-of-icco-postmortems> \
  --output reports/postmortems-audit-b784a45.json
```

The report was generated twice and was byte-identical both times. The source
checkout was outside ReliabilityGraph; no upstream record files were added to
this repository.

This artifact describes the pinned dataset inventory only. It does not measure
whether any original or archive URL is currently reachable, whether a linked
page supports its record, or whether that page is eligible for reuse. Those are
separate availability, relevance, and rights assessments.

The Git tree was retrieved recursively and was not truncated. Every tracked file in the repository's data directory was a UUID-named Markdown file. The public JSON representation is generated separately and exposed through the website's output index; it is not committed under the data directory. The repository's .gitignore explicitly excludes output/.

ReliabilityGraph was also inspected at main, tree/commit SHA 8cf96869e4bed5f1f5388ad687b51e0ceed11239. Its current docs/STATUS.md records a 19-document local Wikitech snapshot, P6 as active phase, Gate G as provisional REWORK, Gate Q as incomplete, and one verified relation. These are the repository's recorded statuses, not independent reruns of local commands.

## 3. Acquisition and data lineage

### 3.1 Upstream index

The default import source configured in Postmortems.app is:

https://raw.githubusercontent.com/danluu/post-mortems/master/README.md

The current danluu/post-mortems Git tree contains its README as the only data-bearing file. That README is a curated list of entries in a form equivalent to:

[Company](source URL). Short description.

It is therefore a **link-and-summary index**, not a local archive of the original incident-report pages.

### 3.2 Import process

The Postmortems.app importer:

1. Reads the upstream README or an operator-supplied URL/file.
2. Parses matching one-line Markdown entries using a regular expression.
3. Extracts the company label, original URL, and short description.
4. Creates a UUID-named Markdown file with YAML frontmatter and the short description as its body.
5. Skips entries whose canonical source URL already exists in the local data directory.

The import is additive. Its URL canonicalization is intended to avoid duplicate imports across common variations such as Wayback wrappers, HTTP/HTTPS, a leading www, trailing slashes, and URL fragments.

### 3.3 Enrichment process

The repository README and implementation describe this workflow:

1. Fetch the source URL.
2. Query the Internet Archive CDX service and record an available Wayback snapshot URL.
3. If the origin fetch fails, attempt to fetch the archive snapshot.
4. Extract page metadata such as title and publication date.
5. Apply regex-based category suggestions.
6. Ask Gemini for incident times, product, keywords, and an expanded incident description.
7. Preserve the original short blurb in summary when the body is rewritten.
8. Save the merged metadata and description into the Markdown record.

The README documents gemini-2.5-flash as the default enrichment model. The implementation also filters generic page titles and outputs that look like model disclaimers rather than incident descriptions. These checks reduce obvious junk, but they do not prove that every generated description is factually correct or fully supported by its linked source.

### 3.4 Published JSON

The repository README documents a generate action that creates JSON records from Markdown. The generated output directory is ignored by Git. Postmortems.app separately publishes individual JSON records under:

https://postmortems.app/output/

An inspected published JSON record contains the exported Go struct fields, with capitalized names such as UUID, URL, StartTime, Description, and SourceFetchedAt. It is a serialized representation of the Postmortems.app Markdown record, not an independent snapshot of the original source page.

## 4. Actual record schema

The Go Postmortem struct and inspected Markdown/JSON records expose the following fields:

| Field | Type / representation | Meaning and caveat |
|---|---|---|
| uuid / UUID | String | Internal Postmortems.app record identifier; not an original-source identifier. |
| url / URL | String | URL of the original linked source. |
| archive_url / ArchiveURL | Optional string | Wayback snapshot URL, when available. |
| title / Title | Optional string | Page-derived or enriched title. |
| start_time / StartTime | Optional timestamp | Incident start time, when identified. |
| end_time / EndTime | Optional timestamp | Incident end time, when identified. |
| categories / Categories | String array | Values from the repository's eight-category whitelist; hand-curated and regex-suggested labels may both contribute. |
| keywords / Keywords | Optional string array | Enriched keywords/tags. |
| company / Company | String | Company label associated with the entry. |
| product / Product | String | Product/system label; may be blank. |
| source_published_at / SourcePublishedAt | Optional timestamp | Publication time extracted from source-page metadata. |
| source_fetched_at / SourceFetchedAt | Optional timestamp | Time the enrichment process fetched a source page. |
| summary / Summary | Optional string | Original short blurb, retained when the description is expanded. |
| Markdown body / Description | String | Short description or expanded narrative; not necessarily original source text. |

The schema does **not** expose fields for source author, source publisher, source-page license, processing/storage/redistribution permission, source revision ID, immutable source-content hash, persisted raw HTML, extraction prompt/model provenance per record, or claim-to-source passage offsets.

The Markdown parser reads Description from the document body; it is not a YAML frontmatter field. The JSON generator serializes the Postmortem struct, so clients should not assume the public JSON uses snake_case keys.

## 5. Content availability and completeness

### 5.1 What is stored

The repository stores metadata and a Markdown body. It does not persist the full original incident-page HTML as part of the Postmortem record. The fetcher has a transient raw-HTML field during enrichment, but the persisted Postmortem struct has no corresponding raw-source field.

Consequently, a stored description may be:
- the short description imported from the upstream index;
- an expanded description generated from an accessible source page or Wayback snapshot; or
- a fallback short description when the source page could not be fetched or usefully processed.

The README explicitly documents dead origins without Wayback snapshots, rebrand redirects, and PDF sources. PDF content is currently fetched as bytes and ignored by the HTML extractor. It also notes that some rebrand/marketing pages can look coherent enough to evade generic junk filters and may need manual correction.

### 5.2 Directly inspected record examples

The EVE Online Trinity installer incident record is a richer example. It contains a title, event start/end times, category, keywords, company, product, source publication/fetch timestamps, the original summary, and a multi-paragraph description. Its narrative describes the installer behavior, deletion of a Windows boot configuration file, the scripting-language misunderstanding, incident response, and contributing factors.

The other end of the quality range is visible in small records inspected directly:

| Record | Stored body | Metadata visible in inspected file |
|---|---|---|
| Facebook outage deep dive (ThousandEyes source) | One-sentence blurb: a bad configuration affected Facebook and Instagram. | No title or event dates; empty categories; blank product. |
| Stack Exchange Developer Story information leak | One-sentence blurb about a user-information leak. | No title or event dates; empty categories; blank product. |
| Bitly backup credential exposure | One-sentence blurb about credentials in a hosted source-code repository. | No title or event dates; empty categories; blank product. |
| Netflix EBS outage | One-sentence blurb about an EBS outage and migration across availability zones. | No title or event dates; empty categories; blank product. |

The file inventory found 31 records smaller than 500 bytes and 45 smaller than 1,000 bytes. File size alone is not a completeness measure, but sampled records confirm that some entries are only brief index summaries with sparse metadata.

### 5.3 Metadata coverage

The pinned 242-record inventory reports the following populated-field coverage.
Null and empty values count as missing; list fields count as populated when
they contain at least one item.

| Field | Populated | Missing or empty | Coverage |
|---|---:|---:|---:|
| uuid | 242 | 0 | 100.00% |
| url | 242 | 0 | 100.00% |
| archive_url | 52 | 190 | 21.49% |
| title | 196 | 46 | 80.99% |
| start_time | 169 | 73 | 69.83% |
| end_time | 150 | 92 | 61.98% |
| company | 242 | 0 | 100.00% |
| product | 184 | 58 | 76.03% |
| source_published_at | 119 | 123 | 49.17% |
| source_fetched_at | 211 | 31 | 87.19% |
| summary | 195 | 47 | 80.58% |
| categories | 186 | 56 | 76.86% |
| keywords | 195 | 47 | 80.58% |

The audit found 108 distinct non-empty company labels after case-folded
alphanumeric normalization.
Parsed body length ranged from 9 to 495 words, with a median of 250.5 words.
Seventeen records were under 25 words, 34 under 50, 47 under 100, and 119
under 250. These counts describe the stored Markdown body, not the completeness
or accuracy of the linked original source.

The audit counted these category assignments in the pinned record metadata:

| Category | Inventory assignments |
|---|---:|
| automation | 101 |
| cascading-failure | 38 |
| cloud | 108 |
| config-change | 111 |
| hardware | 24 |
| security | 51 |
| time | 17 |
| undescriptive | 0 |

These total 450 category assignments across 242 records. They are multi-label category counts, not mutually exclusive record counts.

## 6. Duplicate and near-duplicate assessment

### 6.1 Existing protection

The importer uses a canonical URL representation when checking whether an entry already exists. Its canonicalization:
- unwraps recognized Wayback URLs to their original URL;
- forces the scheme to HTTPS;
- lowercases the host and strips a leading www;
- removes URL fragments; and
- removes trailing slashes from the path.

This is useful protection against common URL variants during repeated additive imports.

### 6.2 Limits and audit result

The current directory validation checks records individually: URL presence/parseability, allowed categories, non-empty keywords, event-date ordering, and non-empty descriptions. It does not enforce uniqueness of canonical source URLs across the full directory. The importer also does not implement semantic near-duplicate detection.

The canonicalizer does not establish that two different URLs refer to different incidents, and it does not normalize every possible query-string or redirect variation.

The read-only audit found one exact canonical-URL group containing two records. The URLs point to the same Chromium issue, with a comment fragment on one record. It found no duplicate normalized-title groups, normalized-body groups, near-title candidates, or near-body candidates under the documented thresholds. The URL group is a review candidate, not an automatic duplicate decision; UUID filenames do not prove unique incidents.

The audit compares normalized body fingerprints and review candidates, but it does not establish incident identity. Multiple sources may describe one event, and one source may discuss multiple incidents; those cases still require human classification rather than blind deletion.

## 7. Source URLs and provenance

Each record retains an original url and may have an archive_url. It can also carry source_published_at and source_fetched_at. These are useful discovery anchors, but insufficient for immutable and claim-level provenance.

Important gaps:
- no stable revision/version identifier for the original source page;
- no immutable hash of the exact source representation used by enrichment;
- no persisted raw source HTML/text snapshot in the Postmortem model;
- no source author/publisher field;
- no record-level source type (first-party postmortem, third-party analysis, Q&A, status page, etc.);
- no source-level license or permitted-use assessment;
- no per-record extraction prompt/model-version record;
- no source passage IDs, offsets, or claim-level citation map.

A source URL plus fetch timestamp does not prove that the currently served page contains the same text that was used to generate the stored description.

## 8. Licensing, attribution, and redistribution

### 8.1 Postmortems.app repository license

The audited icco/postmortems repository contains a GNU General Public License version 3 license file. The Postmortems.app About page also displays GPL-3.

This establishes the repository's declared code/project license. It must **not** be treated as evidence that every linked incident report or upstream description is relicensed under GPL-3.

### 8.2 Upstream Dan Luu index

The current danluu/post-mortems Git tree has no LICENSE file, and GitHub's repository metadata reports no detected license (license: null). The README contains curated descriptions and links. Public visibility of that README does not establish blanket permission to redistribute its expressive text.

### 8.3 Original linked pages

The 242 records point to independently hosted pages. Those pages may be first-party incident reports, third-party analyses, community Q&A, or other content. Their licenses, terms, and reuse conditions must be considered at the original-source level. The Postmortems.app schema does not contain a per-record license or redistribution-permission field, and no comprehensive source-by-source rights register was found in the audited tree.

### 8.4 Required rights treatment

Until each selected source has been reviewed:
- preserve its source URL and attribution as discovery metadata;
- do not assume its description or original page may be publicly redistributed;
- do not copy the entire upstream README into ReliabilityGraph;
- do not publish full narrative text merely because it is visible through the Postmortems.app website or JSON endpoint;
- represent rights status explicitly and separately from technical ingestion status.

For each selected original source, record its owner/publisher, applicable license/terms URL, attribution requirements, whether automated retrieval is allowed, whether local processing/storage is permitted, and whether public redistribution is permitted. A source may be usable for discovery or linking without being approved for redistribution of its text.

This is a conservative engineering control, not a legal determination about any particular page.

## 9. Suitability for ReliabilityGraph

### Strengths

- Incident-oriented content, rather than generic technical documentation alone.
- A compact index of 242 entries across 111 companies.
- Metadata that supports discovery, filtering, and initial grouping.
- Original source URLs and optional Wayback archive URLs.
- Narrative descriptions that can help identify candidate incidents, symptoms, mechanisms, impacts, mitigations, and follow-up actions.
- A published JSON representation convenient for read-only discovery.

### Weaknesses

- Stored descriptions can be short summaries or LLM-expanded narratives rather than complete primary reports.
- Some records are short and metadata-poor.
- Linked sources are heterogeneous; not every entry is an original first-party postmortem.
- The stored narrative has no claim-level source citations or passage-level provenance.
- The original source representation is not preserved immutably in the record.
- Per-source reuse rights are unresolved.
- One exact canonical-URL pair was identified for manual review; no other exact
  or near-duplicate candidates met the audit's documented criteria.
- The corpus is relatively small and category counts are imbalanced; it should not be presented as representative of all production incidents.

### Fit with ReliabilityGraph evidence requirements

Postmortems.app is currently a **candidate index**, not a trusted evidence layer. ReliabilityGraph requires every extracted claim and graph relationship to retain its source document and supporting passage identifiers. It must distinguish documented facts, source-attributed claims, model hypotheses, and analyst inferences, and it must abstain when available evidence is insufficient.

A Postmortems.app Description field alone does not meet those requirements. It can help locate candidate incidents, but a causal or dependency relationship must be checked against the original source page or another independently inspected, rights-eligible evidence document. A generated summary must never become its own evidence for a causal relationship.

## 10. Ingestion decision

| Intended use | Decision | Reason |
|---|---|---|
| Discovery catalogue of IDs, company labels, categories, and original source URLs | **Conditional** | Useful as an index, subject to applicable access/API terms and attribution. |
| Short descriptions for shortlisting incidents | **Conditional** | Treat as secondary summaries, not verified source claims. |
| Bulk ingest all Description fields as authoritative evidence | **Blocked** | Mixed completeness, generated descriptions, no claim-level provenance, unresolved source-level rights. |
| Store complete linked source pages | **Blocked per record until reviewed** | Original pages have independent access and reuse conditions. |
| Publicly redistribute all 242 descriptions or linked incident pages | **Blocked pending rights review** | Repository GPL-3 does not establish rights over all third-party material. |
| Use selected original source pages as evidence | **Permitted only after source-level review** | Requires provenance, rights assessment, source status, and passage-level support. |

**Recommended role:** use Postmortems.app as the incident-discovery layer for selecting a small, diverse, rights-eligible collection of original incident documents. Do not use generated descriptions as the gold evidence corpus.

## 11. Required checks before building an ingestion adapter

1. **Review the completed machine-readable inventory of all 242 records:** confirm the recorded field coverage, category counts, source domains, body lengths, and successful parse of every tracked Markdown record against the pinned tree.
2. **Review the identified canonical-URL pair:** determine whether it is a repeated record or a distinct comment-level source; do not remove either record automatically. The audit found no normalized-title, normalized-body, or near-duplicate candidates at its stated thresholds.
3. **Source availability review:** classify sources as live, redirected, blocked, dead, archived-only, PDF, or non-incident page. A successful HTTP 200 response does not imply relevant content.
4. **Record-level rights assessment:** separately establish automated retrieval, local processing/storage, attribution, and redistribution status for each selected original source.
5. **Evidence-quality review:** compare Postmortems.app summaries with original sources; identify unsupported details or model-generated claims that must be removed or qualified.
6. **Evaluation subset construction:** write evaluation questions from eligible original sources, not solely from generated summaries.

Only after these checks establish which records and source content are eligible should the ingestion adapter and normalized source schema be designed.

## 12. Recommended provenance fields for eligible source documents

At minimum, a ReliabilityGraph source record should retain:
- source_record_id and source_url;
- canonical_url and optional archive_url;
- source_title, source_publisher, and source_author, where identifiable;
- source_type (first-party postmortem, third-party analysis, Q&A, status page, operational guide, etc.);
- source_published_at, retrieved_at, and source revision/last-modified information where available;
- content_hash for the exact acquired representation;
- acquisition_method and parser/version;
- license_or_terms_url, rights_status, and separate decisions for processing, local storage, and redistribution;
- description_origin (original source text, curated blurb, model-generated summary, or analyst note);
- passage IDs and offsets supporting every extracted claim and relation.

Do not infer these values merely because Postmortems.app has a similarly named field.

## 13. Project scope correction

The 2 January 2027 project-scope correction makes Postmortems.app the
intended ReliabilityGraph v1 corpus and supersedes the earlier Wikimedia
Wikitech-first designation. Wikitech-specific research and any local Wikitech
snapshot remain historical or separately scoped; they must not be silently
combined with Postmortems.app or treated as v1 prerequisites.

This audit remains a conservative index/candidate assessment. It does not
clear any original source or change per-record rights decisions. The canonical
corpus specification and status now distinguish the Postmortems.app
discovery inventory from eligible source evidence and track the remaining
rights and content-quality gates.

## 14. Source register

| ID | Source | Audit purpose |
|---|---|---|
| S1 | https://github.com/icco/postmortems | Candidate repository, current branch and tree structure. |
| S2 | https://github.com/icco/postmortems/blob/main/README.md | Corpus description, import/enrich/generate workflow, field schema, documented limitations, default model. |
| S3 | https://github.com/icco/postmortems/blob/main/LICENSE | Repository-level GNU GPL version 3 text. |
| S4 | https://github.com/icco/postmortems/blob/main/postmortem.go | Persisted Postmortem struct, Markdown parser, JSON generation. |
| S5 | https://github.com/icco/postmortems/blob/main/extract.go | Upstream README parsing and additive import behavior. |
| S6 | https://github.com/icco/postmortems/blob/main/urls.go | URL canonicalization and Wayback URL handling. |
| S7 | https://github.com/icco/postmortems/blob/main/tool/import.go | Default upstream source and import/enrichment orchestration. |
| S8 | https://github.com/icco/postmortems/blob/main/tool/fetch.go | Origin and Wayback fetching. |
| S9 | https://github.com/icco/postmortems/blob/main/tool/enrich.go | Enrichment logic and quality filters. |
| S10 | https://github.com/icco/postmortems/blob/main/validate.go | Existing record validation; no directory-wide uniqueness gate. |
| S11 | https://github.com/danluu/post-mortems | Upstream curated list; no license file in the inspected current tree. |
| S12 | https://postmortems.app/about | Website-reported totals, company count, categories, and displayed license. |
| S13 | https://postmortems.app/output/ | Published index of individual JSON records. |
| S14 | https://postmortems.app/output/01494547-7ee9-4169-a0c0-d921fa309d83.json | Inspected example of a richer JSON record and expanded description. |
| S15 | https://github.com/thrillchill2006/reliabilitygraph/blob/main/docs/STATUS.md | Current ReliabilityGraph phase, local corpus state, and gate status. |
| S16 | https://github.com/thrillchill2006/reliabilitygraph/blob/main/docs/CORPUS/CORPUS_SPECIFICATION.md | Canonical corpus specification updated to supersede Wikitech-first scope and define Postmortems.app v1 eligibility. |

---

**Audit conclusion:** Postmortems.app is useful for discovery and candidate selection, but current evidence does not support treating all 242 records as complete primary incident documents or uniformly redistributable text. Keep it conditional, complete the record-level rights, quality, and duplicate checks, and only then design the ingestion adapter.
