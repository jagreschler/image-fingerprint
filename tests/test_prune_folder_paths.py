from pathlib import Path

import pytest

from image_fingerprint.commands.prune_folder import PruneFolder
from image_fingerprint.entry_points.prune_subcommand import prune_subcommand
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from tests.prune_helpers import saved_paths
from tests.prune_helpers import store


def test_a_missing_folder_is_refused(
    tmp_path: Path,
    fingerprint_cache: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    photo = tmp_path / "memes" / "a.jpg"
    store(photo)
    FingerprintCache.close_current()
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as raised:
        prune_subcommand(path="./memes")
    captured = capsys.readouterr()
    resolved = str((tmp_path / "memes").resolve())
    assert raised.value.code == 1
    assert captured.out == ""
    assert captured.err == f"Folder not found: {resolved}. Nothing pruned.\n"
    remaining = saved_paths(fingerprint_cache)
    assert str(photo.resolve()) in remaining


def test_a_relative_path_and_a_home_path_resolve(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    folder = tmp_path / "memes"
    folder.mkdir()
    store(folder / "a.jpg")
    monkeypatch.chdir(tmp_path)
    relative = PruneFolder().call(path="./memes")
    assert relative.count == 1
    assert relative.folder == str(folder.resolve())
    home = tmp_path / "home"
    target = home / "x"
    target.mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    store(target / "a.jpg")
    expanded = PruneFolder().call(path="~/x")
    assert expanded.count == 1
    assert expanded.folder == str(target.resolve())


def test_a_broken_cache_exits(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "memes"
    folder.mkdir()
    blocker = tmp_path / "not-a-directory"
    blocker.write_text("file")
    monkeypatch.setenv("IMAGE_FINGERPRINT_CACHE", str(blocker / "fingerprints.sqlite"))
    with pytest.raises(SystemExit) as raised:
        prune_subcommand(path=str(folder))
    captured = capsys.readouterr()
    assert raised.value.code == 1
    assert captured.out == ""
    assert captured.err == "Can't update the fingerprint cache.\n"
