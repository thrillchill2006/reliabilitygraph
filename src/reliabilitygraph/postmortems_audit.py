"""Read-only inventory and duplicate analysis for a local Postmortems.app checkout.

Example:
    uv run python -m reliabilitygraph.postmortems_audit \
        --data-dir ../postmortems/data \
        --output artifacts/postmortems-inventory.json

The source directory is never modified. The optional output file is written
only when explicitly requested.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Hashable
from dataclasses import dataclass
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path
from typing import cast
from urllib.parse import urlsplit, urlunsplit

import yaml

type FieldValue = str | list[str]

SCALAR_FIELDS = (
    "uuid",
    "url",
    "archive_url",
    "title",
    "start_time",
    "end_time",
    "company",
    "product",
    "source_published_at",
    "source_fetched_at",
    "summary",
)
LIST_FIELDS = ("categories", "keywords")
FIELD_NAMES = SCALAR_FIELDS + LIST_FIELDS
_WAYBACK_URL = re.compile(
    r"^https?://web\.archive\.org/web/\d+[a-z_]{0,4}/(https?://.+)$",
    flags=re.IGNORECASE,
)
_WORD = re.compile(r"[\w'-]+", flags=re.UNICODE)


class AuditError(ValueError):
    """Raised when an input record cannot be safely parsed."""


class _UniqueKeyLoader(yaml.SafeLoader):
    def construct_mapping(
        self,
        node: yaml.MappingNode,
        deep: bool = False,
    ) -> dict[Hashable, object]:
        mapping: dict[Hashable, object] = {}
        for key_node, value_node in node.value:
            # PyYAML has no bundled stubs; constrain constructed values immediately.
            key = cast(
                Hashable,
                self.construct_object(key_node, deep=deep),  # pyright: ignore[reportUnknownMemberType]
            )
            try:
                is_duplicate = key in mapping
            except TypeError as error:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    "found an unhashable key",
                    key_node.start_mark,
                ) from error
            if is_duplicate:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    f"found duplicate key {key!r}",
                    key_node.start_mark,
                )
            mapping[key] = cast(
                object,
                self.construct_object(value_node, deep=deep),  # pyright: ignore[reportUnknownMemberType]
            )
        return mapping


_UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _UniqueKeyLoader.construct_mapping,
)


@dataclass(frozen=True)
class CorpusRecord:
    path: str
    values: dict[str, FieldValue]
    body: str

    @property
    def uuid(self) -> str:
        value = self.values.get("uuid", "")
        return value if isinstance(value, str) else ""

    @property
    def url(self) -> str:
        value = self.values.get("url", "")
        return value if isinstance(value, str) else ""

    @property
    def title(self) -> str:
        value = self.values.get("title", "")
        return value if isinstance(value, str) else ""

    @property
    def company(self) -> str:
        value = self.values.get("company", "")
        return value if isinstance(value, str) else ""


def _parse_front_matter(path: Path, content: str) -> tuple[dict[str, FieldValue], str]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        raise AuditError(f"{path}: missing opening YAML frontmatter delimiter")

    end = next(
        (index for index in range(1, len(lines)) if lines[index].strip() == "---"),
        None,
    )
    if end is None:
        raise AuditError(f"{path}: missing closing YAML frontmatter delimiter")

    try:
        parsed: object = yaml.load(
            "\n".join(lines[1:end]),
            Loader=_UniqueKeyLoader,
        )
    except yaml.YAMLError as error:
        raise AuditError(f"{path}: invalid YAML frontmatter: {error}") from error
    if parsed is None:
        raw_values: dict[object, object] = {}
    elif isinstance(parsed, dict):
        raw_values = cast(dict[object, object], parsed)
    else:
        raise AuditError(f"{path}: YAML frontmatter must be a mapping")

    unknown_keys = [
        key for key in raw_values if not isinstance(key, str) or key not in FIELD_NAMES
    ]
    if unknown_keys:
        rendered_keys = ", ".join(sorted(repr(key) for key in unknown_keys))
        raise AuditError(f"{path}: unknown YAML frontmatter field(s): {rendered_keys}")

    values: dict[str, FieldValue] = {}
    for key in FIELD_NAMES:
        raw_value = raw_values.get(key)
        if key in LIST_FIELDS:
            if raw_value is None:
                values[key] = []
                continue
            if not isinstance(raw_value, list):
                raise AuditError(f"{path}: YAML field {key!r} must be a list or null")
            items: list[str] = []
            for item in cast(list[object], raw_value):
                if item is None:
                    continue
                if not isinstance(item, str | int | float | bool | date):
                    raise AuditError(
                        f"{path}: YAML list field {key!r} contains a non-scalar item"
                    )
                normalized = str(item).strip()
                if normalized:
                    items.append(normalized)
            values[key] = items
        elif raw_value is None:
            values[key] = ""
        elif isinstance(raw_value, str | int | float | bool | date):
            values[key] = str(raw_value).strip()
        else:
            raise AuditError(f"{path}: YAML field {key!r} must be a scalar")

    body = "\n".join(lines[end + 1 :]).strip()
    return values, body


def load_record(
    path: Path,
    root: Path,
    *,
    require_url: bool = True,
) -> CorpusRecord:
    try:
        content = path.read_bytes()
    except (OSError, UnicodeError) as error:
        raise AuditError(f"{path}: cannot read UTF-8 record: {error}") from error
    return parse_record_content(
        path.relative_to(root).as_posix(),
        content,
        require_url=require_url,
    )


def parse_record_content(
    relative_path: str,
    content: bytes,
    *,
    require_url: bool = True,
) -> CorpusRecord:
    path = Path(relative_path)
    try:
        decoded = content.decode("utf-8")
    except UnicodeError as error:
        message = f"{relative_path}: cannot read UTF-8 record: {error}"
        raise AuditError(message) from error
    values, body = _parse_front_matter(path, decoded)
    if require_url and not values.get("url"):
        raise AuditError(f"{relative_path}: missing non-empty url field")
    return CorpusRecord(
        path=path.as_posix(),
        values=values,
        body=body,
    )


def canonicalize_url(raw_url: str) -> str:
    """Mirror Postmortems.app's documented URL canonicalization."""
    value = raw_url.strip()
    if not value:
        return ""
    wayback = _WAYBACK_URL.fullmatch(value)
    if wayback:
        value = wayback.group(1)

    parsed = urlsplit(value)
    if not parsed.scheme or not parsed.netloc:
        return value.lower().rstrip("/")
    if parsed.scheme.lower() not in {"http", "https"}:
        return value.lower().rstrip("/")

    host = parsed.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    return urlunsplit(("https", host, parsed.path.rstrip("/"), parsed.query, ""))


def _normalize_text(value: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", value.casefold()))


def _record_summary(record: CorpusRecord) -> dict[str, str | int]:
    return {
        "path": record.path,
        "uuid": record.uuid,
        "company": record.company,
        "title": record.title,
        "url": record.url,
        "body_words": len(_WORD.findall(record.body)),
    }


def _groups(
    records: list[CorpusRecord],
    key_function: Callable[[CorpusRecord], str],
) -> list[dict[str, object]]:
    group_map: dict[str, list[CorpusRecord]] = defaultdict(list)
    for record in records:
        key = key_function(record)
        if key:
            group_map[str(key)].append(record)
    return [
        {
            "key": key,
            "records": [_record_summary(item) for item in group],
        }
        for key, group in sorted(group_map.items())
        if len(group) > 1
    ]


def _near_title_candidates(records: list[CorpusRecord]) -> list[dict[str, object]]:
    candidates: list[dict[str, object]] = []
    for left_index, left in enumerate(records):
        left_title = _normalize_text(left.title)
        if len(left_title) < 12:
            continue
        for right in records[left_index + 1 :]:
            right_title = _normalize_text(right.title)
            if len(right_title) < 12:
                continue
            if _normalize_text(left.company) != _normalize_text(right.company):
                continue
            similarity = SequenceMatcher(None, left_title, right_title).ratio()
            if similarity >= 0.90 and left_title != right_title:
                candidates.append(
                    {
                        "similarity": round(similarity, 4),
                        "records": [
                            _record_summary(left),
                            _record_summary(right),
                        ],
                    }
                )
    return candidates


def _word_shingles(body: str, size: int = 3) -> set[tuple[str, ...]]:
    words = [word.casefold() for word in _WORD.findall(body)]
    return {
        tuple(words[index : index + size])
        for index in range(max(0, len(words) - size + 1))
    }


def _near_body_candidates(records: list[CorpusRecord]) -> list[dict[str, object]]:
    candidates: list[dict[str, object]] = []
    shingles = [_word_shingles(record.body) for record in records]
    word_counts = [len(_WORD.findall(record.body)) for record in records]
    for left_index, left_shingles in enumerate(shingles):
        if word_counts[left_index] < 30 or not left_shingles:
            continue
        for right_index in range(left_index + 1, len(records)):
            right_shingles = shingles[right_index]
            if word_counts[right_index] < 30 or not right_shingles:
                continue
            intersection = len(left_shingles & right_shingles)
            union = len(left_shingles | right_shingles)
            similarity = intersection / union if union else 0.0
            if similarity >= 0.90:
                candidates.append(
                    {
                        "jaccard_3gram": round(similarity, 4),
                        "records": [
                            _record_summary(records[left_index]),
                            _record_summary(records[right_index]),
                        ],
                    }
                )
    return candidates


def build_report(data_dir: Path) -> dict[str, object]:
    root = data_dir.expanduser().resolve()
    if not root.is_dir():
        raise AuditError(f"data directory does not exist: {root}")

    paths = sorted(root.glob("*.md"))
    if not paths:
        raise AuditError(f"no Markdown records found in: {root}")

    records = [load_record(path, root) for path in paths]
    total = len(records)

    field_coverage: dict[str, dict[str, int | float]] = {}
    for field in FIELD_NAMES:
        populated = sum(bool(record.values.get(field)) for record in records)
        field_coverage[field] = {
            "populated": populated,
            "missing_or_empty": total - populated,
            "coverage_percent": round(100 * populated / total, 2),
        }

    categories: Counter[str] = Counter()
    for record in records:
        value = record.values.get("categories", [])
        if isinstance(value, list):
            categories.update(value)

    normalized_companies = [
        normalized
        for record in records
        if (normalized := _normalize_text(record.company))
    ]
    companies = set(normalized_companies)
    company_counts = Counter(normalized_companies)
    domains: Counter[str] = Counter()
    for record in records:
        host = urlsplit(record.url).hostname
        domains[host.lower().removeprefix("www.") if host else "[invalid]"] += 1

    body_words = sorted(len(_WORD.findall(record.body)) for record in records)
    short_body_counts = {
        f"under_{threshold}_words": sum(count < threshold for count in body_words)
        for threshold in (25, 50, 100, 250)
    }

    def canonical_url(record: CorpusRecord) -> str:
        return canonicalize_url(record.url)

    def normalized_title(record: CorpusRecord) -> str:
        return _normalize_text(record.title)

    def normalized_body_hash(record: CorpusRecord) -> str:
        normalized = _normalize_text(record.body)
        if not normalized:
            return ""
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    return {
        "schema_version": 1,
        "scope": {
            "markdown_records": total,
            "input_modified": False,
        },
        "metadata": {
            "unique_companies": len(companies),
            "company_assignments": dict(sorted(company_counts.items())),
            "source_domains": dict(sorted(domains.items())),
            "category_assignments": dict(sorted(categories.items())),
            "field_coverage": field_coverage,
        },
        "body_lengths": {
            "words": {
                "min": body_words[0],
                "median": statistics.median(body_words),
                "max": body_words[-1],
            },
            **short_body_counts,
        },
        "duplicate_analysis": {
            "canonical_url_groups": _groups(records, canonical_url),
            "normalized_title_groups": _groups(records, normalized_title),
            "normalized_body_groups": _groups(records, normalized_body_hash),
            "near_title_candidates": _near_title_candidates(records),
            "near_body_candidates": _near_body_candidates(records),
            "near_duplicate_method": (
                "Title: SequenceMatcher ratio >= 0.90 within the same normalized "
                "company. Body: Jaccard similarity >= 0.90 over 3-word shingles; "
                "both bodies must contain at least 30 words. These are review "
                "candidates, not automatic duplicate decisions."
            ),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Inventory a local Postmortems.app data directory without modifying it."
        )
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        required=True,
        help="Path to the cloned Postmortems.app data/ directory.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional JSON output path. The input data directory is never modified.",
    )
    args = parser.parse_args(argv)

    try:
        report = build_report(args.data_dir)
    except (AuditError, OSError) as error:
        print(f"audit failed: {error}", file=sys.stderr)
        return 2

    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        output_path = args.output.expanduser().resolve()
        data_root = args.data_dir.expanduser().resolve()
        if output_path == data_root or data_root in output_path.parents:
            print(
                "audit output must be outside the source data directory",
                file=sys.stderr,
            )
            return 2
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(rendered, encoding="utf-8")
        except OSError as error:
            print(f"could not write report: {error}", file=sys.stderr)
            return 2
        print(f"wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
