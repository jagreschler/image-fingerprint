from pathlib import Path

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.queries.find_folder_overlaps import FindFolderOverlaps
from image_fingerprint.queries.rank_folder_overlaps import RankFolderOverlaps
from image_fingerprint.value_objects.folder_overlap import FolderOverlap
from tests.overlap_helpers import DISTANT, EIGHT, NINE, SAME, SIX, folder, store


def _ranked(*, threshold: int) -> tuple[FolderOverlap, ...]:
    pairs = FindFolderOverlaps().call(threshold=threshold)
    return RankFolderOverlaps().call(pairs=pairs)


def test_cross_folder_matches_are_counted_most_first(tmp_path: Path) -> None:
    store(tmp_path / "beach" / "a.jpg", phash=SAME)
    store(tmp_path / "beach" / "b.jpg", phash=DISTANT)
    store(tmp_path / "edits" / "a.jpg", phash=SAME)
    store(tmp_path / "edits" / "b.jpg", phash=DISTANT)
    store(tmp_path / "summer" / "a.jpg", phash=SAME)
    overlaps = _ranked(threshold=DEFAULT_THRESHOLD)
    assert [item.count for item in overlaps] == [2, 1, 1]
    assert overlaps[0].count == 2
    assert folder(tmp_path, "beach") in {overlaps[0].left, overlaps[0].right}
    assert folder(tmp_path, "edits") in {overlaps[0].left, overlaps[0].right}


def test_same_folder_pairs_are_ignored(tmp_path: Path) -> None:
    store(tmp_path / "beach" / "a.jpg", phash=SAME)
    store(tmp_path / "beach" / "b.jpg", phash=SAME)
    assert _ranked(threshold=DEFAULT_THRESHOLD) == ()


def test_a_missing_file_is_skipped(tmp_path: Path) -> None:
    store(tmp_path / "beach" / "a.jpg", phash=SAME)
    store(tmp_path / "edits" / "gone.jpg", phash=SAME)
    store(tmp_path / "edits" / "kept.jpg", phash=SAME)
    (tmp_path / "edits" / "gone.jpg").unlink()
    overlaps = _ranked(threshold=DEFAULT_THRESHOLD)
    assert len(overlaps) == 1
    assert overlaps[0].count == 1


def test_borderline_uses_cached_extra_hashes_only(tmp_path: Path) -> None:
    store(tmp_path / "beach" / "plain.jpg", phash=SAME)
    store(tmp_path / "edits" / "close.jpg", phash=SIX)
    store(tmp_path / "summer" / "edge.jpg", phash=EIGHT)
    store(tmp_path / "winter" / "far.jpg", phash=NINE)
    below = _ranked(threshold=DEFAULT_THRESHOLD)
    assert len(below) == 1
    assert below[0].count == 1
    store(tmp_path / "fall" / "agreed.jpg", phash=EIGHT, dhash=SAME, ahash=SAME)
    store(tmp_path / "beach" / "plain.jpg", phash=SAME, dhash=SAME, ahash=SAME)
    agreed = _ranked(threshold=DEFAULT_THRESHOLD)
    agreed_pairs = {(item.left, item.right) for item in agreed}
    fall = folder(tmp_path, "fall")
    beach = folder(tmp_path, "beach")
    assert (min(beach, fall), max(beach, fall)) in agreed_pairs
    store(tmp_path / "spring" / "rejected.jpg", phash=EIGHT, dhash=DISTANT, ahash=DISTANT)
    rejected = _ranked(threshold=DEFAULT_THRESHOLD)
    spring = folder(tmp_path, "spring")
    rejected_pairs = {(item.left, item.right) for item in rejected}
    assert (min(beach, spring), max(beach, spring)) not in rejected_pairs
