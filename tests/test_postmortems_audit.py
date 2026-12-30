from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import cast

import pytest

from reliabilitygraph.postmortems_audit import (
    AuditError,
    build_report,
    canonicalize_url,
    load_record,
)


def write_record(
    root: Path,
    filename: str,
    *,
    url: str,
    title: str,
    company: str = "Example Corp",
    categories: str = "- cloud\n- config-change",
    body: str = (
        "The database service became unavailable during a regional failover. "
        "Operators identified a stale configuration, disabled the affected "
        "route, restored service, and documented follow-up actions."
    ),
) -> Path:
    path = root / filename
    category_yaml = (
        f" {categories}" if categories in {"[]", "null", "~"} else f"\n{categories}"
    )
    path.write_text(
        f"""---
uuid: {filename.removesuffix(".md")}
url: "{url}"
title: "{title}"
categories:{category_yaml}
company: "{company}"
product: "Example Database"
keywords:
- failover
- database
start_time: ""
end_time: ""
source_published_at: ""
source_fetched_at: ""
summary: ""

---

{body}
""",
        encoding="utf-8",
    )
    return path


def test_canonicalize_url_matches_common_postmortems_variants() -> None:
    assert (
        canonicalize_url("http://www.example.com/incident/")
        == "https://example.com/incident"
    )
    assert (
        canonicalize_url(
            "https://web.archive.org/web/20240201123456/"
            "https://www.example.com/incident#timeline"
        )
        == "https://example.com/incident"
    )
    assert canonicalize_url("not a url/") == "not a url"


def test_load_record_parses_metadata_lists_and_body(tmp_path: Path) -> None:
    path = write_record(
        tmp_path,
        "incident-1.md",
        url="https://example.com/incident",
        title="Database incident",
    )

    record = load_record(path, tmp_path)

    assert record.uuid == "incident-1"
    assert record.company == "Example Corp"
    assert record.values["categories"] == ["cloud", "config-change"]
    assert record.values["keywords"] == ["failover", "database"]
    assert "regional failover" in record.body


def test_build_report_finds_url_title_and_body_duplicates_without_mutation(
    tmp_path: Path,
) -> None:
    first = write_record(
        tmp_path,
        "incident-1.md",
        url="http://www.example.com/incident/",
        title="Database incident in region A",
    )
    second = write_record(
        tmp_path,
        "incident-2.md",
        url="https://example.com/incident",
        title="Database incident in region A",
        body=(
            "  The database service became unavailable during a regional "
            "failover. Operators identified a stale configuration, disabled "
            "the affected route, restored service, and documented follow-up "
            "actions.  "
        ),
    )
    before = {path.name: path.read_bytes() for path in (first, second)}

    report = build_report(tmp_path)

    duplicates = cast(dict[str, object], report["duplicate_analysis"])
    url_groups = cast(list[object], duplicates["canonical_url_groups"])
    title_groups = cast(list[object], duplicates["normalized_title_groups"])
    body_groups = cast(list[object], duplicates["normalized_body_groups"])
    assert len(url_groups) == 1
    assert len(title_groups) == 1
    assert len(body_groups) == 1

    scope = cast(dict[str, object], report["scope"])
    assert scope["markdown_records"] == 2
    assert scope["input_modified"] is False
    assert {path.name: path.read_bytes() for path in (first, second)} == before


def test_build_report_counts_missing_fields_and_short_bodies(tmp_path: Path) -> None:
    write_record(
        tmp_path,
        "minimal.md",
        url="https://example.com/minimal",
        title="",
        categories="[]",
        body="One short summary.",
    )

    report = build_report(tmp_path)

    metadata = cast(dict[str, object], report["metadata"])
    coverage = cast(dict[str, object], metadata["field_coverage"])
    title_coverage = cast(dict[str, object], coverage["title"])
    categories_coverage = cast(dict[str, object], coverage["categories"])
    assert title_coverage["missing_or_empty"] == 1
    assert categories_coverage["missing_or_empty"] == 1

    body_lengths = cast(dict[str, object], report["body_lengths"])
    assert body_lengths["under_25_words"] == 1


def test_load_record_rejects_missing_frontmatter_or_url(tmp_path: Path) -> None:
    missing_frontmatter = tmp_path / "no-frontmatter.md"
    missing_frontmatter.write_text("An incident description.", encoding="utf-8")
    with pytest.raises(AuditError, match="frontmatter"):
        load_record(missing_frontmatter, tmp_path)

    missing_url = tmp_path / "no-url.md"
    missing_url.write_text("---\ncompany: Example\n---\nBody\n", encoding="utf-8")
    with pytest.raises(AuditError, match="url"):
        load_record(missing_url, tmp_path)


@pytest.mark.parametrize("field", ["categories", "keywords"])
@pytest.mark.parametrize("empty_value", ["[]", "null", "~"])
def test_load_record_parses_empty_yaml_list_forms(
    tmp_path: Path,
    field: str,
    empty_value: str,
) -> None:
    other_field = "keywords" if field == "categories" else "categories"
    path = tmp_path / "empty-list.md"
    path.write_text(
        f"""---
url: https://example.com/incident
{field}: {empty_value}
{other_field}:
  - kept
---
Incident description.
""",
        encoding="utf-8",
    )

    record = load_record(path, tmp_path)

    assert record.values[field] == []
    assert record.values[other_field] == ["kept"]


def test_load_record_rejects_malformed_yaml_frontmatter(tmp_path: Path) -> None:
    path = tmp_path / "malformed.md"
    path.write_text(
        "---\nurl: https://example.com/incident\ncategories: [cloud\n---\nBody\n",
        encoding="utf-8",
    )

    with pytest.raises(AuditError, match="invalid YAML frontmatter"):
        load_record(path, tmp_path)


@pytest.mark.parametrize(
    ("frontmatter", "message"),
    [
        ("url: https://example.com/incident\ncategories: cloud", "must be a list"),
        ("url: [https://example.com/incident]", "must be a scalar"),
        (
            "url: https://example.com/incident\nunexpected: retained?",
            "unknown YAML frontmatter field",
        ),
        (
            "url: https://example.com/incident\nurl: https://example.com/other",
            "duplicate key",
        ),
        ("- https://example.com/incident", "must be a mapping"),
    ],
)
def test_load_record_rejects_unexpected_yaml_shapes(
    tmp_path: Path,
    frontmatter: str,
    message: str,
) -> None:
    path = tmp_path / "unexpected-shape.md"
    path.write_text(f"---\n{frontmatter}\n---\nBody\n", encoding="utf-8")

    with pytest.raises(AuditError, match=message):
        load_record(path, tmp_path)


def test_load_record_preserves_quoted_unquoted_unicode_and_missing_fields(
    tmp_path: Path,
) -> None:
    path = tmp_path / "unicode.md"
    path.write_text(
        """---
url: https://example.com/incident
title: "Résumé: 東京"
company: Société 東京
categories: [cloud, "config-change"]
---
Incident description.
""",
        encoding="utf-8",
    )

    record = load_record(path, tmp_path)

    assert record.title == "Résumé: 東京"
    assert record.company == "Société 東京"
    assert record.values["categories"] == ["cloud", "config-change"]
    assert record.values["keywords"] == []
    assert record.values["product"] == ""


def test_cli_output_is_valid_json_and_input_remains_unchanged(
    tmp_path: Path,
) -> None:
    from reliabilitygraph.postmortems_audit import main

    data_dir = tmp_path / "data"
    data_dir.mkdir()
    source = write_record(
        data_dir,
        "incident.md",
        url="https://example.com/incident",
        title="Example incident",
    )
    before = source.read_bytes()
    output = tmp_path / "report.json"

    result = main(
        [
            "--data-dir",
            str(data_dir),
            "--output",
            str(output),
        ]
    )

    assert result == 0
    rendered = output.read_text(encoding="utf-8")
    report = json.loads(rendered)
    assert report["scope"]["markdown_records"] == 1
    assert "The database service became unavailable" not in rendered
    assert source.read_bytes() == before


def test_cli_subprocess_has_timeout_and_emits_report(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    write_record(
        data_dir,
        "incident.md",
        url="https://example.com/incident",
        title="Example incident",
    )

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "reliabilitygraph.postmortems_audit",
            "--data-dir",
            str(data_dir),
        ],
        capture_output=True,
        check=False,
        cwd=Path(__file__).parents[1],
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["scope"]["markdown_records"] == 1


def test_cli_refuses_output_inside_source_directory(
    tmp_path: Path,
) -> None:
    from reliabilitygraph.postmortems_audit import main

    data_dir = tmp_path / "data"
    data_dir.mkdir()
    source = write_record(
        data_dir,
        "incident.md",
        url="https://example.com/incident",
        title="Example incident",
    )
    before = source.read_bytes()
    output = data_dir / "report.json"

    result = main(
        [
            "--data-dir",
            str(data_dir),
            "--output",
            str(output),
        ]
    )

    assert result == 2
    assert not output.exists()
    assert source.read_bytes() == before
