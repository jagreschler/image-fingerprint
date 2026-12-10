import sqlite3
from pathlib import Path

import pytest

from image_fingerprint.commands.forget_folder import ForgetFolder
from image_fingerprint.entry_points.forget_subcommand import forget_subcommand
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache

PHASH = "0000000000000000"


def test_a_prefix_does_not_match_a_longer_name_or_an_underscore(
    tmp_path: Path,
    fingerprint_cache: Path,
) -> None:
    memes = tmp_path / "memes" / "a.jpg"
    memes2 = tmp_path / "memes2" / "a.jpg"
    underscored = tmp_path / "a_b" / "photo.jpg"
    wildcard = tmp_path / "axb" / "photo.jpg"
    outside = tmp_path / "other" / "a.jpg"
    _store(memes)
    _store(memes2)
    _store(underscored)
    _store(wildcard)
    _store(outside)
    forgotten = ForgetFolder().call(path=str(tmp_path / "memes"))
    assert forgotten == 1
    still_there = ForgetFolder().call(path=str(tmp_path / "a_b"))
    assert still_there == 1
    remaining = _saved_paths(fingerprint_cache)
    assert str(memes.resolve()) not in remaining
    assert str(underscored.resolve()) not in remaining
    assert str(memes2.resolve()) in remaining
    assert str(wildcard.resolve()) in remaining
    assert str(outside.resolve()) in remaining


def test_a_relative_path_and_a_home_path_resolve(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    folder = tmp_path / "memes"
    _store(folder / "a.jpg")
    monkeypatch.chdir(tmp_path)
    assert ForgetFolder().call(path="./memes") == 1
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    _store(home / "x" / "a.jpg")
    assert ForgetFolder().call(path="~/x") == 1


def test_the_second_run_reports_nothing_and_keeps_the_file(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    photo = tmp_path / "memes" / "a.jpg"
    photo.parent.mkdir()
    photo.write_bytes(b"keep")
    _store(photo)
    folder = str(tmp_path / "memes")
    forget_subcommand(path=folder)
    forget_subcommand(path=folder)
    resolved = str((tmp_path / "memes").resolve())
    captured = capsys.readouterr()
    assert captured.out == (
        f"Forgot 1 photo under {resolved}.\n"
        f"Nothing cached under {resolved}.\n"
    )
    assert photo.read_bytes() == b"keep"


def test_two_photos_use_the_plural(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "memes"
    _store(folder / "a.jpg")
    _store(folder / "b.jpg")
    forget_subcommand(path=str(folder))
    captured = capsys.readouterr()
    resolved = str(folder.resolve())
    assert captured.out == f"Forgot 2 photos under {resolved}.\n"


def test_a_broken_cache_exits(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _store(tmp_path / "memes" / "a.jpg")
    cache = FingerprintCache.current()
    connection = cache._connection
    assert connection is not None
    connection.close()
    with pytest.raises(SystemExit) as raised:
        forget_subcommand(path=str(tmp_path / "memes"))
    captured = capsys.readouterr()
    assert raised.value.code == 1
    assert captured.out == ""
    assert "cache" in captured.err


def _store(path: Path) -> None:
    FingerprintCache.current().store(
        path=str(path.resolve()),
        size=1,
        mtime_ns=1,
        phash=PHASH,
    )


def _saved_paths(database: Path) -> set[str]:
    other = sqlite3.connect(str(database))
    cursor = other.execute("SELECT path FROM fingerprints")
    rows = cursor.fetchall()
    other.close()
    found = set()
    for row in rows:
        found.add(row[0])
    return found
