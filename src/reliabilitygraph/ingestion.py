"""Rights-gated deterministic Markdown parsing for approved source records."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from reliabilitygraph.eligibility import EligibleRecord, validate_eligible_record


@dataclass(frozen=True)
class IngestedChunk:
    chunk_id: str
    source_id: str
    source_url: str
    source_host: str
    source_record_path: str
    source_record_git_blob_sha: str
    source_page_revision: str
    original_content_sha256: str
    ingested_content_sha256: str
    license_or_terms_url: str
    attribution_requirements: str
    rights_review_status: str
    rights_decision: str
    permissions: tuple[tuple[str, str], ...]
    reviewer: str
    reviewed_at_utc: str
    evidence_notes: str
    section_path: str
    paragraph_index: int
    start_char: int
    end_char: int
    text: str


def _validate_rights_record(record: EligibleRecord, body: str) -> str:
    validate_eligible_record(record)
    if not body.strip():
        raise ValueError("source document is empty")

    content_sha256 = hashlib.sha256(body.encode("utf-8")).hexdigest()
    expected_hash = record["original_content_sha256"].lower()
    if expected_hash and content_sha256 != expected_hash:
        raise ValueError("source content does not match the rights-reviewed hash")
    return content_sha256


def _section_paragraphs(body: str) -> list[tuple[str, str]]:
    normalized = body.replace("\r\n", "\n").replace("\r", "\n")
    heading_stack: list[str] = []
    paragraphs: list[tuple[str, str]] = []
    lines: list[str] = []

    def flush() -> None:
        text = "\n".join(line.rstrip() for line in lines).strip()
        if text:
            paragraphs.append((" / ".join(heading_stack), text))
        lines.clear()

    for line in normalized.split("\n"):
        match = re.match(r"^(#{1,6})[ \t]+(.+?)\s*#*\s*$", line)
        if match:
            flush()
            level = len(match.group(1))
            heading_stack[:] = heading_stack[: level - 1]
            heading_stack.append(match.group(2).strip())
        elif line.strip():
            lines.append(line)
        else:
            flush()
    flush()
    return paragraphs


def parse_eligible_markdown(
    record: EligibleRecord,
    body: str,
    *,
    max_chars: int = 1200,
    overlap_chars: int = 120,
) -> list[IngestedChunk]:
    """Parse synthetic or rights-eligible Markdown into stable evidence chunks.

    Character offsets are local to the normalized paragraph text. Headings are
    preserved as section metadata rather than duplicated into every chunk.
    """
    if max_chars < 1:
        raise ValueError("max_chars must be positive")
    if overlap_chars < 0 or overlap_chars >= max_chars:
        raise ValueError("overlap_chars must be between zero and max_chars - 1")
    content_hash = _validate_rights_record(record, body)
    paragraphs = _section_paragraphs(body)
    if not paragraphs:
        raise ValueError("source document contains no text paragraphs")

    chunks: list[IngestedChunk] = []
    permissions: tuple[tuple[str, str], ...] = tuple(
        sorted(
            (
                ("automated_retrieval", record["permissions"]["automated_retrieval"]),
                ("local_storage", record["permissions"]["local_storage"]),
                ("processing", record["permissions"]["processing"]),
                (
                    "public_redistribution",
                    record["permissions"]["public_redistribution"],
                ),
            )
        )
    )
    for paragraph_index, (section_path, text) in enumerate(paragraphs):
        start = 0
        while start < len(text):
            end = min(start + max_chars, len(text))
            chunk_text = text[start:end]
            id_seed = "\0".join(
                (
                    record["record_uuid"],
                    record["source_page_revision"] or content_hash,
                    section_path,
                    str(paragraph_index),
                    str(start),
                    str(end),
                    chunk_text,
                )
            )
            chunk_id = hashlib.sha256(id_seed.encode("utf-8")).hexdigest()[:24]
            chunks.append(
                IngestedChunk(
                    chunk_id=chunk_id,
                    source_id=record["record_uuid"],
                    source_url=record["original_source_url"],
                    source_host=record["original_source_host"].lower(),
                    source_record_path=record["source_record_path"],
                    source_record_git_blob_sha=record["source_record_git_blob_sha"],
                    source_page_revision=record["source_page_revision"],
                    original_content_sha256=record["original_content_sha256"],
                    ingested_content_sha256=content_hash,
                    license_or_terms_url=record["license_or_terms_url"],
                    attribution_requirements=record["attribution_requirements"],
                    rights_review_status=record["rights_review_status"],
                    rights_decision=record["rights_decision"],
                    permissions=permissions,
                    reviewer=record["reviewer"],
                    reviewed_at_utc=record["reviewed_at_utc"],
                    evidence_notes=record["evidence_notes"],
                    section_path=section_path,
                    paragraph_index=paragraph_index,
                    start_char=start,
                    end_char=end,
                    text=chunk_text,
                )
            )
            if end == len(text):
                break
            start = end - overlap_chars
    return chunks
