import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

from reliabilitygraph.eligibility import (
    PERMISSION_FIELDS,
    inspect_rights_register,
    verify_eligibility_manifest,
    write_eligibility_manifest,
)

FIELDNAMES = [
    "record_uuid",
    "source_record_path",
    "source_record_git_blob_sha",
    "original_source_url",
    "original_source_host",
    "source_page_revision",
    "original_content_sha256",
    "rights_review_status",
    "license_or_terms_url",
    "attribution_requirements",
    *PERMISSION_FIELDS,
    "rights_decision",
    "reviewer",
    "reviewed_at_utc",
    "notes",
]


def permitted_row(
    record_uuid: str = "00000000-0000-4000-8000-000000000001",
) -> dict[str, str]:
    row = {
        "record_uuid": record_uuid,
        "source_record_path": "data/fixture.md",
        "source_record_git_blob_sha": "a" * 40,
        "original_source_url": "https://publisher.example.invalid/incident",
        "original_source_host": "publisher.example.invalid",
        "source_page_revision": "revision-1",
        "original_content_sha256": "",
        "rights_review_status": "reviewed",
        "license_or_terms_url": "https://publisher.example.invalid/terms",
        "attribution_requirements": "Attribution to publisher and author required",
        "rights_decision": "permitted",
        "reviewer": "reviewer-1",
        "reviewed_at_utc": "2027-01-02T00:00:00Z",
        "notes": "Terms section 4 grants the listed source-specific permissions.",
    }
    row.update({field: "permitted" for field in PERMISSION_FIELDS})
    return row


def write_register(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def test_manifest_includes_only_source_level_fully_permitted_records(
    tmp_path: Path,
) -> None:
    permitted = permitted_row()
    unresolved = permitted_row("00000000-0000-4000-8000-000000000002")
    unresolved["local_storage_permission"] = "unclear"
    register = tmp_path / "rights.csv"
    write_register(register, [unresolved, permitted])

    report = inspect_rights_register(register)

    assert report["eligible_count"] == 1
    assert report["excluded_count"] == 1
    manifest = report["manifest"]
    assert [item["record_uuid"] for item in manifest["eligible_records"]] == [
        permitted["record_uuid"]
    ]
    assert manifest["excluded_records"] == [
        {
            "record_uuid": unresolved["record_uuid"],
            "reason_codes": ["local_storage_not_permitted"],
        }
    ]
    assert manifest["eligible_records"][0]["permissions"] == {
        "automated_retrieval": "permitted",
        "processing": "permitted",
        "local_storage": "permitted",
        "public_redistribution": "permitted",
    }
    assert manifest["eligible_records"][0]["rights_decision"] == "permitted"
    assert manifest["eligible_records"][0]["source_page_revision"] == "revision-1"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("rights_review_status", "not_assessed"),
        ("rights_decision", "blocked_pending_source_level_review"),
        ("automated_retrieval_permission", "unclear"),
        ("processing_permission", "restricted"),
        ("local_storage_permission", "excluded"),
        ("public_redistribution_permission", "not_assessed"),
        ("reviewer", ""),
        ("reviewed_at_utc", "2027-01-02T00:00:00"),
        ("reviewed_at_utc", "2027-01-02T01:00:00+01:00"),
        ("source_page_revision", "not_captured"),
        ("source_page_revision", ""),
        ("original_content_sha256", "not-a-sha256"),
        ("license_or_terms_url", ""),
        ("notes", "No content or rights review is implied by transport status."),
    ],
)
def test_unresolved_or_incomplete_review_never_enters_eligible_manifest(
    tmp_path: Path, field: str, value: str
) -> None:
    row = permitted_row()
    row[field] = value
    register = tmp_path / "rights.csv"
    write_register(register, [row])

    report = inspect_rights_register(register)

    assert report["eligible_count"] == 0
    assert report["excluded_count"] == 1
    assert report["manifest"]["eligible_records"] == []


def test_manifest_digest_is_stable_across_register_row_order(tmp_path: Path) -> None:
    first = permitted_row()
    second = permitted_row("00000000-0000-4000-8000-000000000002")
    forward = tmp_path / "forward.csv"
    reverse = tmp_path / "reverse.csv"
    write_register(forward, [first, second])
    write_register(reverse, [second, first])

    forward_digest = inspect_rights_register(forward)["manifest"]["manifest_sha256"]
    reverse_digest = inspect_rights_register(reverse)["manifest"]["manifest_sha256"]

    assert forward_digest == reverse_digest


def test_content_hash_can_pin_source_version_without_revision(tmp_path: Path) -> None:
    row = permitted_row()
    row["source_page_revision"] = ""
    row["original_content_sha256"] = "b" * 64
    register = tmp_path / "rights.csv"
    write_register(register, [row])

    report = inspect_rights_register(register)

    assert report["eligible_count"] == 1
    assert (
        report["manifest"]["eligible_records"][0]["original_content_sha256"]
        == "b" * 64
    )


def test_identity_mismatch_and_duplicate_ids_fail_closed(tmp_path: Path) -> None:
    mismatch = permitted_row()
    mismatch["original_source_host"] = "wrong.example.invalid"
    register = tmp_path / "mismatch.csv"
    write_register(register, [mismatch])
    with pytest.raises(ValueError, match="source host does not match URL"):
        inspect_rights_register(register)

    duplicate = permitted_row()
    register = tmp_path / "duplicate.csv"
    write_register(register, [duplicate, duplicate])
    with pytest.raises(ValueError, match="duplicate record_uuid"):
        inspect_rights_register(register)

    malformed_path = permitted_row()
    malformed_path["source_record_path"] = "data/../fixture.md"
    register = tmp_path / "malformed-path.csv"
    write_register(register, [malformed_path])
    with pytest.raises(ValueError, match="invalid source_record_path"):
        inspect_rights_register(register)

    noncanonical_id = permitted_row()
    noncanonical_id["record_uuid"] = "00000000000040008000000000000001"
    register = tmp_path / "noncanonical-id.csv"
    write_register(register, [noncanonical_id])
    with pytest.raises(ValueError, match="record_uuid is not canonical"):
        inspect_rights_register(register)


def test_manifest_writer_does_not_overwrite_existing_file(tmp_path: Path) -> None:
    register = tmp_path / "rights.csv"
    write_register(register, [permitted_row()])
    manifest = inspect_rights_register(register)["manifest"]
    output = tmp_path / "manifest.json"
    write_eligibility_manifest(output, manifest)
    original = output.read_text(encoding="utf-8")

    with pytest.raises(FileExistsError, match="refusing to overwrite"):
        write_eligibility_manifest(output, manifest)

    assert output.read_text(encoding="utf-8") == original
    assert json.loads(original)["manifest_sha256"] == manifest["manifest_sha256"]


def test_manifest_verification_detects_changes(tmp_path: Path) -> None:
    register = tmp_path / "rights.csv"
    write_register(register, [permitted_row()])
    manifest = inspect_rights_register(register)["manifest"]
    output = tmp_path / "manifest.json"
    write_eligibility_manifest(output, manifest)

    verify_eligibility_manifest(output, manifest)
    altered = json.loads(output.read_text(encoding="utf-8"))
    altered["eligible_records"][0]["reviewer"] = "changed"
    output.write_text(json.dumps(altered), encoding="utf-8")

    with pytest.raises(ValueError, match="differs from deterministic rebuild"):
        verify_eligibility_manifest(output, manifest)


def test_cli_writes_manifest_for_permitted_record(tmp_path: Path) -> None:
    register = tmp_path / "rights.csv"
    output = tmp_path / "manifest.json"
    write_register(register, [permitted_row()])
    script = Path("scripts/build_eligibility_manifest.py")

    completed = subprocess.run(
        [
            sys.executable,
            str(script),
            str(register),
            "--output",
            str(output),
        ],
        capture_output=True,
        check=False,
        text=True,
    )

    assert completed.returncode == 0
    assert "eligible=1 excluded=0" in completed.stdout
    assert json.loads(output.read_text(encoding="utf-8"))["eligible_records"]

    verify = subprocess.run(
        [
            sys.executable,
            str(script),
            str(register),
            "--output",
            str(output),
            "--verify-existing",
        ],
        capture_output=True,
        check=False,
        text=True,
    )
    assert verify.returncode == 0
    assert "verified deterministic rights-eligibility manifest" in verify.stdout


def test_cli_does_not_write_empty_manifest(tmp_path: Path) -> None:
    row = permitted_row()
    row["rights_decision"] = "unclear"
    register = tmp_path / "rights.csv"
    output = tmp_path / "manifest.json"
    write_register(register, [row])
    script = Path("scripts/build_eligibility_manifest.py")

    completed = subprocess.run(
        [
            sys.executable,
            str(script),
            str(register),
            "--output",
            str(output),
        ],
        capture_output=True,
        check=False,
        text=True,
    )

    assert completed.returncode == 1
    assert "no manifest written" in completed.stderr
    assert not output.exists()
