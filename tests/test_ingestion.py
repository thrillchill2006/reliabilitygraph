import hashlib
from typing import cast

import pytest

from reliabilitygraph.eligibility import EligibleRecord, PermissionSet
from reliabilitygraph.ingestion import parse_eligible_markdown


def eligible_record() -> EligibleRecord:
    return {
        "record_uuid": "00000000-0000-4000-8000-000000000001",
        "source_record_path": "data/synthetic-record.md",
        "source_record_git_blob_sha": "a" * 40,
        "original_source_url": "https://publisher.example.invalid/synthetic",
        "original_source_host": "publisher.example.invalid",
        "source_page_revision": "synthetic-revision-1",
        "original_content_sha256": "",
        "rights_review_status": "reviewed",
        "rights_decision": "permitted",
        "license_or_terms_url": "https://publisher.example.invalid/terms",
        "attribution_requirements": "Synthetic fixture attribution",
        "permissions": {
            "automated_retrieval": "permitted",
            "processing": "permitted",
            "local_storage": "permitted",
            "public_redistribution": "permitted",
        },
        "reviewer": "synthetic-reviewer",
        "reviewed_at_utc": "2027-01-02T00:00:00Z",
        "evidence_notes": "Synthetic fixture; no real source rights are asserted.",
    }


def test_synthetic_markdown_sections_and_provenance_are_preserved() -> None:
    body = (
        "# Synthetic incident\n\n"
        "## Symptoms\n\n"
        "Synthetic service returned errors during a test.\n\n"
        "## Cause\n\n"
        "Synthetic configuration mismatch caused the fixture failure."
    )

    chunks = parse_eligible_markdown(eligible_record(), body)

    assert [chunk.section_path for chunk in chunks] == [
        "Synthetic incident / Symptoms",
        "Synthetic incident / Cause",
    ]
    assert chunks[0].text == "Synthetic service returned errors during a test."
    assert chunks[0].source_id == eligible_record()["record_uuid"]
    assert chunks[0].source_url == eligible_record()["original_source_url"]
    assert chunks[0].license_or_terms_url.endswith("/terms")
    assert chunks[0].permissions == tuple(
        sorted(eligible_record()["permissions"].items())
    )
    assert chunks[0].ingested_content_sha256 == hashlib.sha256(
        body.encode("utf-8")
    ).hexdigest()


def test_chunking_is_bounded_overlapping_and_deterministic() -> None:
    body = "# Synthetic\n\n" + ("synthetic " * 12)

    first = parse_eligible_markdown(
        eligible_record(), body, max_chars=40, overlap_chars=8
    )
    second = parse_eligible_markdown(
        eligible_record(), body, max_chars=40, overlap_chars=8
    )

    assert first == second
    assert len(first) > 1
    assert all(len(chunk.text) <= 40 for chunk in first)
    assert first[0].end_char - first[1].start_char == 8
    assert len({chunk.chunk_id for chunk in first}) == len(first)


def test_heading_changes_are_reflected_in_chunk_identity() -> None:
    record = eligible_record()
    symptoms = parse_eligible_markdown(record, "## Symptoms\n\nSynthetic evidence.")
    impact = parse_eligible_markdown(record, "## Impact\n\nSynthetic evidence.")

    assert symptoms[0].text == impact[0].text
    assert symptoms[0].chunk_id != impact[0].chunk_id


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        (
            "rights_review_status",
            "not_assessed",
            "source_level_review_not_complete",
        ),
        ("rights_decision", "unclear", "source_rights_not_permitted"),
    ],
)
def test_unresolved_rights_records_cannot_be_parsed(
    field: str, value: str, message: str
) -> None:
    record = eligible_record()
    if field == "rights_review_status":
        record["rights_review_status"] = value
    else:
        record["rights_decision"] = value

    with pytest.raises(ValueError, match=message):
        parse_eligible_markdown(record, "# Synthetic\n\nSynthetic text.")


def test_any_unpermitted_use_blocks_parsing() -> None:
    record = eligible_record()
    record["permissions"]["local_storage"] = "unclear"

    with pytest.raises(ValueError, match="local_storage_not_permitted"):
        parse_eligible_markdown(record, "# Synthetic\n\nSynthetic text.")


def test_missing_permission_dimension_blocks_parsing() -> None:
    record = eligible_record()
    record["permissions"] = cast(
        PermissionSet,
        {
            "automated_retrieval": "permitted",
            "local_storage": "permitted",
            "public_redistribution": "permitted",
        },
    )

    with pytest.raises(ValueError, match="permission_dimensions_incomplete"):
        parse_eligible_markdown(record, "# Synthetic\n\nSynthetic text.")


def test_pinned_content_hash_must_match_exact_input() -> None:
    record = eligible_record()
    record["source_page_revision"] = ""
    record["original_content_sha256"] = "b" * 64

    with pytest.raises(ValueError, match="does not match"):
        parse_eligible_markdown(record, "# Synthetic\n\nSynthetic text.")


def test_invalid_chunking_and_empty_documents_fail() -> None:
    record = eligible_record()
    with pytest.raises(ValueError, match="max_chars must be positive"):
        parse_eligible_markdown(record, "Synthetic text.", max_chars=0)
    with pytest.raises(ValueError, match="overlap_chars"):
        parse_eligible_markdown(
            record, "Synthetic text.", max_chars=10, overlap_chars=10
        )
    with pytest.raises(ValueError, match="source document is empty"):
        parse_eligible_markdown(record, "  \n")
    with pytest.raises(ValueError, match="no text paragraphs"):
        parse_eligible_markdown(record, "# Heading only")
