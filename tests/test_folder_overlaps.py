import subprocess
from pathlib import Path

import pytest

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.overlaps_subcommand import overlaps_subcommand
from image_fingerprint.queries.find_folder_overlaps import FindFolderOverlaps
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache

SAME = "0000000000000000"
DISTANT = "ffffffffffffffff"
SIX = "000000000000003f"
EIGHT = "ff00000000000000"
NINE = "01ff000000000000"


def test_cross_folder_matches_are_counted_most_first(tmp_path: Path) -> None:
    _store(tmp_path / "beach" / "a.jpg", phash=SAME)
    _store(tmp_path / "beach" / "b.jpg", phash=DISTANT)
    _store(tmp_path / "edits" / "a.jpg", phash=SAME)
    _store(tmp_path / "edits" / "b.jpg", phash=DISTANT)
    _store(tmp_path / "summer" / "a.jpg", phash=SAME)
    overlaps = FindFolderOverlaps().call(threshold=DEFAULT_THRESHOLD)
    assert [item.count for item in overlaps] == [2, 1, 1]
    assert overlaps[0].count == 2
    assert _folder(tmp_path, "beach") in {overlaps[0].left, overlaps[0].right}
    assert _folder(tmp_path, "edits") in {overlaps[0].left, overlaps[0].right}


def test_same_folder_pairs_are_ignored(tmp_path: Path) -> None:
    _store(tmp_path / "beach" / "a.jpg", phash=SAME)
    _store(tmp_path / "beach" / "b.jpg", phash=SAME)
    assert FindFolderOverlaps().call(threshold=DEFAULT_THRESHOLD) == ()


def test_a_missing_file_is_skipped(tmp_path: Path) -> None:
    _store(tmp_path / "beach" / "a.jpg", phash=SAME)
    _store(tmp_path / "edits" / "gone.jpg", phash=SAME)
    _store(tmp_path / "edits" / "kept.jpg", phash=SAME)
    (tmp_path / "edits" / "gone.jpg").unlink()
    overlaps = FindFolderOverlaps().call(threshold=DEFAULT_THRESHOLD)
    assert len(overlaps) == 1
    assert overlaps[0].count == 1


def test_borderline_uses_cached_extra_hashes_only(tmp_path: Path) -> None:
    _store(tmp_path / "beach" / "plain.jpg", phash=SAME)
    _store(tmp_path / "edits" / "close.jpg", phash=SIX)
    _store(tmp_path / "summer" / "edge.jpg", phash=EIGHT)
    _store(tmp_path / "winter" / "far.jpg", phash=NINE)
    below = FindFolderOverlaps().call(threshold=DEFAULT_THRESHOLD)
    assert len(below) == 1
    assert below[0].count == 1
    _store(
        tmp_path / "fall" / "agreed.jpg",
        phash=EIGHT,
        dhash=SAME,
        ahash=SAME,
    )
    _store(
        tmp_path / "beach" / "plain.jpg",
        phash=SAME,
        dhash=SAME,
        ahash=SAME,
    )
    agreed = FindFolderOverlaps().call(threshold=DEFAULT_THRESHOLD)
    agreed_pairs = {(item.left, item.right) for item in agreed}
    fall = _folder(tmp_path, "fall")
    beach = _folder(tmp_path, "beach")
    assert (min(beach, fall), max(beach, fall)) in agreed_pairs
    _store(
        tmp_path / "spring" / "rejected.jpg",
        phash=EIGHT,
        dhash=DISTANT,
        ahash=DISTANT,
    )
    rejected = FindFolderOverlaps().call(threshold=DEFAULT_THRESHOLD)
    spring = _folder(tmp_path, "spring")
    rejected_pairs = {(item.left, item.right) for item in rejected}
    assert (min(beach, spring), max(beach, spring)) not in rejected_pairs


def test_overlaps_prints_pairs_and_leaves_files_unchanged(tmp_path: Path) -> None:
    photo = tmp_path / "beach" / "a.jpg"
    _store(photo, phash=SAME)
    _store(tmp_path / "edits" / "a.jpg", phash=SAME)
    before = photo.read_bytes()
    FingerprintCache.close_current()
    completed = subprocess.run(
        ["image-fingerprint", "overlaps"],
        capture_output=True,
        text=True,
    )
    line = completed.stdout.strip()
    assert completed.returncode == 0
    assert line.startswith("1 likely duplicate: ")
    assert " <-> " in line
    assert "\n" not in line
    assert photo.read_bytes() == before


def test_a_broken_cache_is_not_reported_as_no_duplicates(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _store(tmp_path / "beach" / "a.jpg", phash=SAME)
    cache = FingerprintCache.current()
    connection = cache._connection
    assert connection is not None
    connection.close()
    with pytest.raises(SystemExit) as raised:
        overlaps_subcommand(threshold=DEFAULT_THRESHOLD)
    captured = capsys.readouterr()
    assert raised.value.code == 1
    assert captured.out == ""
    assert "No likely duplicates" not in captured.err
    assert "cache" in captured.err

def test_no_cross_folder_match_prints_a_sentence(tmp_path: Path) -> None:
    _store(tmp_path / "beach" / "a.jpg", phash=SAME)
    FingerprintCache.close_current()
    completed = subprocess.run(["image-fingerprint", "overlaps"], capture_output=True, text=True)
    assert completed.returncode == 0
    assert completed.stdout == "No likely duplicates across folders.\n"


def _store(
    path: Path,
    *,
    phash: str,
    dhash: str | None = None,
    ahash: str | None = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.is_file():
        path.write_bytes(b"photo")
    recorded = path.stat()
    FingerprintCache.current().store(
        path=str(path.resolve()),
        size=recorded.st_size,
        mtime_ns=recorded.st_mtime_ns,
        phash=phash,
        dhash=dhash,
        ahash=ahash,
    )


def _folder(root: Path, name: str) -> str:
    return str((root / name).resolve())
