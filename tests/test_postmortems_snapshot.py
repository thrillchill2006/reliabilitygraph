from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import cast

import pytest

from reliabilitygraph.postmortems_snapshot import (
    UPSTREAM_COMMIT,
    UPSTREAM_REPOSITORY,
    UPSTREAM_TREE,
    SnapshotIdentity,
    SnapshotVerificationError,
    verify_pinned_snapshot,
)


def blob_sha(content: bytes) -> str:
    header = f"blob {len(content)}\0".encode("ascii")
    return hashlib.sha1(header + content).hexdigest()


class FixtureGit:
    def __init__(
        self,
        files: dict[str, bytes],
        *,
        head: str = UPSTREAM_COMMIT,
        tree: str = UPSTREAM_TREE,
    ) -> None:
        self.files = files
        self.head = head
        self.tree = tree
        self.requests: list[tuple[str, ...]] = []

    def __call__(
        self,
        repository_root: Path,
        arguments: tuple[str, ...],
        input_bytes: bytes | None = None,
    ) -> bytes:
        del repository_root
        self.requests.append(arguments)
        if arguments == ("remote", "get-url", "origin"):
            return f"{UPSTREAM_REPOSITORY}.git\n".encode("ascii")
        if arguments == ("rev-parse", "--verify", "HEAD"):
            return f"{self.head}\n".encode("ascii")
        if arguments == (
            "rev-parse",
            "--verify",
            f"{UPSTREAM_COMMIT}^{{commit}}",
        ):
            return f"{UPSTREAM_COMMIT}\n".encode("ascii")
        if arguments == ("rev-parse", "HEAD^{tree}"):
            return f"{self.tree}\n".encode("ascii")
        if arguments == ("ls-tree", "-rzl", "--full-tree", "HEAD", "--", "data/"):
            return b"".join(
                (
                    f"100644 blob {blob_sha(content)} {len(content)}\t{path}\0"
                ).encode("ascii")
                for path, content in sorted(self.files.items())
            )
        if arguments == ("cat-file", "--batch"):
            assert input_bytes is not None
            result = bytearray()
            shas = input_bytes.decode("ascii").splitlines()
            by_sha = {blob_sha(content): content for content in self.files.values()}
            for sha in shas:
                content = by_sha[sha]
                result.extend(f"{sha} blob {len(content)}\n".encode("ascii"))
                result.extend(content)
                result.extend(b"\n")
            return bytes(result)
        raise AssertionError(f"unexpected fake Git command: {arguments}")


def create_checkout(tmp_path: Path) -> tuple[Path, dict[str, bytes], FixtureGit]:
    root = tmp_path / "postmortems"
    data = root / "data"
    data.mkdir(parents=True)
    files = {
        f"data/{index:03d}.md": f"record {index}\n".encode()
        for index in range(242)
    }
    for relative, content in files.items():
        path = root / Path(relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    report = {
        "source_snapshot": {
            "repository": UPSTREAM_REPOSITORY,
            "commit_sha": UPSTREAM_COMMIT,
            "tree_sha": UPSTREAM_TREE,
            "files": [
                {
                    "path": relative,
                    "blob_sha": blob_sha(content),
                    "bytes": len(content),
                }
                for relative, content in sorted(files.items())
            ],
        }
    }
    report_path = root / "reports" / "postmortems-audit-b784a45.json"
    report_path.parent.mkdir()
    report_path.write_text(json.dumps(report), encoding="utf-8")
    return root, files, FixtureGit(files)


def verify_fixture(root: Path, git_runner: FixtureGit) -> SnapshotIdentity:
    return verify_pinned_snapshot(
        root,
        inventory_path=root / "reports" / "postmortems-audit-b784a45.json",
        git_runner=git_runner,
    )


def test_verifies_pinned_commit_tree_and_all_inventory_blobs(
    tmp_path: Path,
) -> None:
    root, _, git = create_checkout(tmp_path)

    identity = verify_fixture(root, git)

    assert identity.commit_sha == UPSTREAM_COMMIT
    assert identity.tree_sha == UPSTREAM_TREE
    assert identity.markdown_records == 242
    assert identity.verified_record_blobs is not None
    assert len(identity.verified_record_blobs) == 242


def test_rejects_mismatched_head_commit_before_enumerating_data(
    tmp_path: Path,
) -> None:
    root, _, git = create_checkout(tmp_path)
    git.head = "0" * 40

    with pytest.raises(SnapshotVerificationError, match="checkout HEAD mismatch"):
        verify_fixture(root, git)

    assert not any(command[0] in {"ls-tree", "cat-file"} for command in git.requests)


def test_rejects_mismatched_git_tree_sha(tmp_path: Path) -> None:
    root, _, git = create_checkout(tmp_path)
    git.tree = "0" * 40

    with pytest.raises(SnapshotVerificationError, match="checkout tree mismatch"):
        verify_fixture(root, git)


def test_rejects_inventory_blob_sha_mismatch(tmp_path: Path) -> None:
    root, _, git = create_checkout(tmp_path)
    report_path = root / "reports" / "postmortems-audit-b784a45.json"
    report = cast(
        dict[str, object],
        json.loads(report_path.read_text(encoding="utf-8")),
    )
    snapshot = cast(dict[str, object], report["source_snapshot"])
    files = cast(list[dict[str, object]], snapshot["files"])
    files[0]["blob_sha"] = "0" * 40
    report_path.write_text(json.dumps(report), encoding="utf-8")

    with pytest.raises(
        SnapshotVerificationError,
        match="Git tree blob identity or size differs from inventory",
    ):
        verify_fixture(root, git)


def test_rejects_missing_inventory_blob_before_http_or_git_blob_read(
    tmp_path: Path,
) -> None:
    root, _, git = create_checkout(tmp_path)
    (root / "data" / "000.md").unlink()

    with pytest.raises(SnapshotVerificationError, match="missing inventory blob"):
        verify_fixture(root, git)

    assert not any(command[0] == "cat-file" for command in git.requests)


def test_rejects_modified_worktree_blob(tmp_path: Path) -> None:
    root, _, git = create_checkout(tmp_path)
    (root / "data" / "001.md").write_text("modified\n", encoding="utf-8")

    with pytest.raises(
        SnapshotVerificationError,
        match="content differs from inventory blob",
    ):
        verify_fixture(root, git)


def test_rejects_wrong_repository_origin(tmp_path: Path) -> None:
    root, _, git = create_checkout(tmp_path)

    def wrong_remote_runner(
        repository_root: Path,
        arguments: tuple[str, ...],
        input_bytes: bytes | None = None,
    ) -> bytes:
        if arguments == ("remote", "get-url", "origin"):
            return b"https://example.test/not-postmortems.git\n"
        return git(repository_root, arguments, input_bytes)

    with pytest.raises(
        SnapshotVerificationError,
        match="origin is not the expected upstream repository",
    ):
        verify_pinned_snapshot(
            root,
            inventory_path=root / "reports" / "postmortems-audit-b784a45.json",
            git_runner=wrong_remote_runner,
        )
