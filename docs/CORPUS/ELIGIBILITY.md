# Deterministic corpus eligibility gate

`scripts/freeze_eligible_corpus.py` creates a manifest from the source-level
rights register. A record is eligible only when `rights_review_status` is
`reviewed`, `rights_decision` and all four independent permission fields are
`permitted`, and its terms URL, attribution requirements, reviewer, timezone-
aware review timestamp, and page-specific evidence notes are present.

The tool validates stable record identity, source-record Git blob SHA, HTTPS or
HTTP source URL, and agreement between the recorded host and URL hostname. A
malformed row fails the run. Ineligible rows are listed with reason codes;
their incident content is never read. Output records preserve the source path,
blob SHA, original URL and host, rights evidence, attribution, reviewer,
timestamp, and four permission decisions.

The manifest is deterministic: records and exclusions are sorted by record
UUID, JSON keys are sorted, and `manifest_sha256` covers the canonical
manifest content before that digest field is added. The writer refuses to
overwrite an existing output. If no records are eligible, the CLI exits
without writing an empty manifest.

Example:

```powershell
uv run python scripts/freeze_eligible_corpus.py `
  reports/postmortems-rights-register.csv `
  --output data/corpus/eligible-manifest.json
```

Reproducibility check against the same reviewed register:

```powershell
uv run python scripts/freeze_eligible_corpus.py `
  reports/postmortems-rights-register.csv `
  --output data/corpus/eligible-manifest.json `
  --verify-existing
```

Publisher-level screening is not source-level permission. No record from the
current Postmortems.app register is eligible until its individual review
records explicit permission for all four intended uses. The tool does not
fetch pages, inspect incident narratives, decide whether terms apply, or
replace human rights review.
