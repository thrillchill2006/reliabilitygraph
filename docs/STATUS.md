# ReliabilityGraph status

- **Active phase:** P6 — Verified relationship upper-bound and SQL control
- **Active gate:** G (provisional REWORK; Gate Q remains incomplete)
- **Active task:** P6 technical comparison and relation annotation evidence
- **Last validation:** 2026-11-05 P3/P4 local verification passed
- **Last green commit/tag:** None
- **Provider mode:** Deterministic mock/record-replay only; no paid provider calls
- **Corpus status:** 19-document local snapshot acquired with provenance, licensing, and current-page-only metadata
- **Next task:** Complete document-level relation annotation and agreement evidence
- **Blockers:** Gate Q remains blocked; P6 has only one metadata-verified relation and no manual annotation/agreement evidence

## Local P0 verification

The following commands passed locally from the repository directory:

```text
uv sync --frozen
uv run ruff check .
uv run pyright
uv run pytest       # 14 passed
uv run python scripts/check_secrets.py
```

## P1/P2 validation

The P1 snapshot and P2 infrastructure also pass locally:

```text
uv run python scripts/validate_corpus.py data\corpus
  P1 snapshot valid: 19 sources, 218 sections, 370 passages, 98 links
uv run pytest
  14 passed
uv run python -m reliabilitygraph.evaluation validate --questions data\benchmark\questions.json
  validated 40 question records
uv run python -m reliabilitygraph.evaluation freeze --questions data\benchmark\questions.json
  cannot freeze benchmark: benchmark contains pending human review
```

GitHub Actions is configured in `.github/workflows/ci.yml` but has not been
observed running. No Copilot Student or independent provider credentials were
copied into the repository; entitlement status remains to be checked in the
actual account. P1 Gate S passed for the expanded local snapshot. P2 Gate Q is
blocked pending manual annotation and review. The corrected benchmark contains
17 multi-source dependency candidates; 24 records contain evidence from more
than one source, including controls that are not multi-source dependencies.
The pending review worksheet is
`data/benchmark/review_annotations.json`; benchmark freeze is intentionally
not attempted successfully while records remain pending.

The user confirmed that human review was completed in conversation, but no
repository artifact records approved decisions or non-null reference answers.
The sign-off sheet still says `READY FOR HUMAN REVIEW; NOT APPROVED`, so this
confirmation does not close Gate Q. The readiness diagnostic is:

```text
uv run python scripts/check_benchmark_readiness.py
```

Its expected non-zero result lists the missing approval fields. This is the
documented provisional-development exception: engineering may continue, but
provisional metrics are never final and no blocked gate is changed to PASS.

## P3/P4 execution-order deviation

At the user's direction, P3 and P4 were implemented before formal Gate Q
closure. The benchmark remains provisional and unfrozen; no final benchmark
claim or formal Gate B/D0 pass is made.

P3 provides a deterministic SQLite/FTS5 index, hashed-vector retrieval,
hybrid scoring, metadata filters, extractive grounded answers, strict citation
validation, and provisional metrics in `docs/gates/B.md`. P4 provides the
read-only FastAPI app, minimal evidence UI, bounded requests, rate limiting,
kill switch, and Dockerfile in `docs/gates/D0.md`. No paid provider or hosting
resource was used.

## P5 provisional verification

Implemented R2 bounded iterative retrieval, R3 resolved-link expansion, and
R4 bounded long-context assembly. R3 followed zero links because the local
corpus marks its links unresolved; no arbitrary or external link was opened.
R4 uses a 1,200-token bound and reports selected passage context only.

Observed commands and results:

```text
uv run pytest
20 passed, 1 warning
uv run ruff check .
All checks passed
uv run pyright
0 errors, 0 warnings, 0 informations
uv run python scripts/build_index.py
370 passages; corpus hash 7771d6b652a0d1cc869f58b2b0367e25611f5c5e96f65a531f38f1f5a4060545
uv run python scripts/evaluate_retrieval.py
exit 0; provisional R2 recall@5 0.3704, R3 0.4188, R4 0.5858; estimated cost $0.00
uv run python scripts/check_benchmark_readiness.py
exit 1; 120 blocking fields across Q001-Q040 (expected while review remains pending)
```

Gate N remains **BLOCKED / PROVISIONAL** because Gate Q is not closed and the
benchmark is not frozen. P6 is recorded separately below.

## P6 verification

R3 local-link diagnosis found one exact canonical-URL match among 98 corpus
links: the Incident Review Ritual page references the included Incident Status
page. The remaining links are unresolved or link-only and were not promoted.
The verified relation record is in
`data/relations/verified_relations.json`; the annotation log records 19 pilot
sources pending manual document-level annotation.

Observed commands and results:

```text
uv run pytest tests/test_relations.py tests/test_retrieval.py
4 passed
uv run ruff check .
All checks passed
uv run pyright
0 errors, 0 warnings, 0 informations
uv run python scripts/validate_relations.py
validated 1 verified relation(s)
uv run python scripts/build_index.py
370 passages; corpus hash 7771d6b652a0d1cc869f58b2b0367e25611f5c5e96f65a531f38f1f5a4060545
uv run python scripts/evaluate_retrieval.py
exit 0; R5 recall@5 0.0000; R6a recall@5 0.4188; estimated costs $0.00
```

Gate G is **REWORK / PROVISIONAL**. The relation set is too sparse to support
a graph-traversal claim, and no P7 work is authorized.

## Postmortems.app audit repair

The read-only inventory was rerun against `icco/postmortems` commit
`b784a45d3e5df12fd868fecc6f55c19dcf143776`, whose actual Git tree SHA is
`3f58190e75a9ef4e292be02a8cf2a0bcda46345a`. Git object enumeration and
`git cat-file --batch` verified all 242 tracked Markdown paths, blob IDs, and
blob byte sizes. The exact combined Git blob size is 545,634 bytes. A prior
553,008-byte count came from the Windows checkout representation: 7,374 LF
bytes were expanded to CRLF, adding 7,374 bytes. All checkout files match their
blobs after newline normalization.

The aggregate-only report is committed at
`reports/postmortems-audit-b784a45.json`; its SHA-256 is
`303f150202ef8f45fce2ee35ce8117a02268420cb72ec0f04481df504688d41e`. It was
generated twice with byte-identical output. All 242 records parsed; input
records remain outside this repository and were not modified. Observed results:
108 normalized company labels, body length 9–495 words (median 250.5), one
canonical-URL pair for manual review, and zero normalized-title groups,
normalized-body groups, near-title candidates, or near-body candidates.
Source availability, content relevance, and licensing were not tested by this
inventory.

Metadata coverage and duplicate results are recorded in
`docs/CORPUS/SOURCE_AUDIT.md`. The canonical URL pair remains a manual review
candidate, not an automatic deletion decision. Source availability and rights
clearance remain open.

The audit now uses PyYAML `6.0.2` via the locked runtime dependency. The
frontmatter tests cover both list fields with inline `[]`, `null`, and `~`,
malformed YAML, and a subprocess invocation bounded by a 30-second timeout.

Observed local verification from the audit repair branch:

```text
uv sync --frozen --extra app
exit 0 (UV_LINK_MODE=copy used for this OneDrive checkout)
uv lock --check
resolved 25 packages; lockfile consistent
uv run python scripts/build_postmortems_audit_report.py --source-repo <pinned-checkout> --output reports/postmortems-audit-b784a45.json
exit 0; rerun produced byte-identical report
uv run ruff check .
All checks passed
uv run pyright
0 errors, 0 warnings, 0 informations
uv run pytest
42 passed, 1 warning
uv run python scripts/check_secrets.py
No known credential patterns found
```

## Postmortems.app original-source transport validation

The point-in-time transport check used the pinned
`icco/postmortems` snapshot at commit
`b784a45d3e5df12fd868fecc6f55c19dcf143776`, tree
`3f58190e75a9ef4e292be02a8cf2a0bcda46345a`. The pinned inventory generator
passed both before and after the transport run, verifying all 242 Markdown
paths and blobs; the upstream checkout remained clean. There were 242 original
URLs and 52 archive URLs in the snapshot.

The run started at `2026-12-30T10:39:27Z` and is recorded at
`reports/postmortems-source-validation-20261230T103913Z.json` (SHA-256
`6cc21e38c0def170d3f26b526eefbbba9e678973b25052a06b70359d13cf653a`). Its
original URL availability distribution was: 123 reachable, 68 redirected,
21 not found, 7 access restricted, 8 DNS errors, 6 timeouts, 4 TLS errors,
4 server errors, and 1 rate limited. The 52 archive URL results were: 21
reachable, 18 indeterminate, and 13 timeouts. The run recorded 246 original
HEAD/GET probe attempts and 52 archive probe attempts; redirects are followed
with a five-hop limit.

The report stores no page bodies and inspected no page content. All 242 source
types therefore remain `unknown`, all relevance values remain `unverifiable`,
and all records require manual review; this run makes no source authority,
content relevance, licensing, or reuse determination. Original and archive
source files were not modified. The generated JSON was normalized to remove
nonessential company/title metadata, redact credential-like URL components,
and label probe attempts accurately; availability classifications and check
timestamps were preserved.

Observed validation on the source-validation branch:

```text
uv sync --frozen --extra app
exit 0 (UV_LINK_MODE=copy used for this OneDrive checkout)
uv lock --check
resolved 25 packages; lockfile consistent
uv run python scripts/build_postmortems_audit_report.py --source-repo ..\upstream-postmortems --output reports\postmortems-audit-b784a45.json
exit 0 before and after transport validation; pinned report SHA-256 unchanged
uv run python scripts/validate_postmortems_sources.py --data-dir ..\upstream-postmortems\data --output reports\postmortems-source-validation-20261230T103913Z.json
exit 0; 242 records retained in report
uv run ruff check .
All checks passed
uv run pyright
0 errors, 0 warnings, 0 informations
uv run pytest
67 passed, 1 Starlette deprecation warning
uv run python scripts/check_secrets.py
No known credential patterns found
```

## Source-level rights eligibility gate

Added `src/reliabilitygraph/eligibility.py` and
`scripts/build_eligibility_manifest.py` to fail closed before corpus freezing.
Eligibility requires a completed source-level review, an explicit `permitted`
rights decision and four independent `permitted` decisions (automated
retrieval, processing, local storage, public redistribution), plus source
identity/version, terms, attribution, reviewer, UTC timestamp and page-specific
evidence.
The output preserves provenance, records exclusions by stable reason codes,
sorts deterministically and includes a manifest checksum. The writer does not
overwrite an existing manifest; the CLI refuses to write an empty one.

The committed 242-record Postmortems.app register currently yields 0 eligible
and 242 excluded records. The expected nonzero exit confirms that no manifest
was created; no record content was read, no register fields changed, and no
source is cleared. Source-level permissions and content-quality review remain
the blockers before any Postmortems.app record can be ingested or frozen.
PR #7 remains unmerged; its state is not changed by this eligibility tool.

Observed validation on `feat/rights-eligibility-gate`, based on `origin/main`:

```text
$env:UV_LINK_MODE = 'copy'; uv sync --frozen --extra app
exit 0
uv run pytest
109 passed, 1 Starlette/AnyIO deprecation warning
uv run ruff check .
All checks passed
uv run pyright
0 errors, 0 warnings, 0 informations
uv run python scripts/check_secrets.py
No known credential patterns found
uv run python scripts/build_eligibility_manifest.py reports\postmortems-rights-register-b784a45.csv --output data\corpus\postmortems-eligibility.json
exit 1 as expected; eligible=0 excluded=242; no manifest written
git diff --check
No output; clean
```

PR #8 is open at `c23d7d098cf8fafcb09103ab0e74420bfb8b1bd3`. Its `verify`
check passed for that exact head in Actions run `53305476534`.

## Synthetic rights-gated parsing

Added `src/reliabilitygraph/ingestion.py` for deterministic Markdown section
parsing and bounded overlapping chunking. It accepts an `EligibleRecord`,
revalidates its four permission dimensions and provenance, and preserves
source/version hashes, rights evidence, attribution, review metadata, section
paths, paragraph-local offsets, and stable chunk IDs. It performs no network
requests and opens no files. The tests use labelled synthetic text only; no
Postmortems.app content was read or ingested.

The actual source-level gate still excludes all 242 Postmortems.app records, so
the parser has no authorized production input yet.

Observed local validation before publishing parser changes:

```text
uv run pytest
118 passed, 1 Starlette/AnyIO deprecation warning
uv run ruff check .
All checks passed
uv run pyright
0 errors, 0 warnings, 0 informations
uv run python scripts/check_secrets.py
No known credential patterns found
git diff --check
No output; clean
```

The parser milestone was committed as `c23d7d0` (`feat: add rights-gated
markdown chunking`) and pushed to `feat/rights-eligibility-gate`. No source
records are eligible, so this parser is tested only with labelled synthetic
fixtures and is not connected to production ingestion.

## Working rules

The roadmap and corpus specification are authoritative. Each task is completed
with targeted evidence before the next task begins. Do not copy credentials,
raw uncertain-rights source content, or unverified benchmark claims into this
repository.
