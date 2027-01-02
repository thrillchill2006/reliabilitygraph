"""Verify the pinned Postmortems.app Git snapshot and committed blob inventory."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Protocol, cast

UPSTREAM_REPOSITORY = "https://github.com/icco/postmortems"
UPSTREAM_COMMIT = "b784a45d3e5df12fd868fecc6f55c19dcf143776"
UPSTREAM_TREE = "3f58190e75a9ef4e292be02a8cf2a0bcda46345a"
INVENTORY_REPORT = Path("reports") / "postmortems-audit-b784a45.json"
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXPECTED_RECORDS = 242
_ACCEPTED_REMOTES = {
    UPSTREAM_REPOSITORY,
    f"{UPSTREAM_REPOSITORY}.git",
    "git@github.com:icco/postmortems",
    "git@github.com:icco/postmortems.git",
}


class SnapshotVerificationError(ValueError):
    """Raised when the source checkout is not the committed pinned snapshot."""


class GitRunner(Protocol):
    def __call__(
        self,
        repository_root: Path,
        arguments: tuple[str, ...],
        input_bytes: bytes | None = None,
    ) -> bytes: ...


@dataclass(frozen=True)
class SnapshotIdentity:
    repository: str
    commit_sha: str
    tree_sha: str
    markdown_records: int
    verified_record_blobs: tuple[tuple[str, bytes], ...] | None = None


def _run_git(
    repository_root: Path,
    arguments: tuple[str, ...],
    input_bytes: bytes | None = None,
) -> bytes:
    try:
        result = subprocess.run(
            ["git", "-C", str(repository_root), *arguments],
            capture_output=True,
            check=True,
            input=input_bytes,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise SnapshotVerificationError(
            f"Git command failed ({' '.join(arguments)}): {error}"
        ) from error
    return result.stdout


def _git_text(git_runner: GitRunner, root: Path, *arguments: str) -> str:
    try:
        return git_runner(root, arguments).decode("ascii").strip()
    except UnicodeError as error:
        raise SnapshotVerificationError(
            f"Git command returned non-ASCII output ({' '.join(arguments)})"
        ) from error


def _inventory_entries(report_path: Path) -> dict[str, tuple[str, int]]:
    try:
        report: object = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise SnapshotVerificationError(
            f"cannot read committed inventory report {report_path}: {error}"
        ) from error
    if not isinstance(report, dict):
        raise SnapshotVerificationError("inventory report root must be an object")
    report_object = cast(dict[str, object], report)
    snapshot_value = report_object.get("source_snapshot")
    if not isinstance(snapshot_value, dict):
        raise SnapshotVerificationError("inventory report lacks source_snapshot")
    snapshot = cast(dict[str, object], snapshot_value)
    if snapshot.get("repository") != UPSTREAM_REPOSITORY:
        raise SnapshotVerificationError(
            "inventory repository does not match the pinned upstream"
        )
    if snapshot.get("commit_sha") != UPSTREAM_COMMIT:
        raise SnapshotVerificationError(
            "inventory commit does not match the pinned upstream commit"
        )
    if snapshot.get("tree_sha") != UPSTREAM_TREE:
        raise SnapshotVerificationError(
            "inventory tree does not match the pinned upstream tree"
        )
    files_value = snapshot.get("files")
    if not isinstance(files_value, list):
        raise SnapshotVerificationError("inventory files must be a list")
    files = cast(list[object], files_value)
    entries: dict[str, tuple[str, int]] = {}
    for raw_entry in files:
        entry = raw_entry
        if not isinstance(entry, dict):
            raise SnapshotVerificationError("inventory contains a malformed file entry")
        entry = cast(dict[str, object], entry)
        path = entry.get("path")
        blob_sha = entry.get("blob_sha")
        size = entry.get("bytes")
        pure_path = PurePosixPath(path) if isinstance(path, str) else PurePosixPath(".")
        if (
            not isinstance(path, str)
            or not path.startswith("data/")
            or not path.endswith(".md")
            or pure_path.is_absolute()
            or ".." in pure_path.parts
            or not isinstance(blob_sha, str)
            or not isinstance(size, int)
            or isinstance(size, bool)
            or size < 0
        ):
            raise SnapshotVerificationError(
                f"inventory contains an invalid file entry: {entry!r}"
            )
        if path in entries:
            raise SnapshotVerificationError(f"duplicate inventory path: {path}")
        entries[path] = (blob_sha, size)
    if len(entries) != EXPECTED_RECORDS:
        raise SnapshotVerificationError(
            f"inventory must contain {EXPECTED_RECORDS} Markdown blobs; "
            f"found {len(entries)}"
        )
    return entries


def _verify_committed_inventory_report(
    report_path: Path,
    git_runner: GitRunner,
) -> None:
    try:
        committed = git_runner(
            _PROJECT_ROOT,
            ("show", f"HEAD:{INVENTORY_REPORT.as_posix()}"),
        )
        working = report_path.read_bytes().replace(b"\r\n", b"\n")
    except (OSError, SnapshotVerificationError) as error:
        raise SnapshotVerificationError(
            "cannot verify the aggregate inventory report in the current Git HEAD"
        ) from error
    if working != committed:
        raise SnapshotVerificationError(
            "aggregate inventory report differs from its committed Git version"
        )


def _tree_entries(output: bytes) -> dict[str, tuple[str, int]]:
    entries: dict[str, tuple[str, int]] = {}
    for raw_entry in output.split(b"\0"):
        if not raw_entry:
            continue
        try:
            header, raw_path = raw_entry.split(b"\t", 1)
            mode, object_type, blob_sha, raw_size = header.decode("ascii").split()
            path = raw_path.decode("utf-8")
            size = int(raw_size)
        except (ValueError, UnicodeError) as error:
            raise SnapshotVerificationError(
                "Git tree contains a malformed data entry"
            ) from error
        if (
            object_type != "blob"
            or mode not in {"100644", "100755"}
            or not path.startswith("data/")
            or not path.endswith(".md")
        ):
            raise SnapshotVerificationError(
                f"unexpected Git tree entry under data/: {path}"
            )
        if path in entries:
            raise SnapshotVerificationError(f"duplicate Git tree path: {path}")
        entries[path] = (blob_sha, size)
    return entries


def _check_worktree_files(
    repository_root: Path,
    expected: dict[str, tuple[str, int]],
) -> None:
    data_root = repository_root / "data"
    if not data_root.is_dir():
        raise SnapshotVerificationError(
            f"source data directory is missing: {data_root}"
        )

    actual_paths: set[str] = set()
    for path in data_root.rglob("*.md"):
        if path.is_symlink():
            raise SnapshotVerificationError(
                f"source data contains a symlink instead of a tracked blob: {path}"
            )
        if path.is_file():
            actual_paths.add("data/" + path.relative_to(data_root).as_posix())
    expected_paths = set(expected)
    missing = sorted(expected_paths - actual_paths)
    extra = sorted(actual_paths - expected_paths)
    if missing:
        raise SnapshotVerificationError(
            f"source checkout is missing inventory blob: {missing[0]}"
        )
    if extra:
        raise SnapshotVerificationError(
            f"source checkout has unlisted Markdown file: {extra[0]}"
        )


def _check_blob_contents(
    repository_root: Path,
    expected: dict[str, tuple[str, int]],
    output: bytes,
) -> tuple[tuple[str, bytes], ...]:
    cursor = 0
    verified: list[tuple[str, bytes]] = []
    for path, (expected_sha, expected_size) in sorted(expected.items()):
        header_end = output.find(b"\n", cursor)
        if header_end < 0:
            raise SnapshotVerificationError(f"Git omitted inventory blob: {path}")
        try:
            returned_sha, object_type, raw_size = (
                output[cursor:header_end].decode("ascii").split()
            )
            size = int(raw_size)
        except (ValueError, UnicodeError) as error:
            raise SnapshotVerificationError(
                f"Git returned malformed blob metadata for {path}"
            ) from error
        content_start = header_end + 1
        content_end = content_start + size
        content = output[content_start:content_end]
        if (
            returned_sha != expected_sha
            or object_type != "blob"
            or size != expected_size
            or len(content) != size
            or output[content_end : content_end + 1] != b"\n"
        ):
            raise SnapshotVerificationError(
                f"Git blob identity or size mismatch for inventory path: {path}"
            )
        worktree_path = repository_root / PurePosixPath(path)
        try:
            worktree_content = worktree_path.read_bytes().replace(b"\r\n", b"\n")
        except OSError as error:
            raise SnapshotVerificationError(
                f"cannot read source inventory blob {path}: {error}"
            ) from error
        if worktree_content != content:
            raise SnapshotVerificationError(
                f"source checkout content differs from inventory blob: {path}"
            )
        verified.append((path.removeprefix("data/"), content))
        cursor = content_end + 1
    if cursor != len(output):
        raise SnapshotVerificationError("Git returned unexpected trailing blob data")
    return tuple(verified)


def verify_pinned_snapshot(
    repository_root: Path,
    *,
    inventory_path: Path | None = None,
    git_runner: GitRunner = _run_git,
) -> SnapshotIdentity:
    """Verify upstream identity, pinned Git tree, inventory blobs, and checkout."""
    root = repository_root.expanduser().resolve()
    if not root.is_dir():
        raise SnapshotVerificationError(f"source repository does not exist: {root}")

    remote = _git_text(git_runner, root, "remote", "get-url", "origin")
    if remote not in _ACCEPTED_REMOTES:
        raise SnapshotVerificationError(
            f"origin is not the expected upstream repository: {remote}"
        )
    head = _git_text(git_runner, root, "rev-parse", "--verify", "HEAD")
    if head != UPSTREAM_COMMIT:
        raise SnapshotVerificationError(
            f"checkout HEAD mismatch: expected {UPSTREAM_COMMIT}, found {head}"
        )
    resolved_commit = _git_text(
        git_runner,
        root,
        "rev-parse",
        "--verify",
        f"{UPSTREAM_COMMIT}^{{commit}}",
    )
    if resolved_commit != UPSTREAM_COMMIT:
        raise SnapshotVerificationError(
            f"pinned commit resolution mismatch: found {resolved_commit}"
        )
    tree = _git_text(git_runner, root, "rev-parse", "HEAD^{tree}")
    if tree != UPSTREAM_TREE:
        raise SnapshotVerificationError(
            f"checkout tree mismatch: expected {UPSTREAM_TREE}, found {tree}"
        )

    manifest_path = inventory_path or _PROJECT_ROOT / INVENTORY_REPORT
    if inventory_path is None:
        _verify_committed_inventory_report(manifest_path, git_runner)
    manifest = _inventory_entries(manifest_path)
    listing = git_runner(
        root,
        ("ls-tree", "-rzl", "--full-tree", "HEAD", "--", "data/"),
    )
    tree_inventory = _tree_entries(listing)
    if tree_inventory != manifest:
        missing = sorted(set(manifest) - set(tree_inventory))
        extra = sorted(set(tree_inventory) - set(manifest))
        if missing:
            raise SnapshotVerificationError(
                f"Git tree is missing inventory blob: {missing[0]}"
            )
        if extra:
            raise SnapshotVerificationError(
                f"Git tree has unlisted Markdown blob: {extra[0]}"
            )
        differing = next(
            path for path in sorted(manifest) if manifest[path] != tree_inventory[path]
        )
        raise SnapshotVerificationError(
            f"Git tree blob identity or size differs from inventory: {differing}"
        )
    if len(tree_inventory) != EXPECTED_RECORDS:
        raise SnapshotVerificationError(
            f"Git tree must contain {EXPECTED_RECORDS} Markdown blobs; "
            f"found {len(tree_inventory)}"
        )

    _check_worktree_files(root, manifest)
    blob_input = "".join(
        f"{manifest[path][0]}\n" for path in sorted(manifest)
    ).encode("ascii")
    blob_output = git_runner(root, ("cat-file", "--batch"), blob_input)
    verified_record_blobs = _check_blob_contents(root, manifest, blob_output)
    return SnapshotIdentity(
        repository=UPSTREAM_REPOSITORY,
        commit_sha=UPSTREAM_COMMIT,
        tree_sha=UPSTREAM_TREE,
        markdown_records=len(manifest),
        verified_record_blobs=verified_record_blobs,
    )
