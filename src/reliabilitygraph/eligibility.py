"""Conservative source-rights gate for deterministic corpus manifests."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import uuid
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import TypedDict
from urllib.parse import urlsplit

PERMISSION_FIELDS = (
    "automated_retrieval_permission",
    "processing_permission",
    "local_storage_permission",
    "public_redistribution_permission",
)
REQUIRED_FIELDS = {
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
}
UNRESOLVED_VALUES = {
    "",
    "not_assessed",
    "not_assessed_yet",
    "not_captured",
    "unknown",
    "pending",
}


class PermissionSet(TypedDict):
    automated_retrieval: str
    processing: str
    local_storage: str
    public_redistribution: str


class EligibleRecord(TypedDict):
    record_uuid: str
    source_record_path: str
    source_record_git_blob_sha: str
    original_source_url: str
    original_source_host: str
    source_page_revision: str
    original_content_sha256: str
    rights_review_status: str
    rights_decision: str
    license_or_terms_url: str
    attribution_requirements: str
    permissions: PermissionSet
    reviewer: str
    reviewed_at_utc: str
    evidence_notes: str


class ExcludedRecord(TypedDict):
    record_uuid: str
    reason_codes: list[str]


class EligibilityManifest(TypedDict):
    schema_version: int
    eligibility_policy: list[str]
    eligible_records: list[EligibleRecord]
    excluded_records: list[ExcludedRecord]
    manifest_sha256: str


class EligibilityReport(TypedDict):
    manifest: EligibilityManifest
    eligible_count: int
    excluded_count: int


def _value(row: dict[str, str | None], key: str) -> str:
    value = row.get(key)
    return value.strip() if value is not None else ""


def _valid_url(value: str, *, schemes: set[str]) -> bool:
    try:
        parsed = urlsplit(value)
        return (
            parsed.scheme.lower() in schemes
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
        )
    except ValueError:
        return False


def _validate_identity(
    row: dict[str, str | None], line_number: int | None
) -> str:
    location = f"line {line_number}" if line_number is not None else "manifest record"
    record_uuid = _value(row, "record_uuid")
    try:
        parsed_uuid = uuid.UUID(record_uuid)
    except (ValueError, AttributeError) as error:
        raise ValueError(f"{location}: invalid record_uuid") from error
    if str(parsed_uuid) != record_uuid:
        raise ValueError(f"{location}: record_uuid is not canonical")

    raw_path = _value(row, "source_record_path")
    relative_path = PurePosixPath(raw_path)
    if (
        not relative_path.parts
        or relative_path.is_absolute()
        or ".." in relative_path.parts
        or "\\" in raw_path
        or relative_path.as_posix() != raw_path
    ):
        raise ValueError(f"{location}: invalid source_record_path")

    blob_sha = _value(row, "source_record_git_blob_sha")
    if re.fullmatch(r"[0-9a-f]{40}", blob_sha) is None:
        raise ValueError(f"{location}: invalid source record blob SHA")

    source_url = _value(row, "original_source_url")
    if not _valid_url(source_url, schemes={"http", "https"}):
        raise ValueError(f"{location}: invalid original_source_url")
    parsed_url = urlsplit(source_url)
    host = _value(row, "original_source_host").lower()
    if not host or host != (parsed_url.hostname or "").lower():
        raise ValueError(f"{location}: source host does not match URL")
    return record_uuid


def _exclusion_reasons(row: dict[str, str | None]) -> list[str]:
    reasons: list[str] = []
    revision = _value(row, "source_page_revision").lower()
    content_hash = _value(row, "original_content_sha256").lower()
    if revision in UNRESOLVED_VALUES and content_hash in UNRESOLVED_VALUES:
        reasons.append("source_version_not_pinned")
    if content_hash not in UNRESOLVED_VALUES and re.fullmatch(
        r"[0-9a-f]{64}", content_hash
    ) is None:
        reasons.append("source_content_hash_invalid")
    if _value(row, "rights_review_status").lower() != "reviewed":
        reasons.append("source_level_review_not_complete")
    if _value(row, "rights_decision").lower() != "permitted":
        reasons.append("source_rights_not_permitted")

    reason_names = {
        "automated_retrieval_permission": "automated_retrieval",
        "processing_permission": "processing",
        "local_storage_permission": "local_storage",
        "public_redistribution_permission": "public_redistribution",
    }
    for field, name in reason_names.items():
        if _value(row, field).lower() != "permitted":
            reasons.append(f"{name}_not_permitted")

    terms_url = _value(row, "license_or_terms_url")
    if not _valid_url(terms_url, schemes={"https"}):
        reasons.append("applicable_terms_evidence_missing")
    if _value(row, "attribution_requirements").lower() in UNRESOLVED_VALUES:
        reasons.append("attribution_requirements_unresolved")
    if _value(row, "reviewer").lower() in UNRESOLVED_VALUES:
        reasons.append("reviewer_missing")

    reviewed_at = _value(row, "reviewed_at_utc")
    try:
        parsed_date = datetime.fromisoformat(reviewed_at.replace("Z", "+00:00"))
        offset = parsed_date.utcoffset()
        if offset is None:
            reasons.append("review_timestamp_missing_timezone")
        elif offset.total_seconds() != 0:
            reasons.append("review_timestamp_not_utc")
    except ValueError:
        reasons.append("review_timestamp_invalid")

    notes = _value(row, "notes").lower()
    if notes in UNRESOLVED_VALUES or "no content or rights review is implied" in notes:
        reasons.append("page_specific_evidence_notes_missing")
    return reasons


def validate_eligible_record(record: EligibleRecord) -> None:
    """Revalidate a manifest record before downstream parsing or storage."""
    permission_names = {
        "automated_retrieval": "automated_retrieval_permission",
        "processing": "processing_permission",
        "local_storage": "local_storage_permission",
        "public_redistribution": "public_redistribution_permission",
    }
    permissions = record["permissions"]
    row: dict[str, str | None] = {
        "record_uuid": record["record_uuid"],
        "source_record_path": record["source_record_path"],
        "source_record_git_blob_sha": record["source_record_git_blob_sha"],
        "original_source_url": record["original_source_url"],
        "original_source_host": record["original_source_host"],
        "source_page_revision": record["source_page_revision"],
        "original_content_sha256": record["original_content_sha256"],
        "rights_review_status": record["rights_review_status"],
        "license_or_terms_url": record["license_or_terms_url"],
        "attribution_requirements": record["attribution_requirements"],
        "rights_decision": record["rights_decision"],
        "reviewer": record["reviewer"],
        "reviewed_at_utc": record["reviewed_at_utc"],
        "notes": record["evidence_notes"],
    }
    for permission_name, field_name in permission_names.items():
        row[field_name] = permissions.get(permission_name)

    _validate_identity(row, None)
    reasons = _exclusion_reasons(row)
    if set(permissions) != set(permission_names):
        reasons.append("permission_dimensions_incomplete")
    if reasons:
        raise ValueError(f"record is not eligible: {', '.join(sorted(reasons))}")


def inspect_rights_register(csv_path: Path) -> EligibilityReport:
    """Validate identities and build a deterministic, rights-filtered manifest."""
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = set(reader.fieldnames or [])
        missing = sorted(REQUIRED_FIELDS - fields)
        if missing:
            raise ValueError(f"rights register missing required columns: {missing}")

        eligible: list[EligibleRecord] = []
        excluded: list[ExcludedRecord] = []
        seen_ids: set[str] = set()
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"line {line_number}: excess CSV fields")
            record_uuid = _validate_identity(row, line_number)
            if record_uuid in seen_ids:
                raise ValueError(f"line {line_number}: duplicate record_uuid")
            seen_ids.add(record_uuid)

            reasons = _exclusion_reasons(row)
            if reasons:
                excluded.append(
                    {"record_uuid": record_uuid, "reason_codes": sorted(reasons)}
                )
                continue

            eligible.append(
                {
                    "record_uuid": record_uuid,
                    "source_record_path": _value(row, "source_record_path"),
                    "source_record_git_blob_sha": _value(
                        row, "source_record_git_blob_sha"
                    ),
                    "original_source_url": _value(row, "original_source_url"),
                    "original_source_host": _value(
                        row, "original_source_host"
                    ).lower(),
                    "source_page_revision": _value(row, "source_page_revision"),
                    "original_content_sha256": _value(
                        row, "original_content_sha256"
                    ).lower(),
                    "rights_review_status": _value(
                        row, "rights_review_status"
                    ).lower(),
                    "rights_decision": _value(row, "rights_decision").lower(),
                    "license_or_terms_url": _value(row, "license_or_terms_url"),
                    "attribution_requirements": _value(
                        row, "attribution_requirements"
                    ),
                    "permissions": {
                        "automated_retrieval": "permitted",
                        "processing": "permitted",
                        "local_storage": "permitted",
                        "public_redistribution": "permitted",
                    },
                    "reviewer": _value(row, "reviewer"),
                    "reviewed_at_utc": _value(row, "reviewed_at_utc"),
                    "evidence_notes": _value(row, "notes"),
                }
            )

    eligible.sort(key=lambda item: item["record_uuid"])
    excluded.sort(key=lambda item: item["record_uuid"])
    policy = [
        "rights_review_status must be reviewed",
        "rights_decision must be permitted",
        "all four independent permission fields must be permitted",
        "source version must be pinned by page revision or valid SHA-256",
        "terms URL, attribution requirements, reviewer, timezone-aware review "
        "timestamp, and page-specific evidence notes are required",
    ]
    payload: dict[str, object] = {
        "schema_version": 1,
        "eligibility_policy": policy,
        "eligible_records": eligible,
        "excluded_records": excluded,
    }
    digest = hashlib.sha256(
        json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        ).encode("utf-8")
    ).hexdigest()
    manifest: EligibilityManifest = {
        "schema_version": 1,
        "eligibility_policy": policy,
        "eligible_records": eligible,
        "excluded_records": excluded,
        "manifest_sha256": digest,
    }
    return {
        "manifest": manifest,
        "eligible_count": len(eligible),
        "excluded_count": len(excluded),
    }


def write_eligibility_manifest(path: Path, manifest: EligibilityManifest) -> None:
    """Write once; never replace an existing frozen manifest."""
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"refusing to overwrite existing manifest: {path}")
    if not path.parent.is_dir():
        raise FileNotFoundError(
            f"manifest output directory does not exist: {path.parent}"
        )
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(
            json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
        )


def verify_eligibility_manifest(
    path: Path, expected: EligibilityManifest
) -> None:
    """Verify an existing manifest exactly matches a fresh deterministic build."""
    try:
        actual = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot read eligibility manifest: {path}") from error
    if actual != expected:
        raise ValueError("eligibility manifest differs from deterministic rebuild")
