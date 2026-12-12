from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.group_subcommand import group_subcommand
from tests.image_builders import save_checkerboard, save_resized_copy

WHEN = datetime(2026, 12, 9, 17, 19, 0)
LATER = datetime(2026, 12, 9, 17, 19, 1)


def test_a_missing_path_uses_the_clock() -> None:
    command = BuildTimestampedPath()
    path = command.call(kind="groups", now=WHEN, given=None, suffix=".csv")
    assert path == "groups-2026-12-09-17-19-00.csv"


def test_two_times_give_different_names() -> None:
    command = BuildTimestampedPath()
    first = command.call(kind="groups", now=WHEN, given=None, suffix=".csv")
    second = command.call(kind="groups", now=LATER, given=None, suffix=".csv")
    assert first != second


def test_an_explicit_path_is_kept() -> None:
    command = BuildTimestampedPath()
    given = "custom/out.csv"
    assert command.call(kind="plan", now=WHEN, given=given, suffix=".csv") == given


def test_group_writes_the_timestamped_name_in_the_working_directory(
    tmp_path: Path,
    monkeypatch,
    capsys,
) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    checker = save_checkerboard(folder / "checker.jpg", size=32)
    save_resized_copy(checker, folder / "copy.jpg", size=16)
    monkeypatch.chdir(tmp_path)
    group_subcommand(
        folders=(str(folder),),
        output=None,
        threshold=DEFAULT_THRESHOLD,
        now=WHEN,
    )
    written = tmp_path / "groups-2026-12-09-17-19-00.csv"
    assert written.is_file()
    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out.endswith(" -> groups-2026-12-09-17-19-00.csv\n")
