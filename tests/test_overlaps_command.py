import subprocess
from pathlib import Path

import pytest

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.overlaps_subcommand import overlaps_subcommand
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from tests.overlap_helpers import SAME, store


def test_overlaps_prints_pairs_and_leaves_files_unchanged(tmp_path: Path) -> None:
    photo = tmp_path / "beach" / "a.jpg"
    store(photo, phash=SAME)
    store(tmp_path / "edits" / "a.jpg", phash=SAME)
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
    store(tmp_path / "beach" / "a.jpg", phash=SAME)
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
    store(tmp_path / "beach" / "a.jpg", phash=SAME)
    FingerprintCache.close_current()
    completed = subprocess.run(
        ["image-fingerprint", "overlaps"],
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0
    assert completed.stdout == "No likely duplicates across folders.\n"
