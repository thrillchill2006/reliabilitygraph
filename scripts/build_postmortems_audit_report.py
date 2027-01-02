"""Build a deterministic aggregate report from a pinned Postmortems.app Git tree."""

from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import sys
from pathlib import Path, PurePosixPath
from typing import cast

from reliabilitygraph.postmortems_audit import AuditError, build_report

UPSTREAM_REPOSITORY = "https://github.com/icco/postmortems"
AUDITED_COMMIT = "b784a45d3e5df12fd868fecc6f55c19dcf143776"
EXPECTED_RECORDS = 242


def _git(source_repo: Path, *arguments: str, input_text: str | None = None) -> str:
    result = subprocess.run(
        ["git", "-C", str(source_repo), *arguments],
        capture_output=True,
        check=True,
        input=input_text,
        text=True,
        timeout=30,
    )
    return result.stdout.strip()


def _snapshot_files(source_repo: Path) -> tuple[str, str, list[dict[str, object]]]:
    remote = _git(source_repo, "remote", "get-url", "origin")
    accepted_remotes = {
        UPSTREAM_REPOSITORY,
        f"{UPSTREAM_REPOSITORY}.git",
        "git@github.com:icco/postmortems",
        "git@github.com:icco/postmortems.git",
    }
    if remote not in accepted_remotes:
        raise AuditError(f"unexpected upstream origin: {remote}")

    commit = _git(source_repo, "rev-parse", "--verify", f"{AUDITED_COMMIT}^{{commit}}")
    if commit != AUDITED_COMMIT:
        raise AuditError(f"resolved commit does not match pinned commit: {commit}")
    tree = _git(source_repo, "rev-parse", f"{commit}^{{tree}}")
    listing = subprocess.run(
        [
            "git",
            "-C",
            str(source_repo),
            "ls-tree",
            "-rzl",
            "--full-tree",
            commit,
            "--",
            "data/",
        ],
        capture_output=True,
        check=True,
        timeout=30,
    ).stdout

    entries: list[tuple[str, str, int]] = []
    for raw_entry in listing.split(b"\0"):
        if not raw_entry:
            continue
        header, raw_path = raw_entry.split(b"\t", 1)
        mode, object_type, blob_sha, size_text = header.decode("ascii").split()
        path = raw_path.decode("utf-8")
        if object_type != "blob" or not path.startswith("data/"):
            raise AuditError(f"unexpected Git tree entry under data/: {path}")
        if not path.endswith(".md"):
            raise AuditError(f"unexpected non-Markdown tracked data file: {path}")
        if mode not in {"100644", "100755"}:
            raise AuditError(f"unexpected file mode for {path}: {mode}")
        entries.append((path, blob_sha, int(size_text)))

    entries.sort()
    if len(entries) != EXPECTED_RECORDS:
        raise AuditError(
            f"expected {EXPECTED_RECORDS} Markdown blobs; found {len(entries)}"
        )

    blob_input = "".join(f"{blob_sha}\n" for _, blob_sha, _ in entries)
    blob_output = subprocess.run(
        ["git", "-C", str(source_repo), "cat-file", "--batch"],
        capture_output=True,
        check=True,
        input=blob_input.encode("ascii"),
        timeout=30,
    ).stdout

    data_root = source_repo / "data"
    expected_paths = {path for path, _, _ in entries}
    actual_paths = {
        "data/" + path.relative_to(data_root).as_posix()
        for path in data_root.rglob("*.md")
        if path.is_file()
    }
    if actual_paths != expected_paths:
        raise AuditError("working-tree Markdown paths do not match the pinned Git tree")

    cursor = 0
    files: list[dict[str, object]] = []
    for path, blob_sha, tree_size in entries:
        header_end = blob_output.index(b"\n", cursor)
        returned_sha, object_type, returned_size = (
            blob_output[cursor:header_end].decode("ascii").split()
        )
        blob_size = int(returned_size)
        if returned_sha != blob_sha or object_type != "blob" or blob_size != tree_size:
            raise AuditError(f"Git blob metadata mismatch for {path}")
        content_start = header_end + 1
        content_end = content_start + blob_size
        blob_content = blob_output[content_start:content_end]
        if blob_output[content_end : content_end + 1] != b"\n":
            raise AuditError(f"truncated Git blob content for {path}")
        worktree_path = source_repo / PurePosixPath(path)
        worktree_content = worktree_path.read_bytes().replace(b"\r\n", b"\n")
        if worktree_content != blob_content:
            raise AuditError(f"working-tree content differs from Git blob: {path}")
        files.append(
            {
                "path": path,
                "blob_sha": blob_sha,
                "bytes": blob_size,
            }
        )
        cursor = content_end + 1

    if cursor != len(blob_output):
        raise AuditError("unexpected trailing data from git cat-file")
    return commit, tree, files


def build_snapshot_report(source_repo: Path) -> dict[str, object]:
    commit, tree, source_files = _snapshot_files(source_repo)
    report = build_report(source_repo / "data")
    scope = cast(dict[str, object], report["scope"])
    if scope["markdown_records"] != EXPECTED_RECORDS:
        raise AuditError(
            "parsed Markdown record count does not match the pinned Git tree"
        )

    sizes = [cast(int, item["bytes"]) for item in source_files]
    report["source_snapshot"] = {
        "repository": UPSTREAM_REPOSITORY,
        "commit_sha": commit,
        "tree_sha": tree,
        "data_directory": "data",
        "tracked_data_files": len(source_files),
        "included_markdown_records": EXPECTED_RECORDS,
        "files": source_files,
    }
    report["file_size_bytes"] = {
        "measurement": "exact Git blob content sizes from git cat-file",
        "total": sum(sizes),
        "median": statistics.median(sizes),
        "min": min(sizes),
        "max": max(sizes),
        "under_500": sum(size < 500 for size in sizes),
        "under_1000": sum(size < 1000 for size in sizes),
    }
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Build a deterministic aggregate inventory from the pinned "
            "Postmortems.app Git snapshot."
        )
    )
    parser.add_argument("--source-repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    try:
        report = build_snapshot_report(args.source_repo.expanduser().resolve())
        output_path = args.output.expanduser().resolve()
        data_root = (args.source_repo.expanduser().resolve() / "data").resolve()
        if output_path == data_root or data_root in output_path.parents:
            raise AuditError("report output must be outside the source data directory")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    except (
        AuditError,
        OSError,
        subprocess.CalledProcessError,
        subprocess.TimeoutExpired,
        UnicodeError,
        ValueError,
    ) as error:
        print(f"report generation failed: {error}", file=sys.stderr)
        return 2

    print(f"wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
