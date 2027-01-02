# Deterministic corpus eligibility gate

`scripts/build_eligibility_manifest.py` creates a rights-eligibility manifest
from the source-level rights register; this is not the final v1 corpus freeze.
A record is eligible only when `rights_review_status` is
`reviewed`, `rights_decision` and all four independent permission fields are
`permitted`, and its terms URL, attribution requirements, reviewer, timezone-
aware UTC review timestamp, page-specific evidence notes, and source page
revision or a valid content SHA-256 are present.

The tool validates stable record identity, source-record Git blob SHA, HTTPS or
HTTP source URL, and agreement between the recorded host and URL hostname. A
malformed row fails the run. Ineligible rows are listed with reason codes;
their incident content is never read. Output records preserve the source path,
blob SHA, original URL and host, source revision/hash, rights status and
decision, rights evidence, attribution, reviewer, timestamp, and four
permission decisions.

The manifest is deterministic: records and exclusions are sorted by record
UUID, JSON keys are sorted, and `manifest_sha256` covers the canonical
manifest content before that digest field is added. The writer refuses to
overwrite an existing output. If no records are eligible, the CLI exits
without writing an empty manifest.

Example:

```powershell
uv run python scripts/build_eligibility_manifest.py `
  reports/postmortems-rights-register.csv `
  --output data/corpus/eligible-manifest.json
```

Reproducibility check against the same reviewed register:

```powershell
uv run python scripts/build_eligibility_manifest.py `
  reports/postmortems-rights-register.csv `
  --output data/corpus/eligible-manifest.json `
  --verify-existing
```

Publisher-level screening is not source-level permission. No record from the
current Postmortems.app register is eligible until its individual review
records explicit permission for all four intended uses. The tool does not
fetch pages, inspect incident narratives, decide whether terms apply, or
replace human rights review.
