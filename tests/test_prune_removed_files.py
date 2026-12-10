from pathlib import Path

import pytest

from image_fingerprint.commands.prune_folder import PruneFolder
from image_fingerprint.entry_points.prune_subcommand import prune_subcommand
from tests.prune_helpers import saved_paths
from tests.prune_helpers import store


def test_a_missing_file_is_removed_and_an_existing_file_stays(
    tmp_path: Path,
    fingerprint_cache: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "memes"
    folder.mkdir()
    kept = folder / "kept.jpg"
    kept.write_bytes(b"keep")
    missing = folder / "gone.jpg"
    store(kept)
    store(missing)
    prune_subcommand(path=str(folder))
    captured = capsys.readouterr()
    resolved = str(folder.resolve())
    assert captured.out == f"Pruned 1 missing photo under {resolved}.\n"
    assert captured.err == ""
    remaining = saved_paths(fingerprint_cache)
    assert str(kept.resolve()) in remaining
    assert str(missing.resolve()) not in remaining
    assert kept.read_bytes() == b"keep"


def test_a_sibling_prefix_is_untouched(
    tmp_path: Path,
    fingerprint_cache: Path,
) -> None:
    memes = tmp_path / "memes"
    memes.mkdir()
    memes2 = tmp_path / "memes2"
    memes2.mkdir()
    gone = memes / "a.jpg"
    sibling = memes2 / "a.jpg"
    store(gone)
    store(sibling)
    pruned = PruneFolder().call(path=str(memes))
    assert pruned.count == 1
    assert pruned.folder == str(memes.resolve())
    remaining = saved_paths(fingerprint_cache)
    assert str(gone.resolve()) not in remaining
    assert str(sibling.resolve()) in remaining


def test_a_nested_missing_file_is_pruned(
    tmp_path: Path,
    fingerprint_cache: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "memes"
    kept = folder / "a.jpg"
    kept.parent.mkdir()
    kept.write_bytes(b"keep")
    nested = folder / "2019" / "funny" / "b.jpg"
    deeper = folder / "2019" / "funny" / "c.jpg"
    store(kept)
    store(nested)
    store(deeper)
    prune_subcommand(path=str(folder))
    captured = capsys.readouterr()
    resolved = str(folder.resolve())
    assert captured.out == f"Pruned 2 missing photos under {resolved}.\n"
    remaining = saved_paths(fingerprint_cache)
    assert str(kept.resolve()) in remaining
    assert str(nested.resolve()) not in remaining
    assert str(deeper.resolve()) not in remaining


def test_more_than_one_thousand_missing_rows_are_pruned(
    tmp_path: Path,
    fingerprint_cache: Path,
) -> None:
    folder = tmp_path / "memes"
    folder.mkdir()
    kept = folder / "kept.jpg"
    kept.write_bytes(b"keep")
    store(kept)
    sibling = tmp_path / "memes2" / "a.jpg"
    store(sibling)
    index = 0
    while index < 1200:
        store(folder / f"{index}.jpg")
        index += 1
    pruned = PruneFolder().call(path=str(folder))
    assert pruned.count == 1200
    remaining = saved_paths(fingerprint_cache)
    assert remaining == {str(kept.resolve()), str(sibling.resolve())}


def test_the_second_run_prunes_nothing(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "memes"
    folder.mkdir()
    store(folder / "gone.jpg")
    prune_subcommand(path=str(folder))
    prune_subcommand(path=str(folder))
    resolved = str(folder.resolve())
    captured = capsys.readouterr()
    assert captured.out == (
        f"Pruned 1 missing photo under {resolved}.\n"
        f"Nothing to prune under {resolved}.\n"
    )
