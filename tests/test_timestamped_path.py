from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.group_subcommand import group_subcommand
from tests.image_builders import save_checkerboard, save_resized_copy

WHEN = datetime(2026, 12, 9, 17, 19, 0)
LATER = datetime(2026, 12, 9, 17, 19, 1)


def test_a_missing_path_uses_the_kind_and_the_clock() -> None:
    command = BuildTimestampedPath()
    assert command.call(kind="groups", now=WHEN, given=None) == (
        "groups-2026-12-09-17-19-00.csv"
    )
    assert command.call(kind="plan", now=WHEN, given=None) == (
        "plan-2026-12-09-17-19-00.csv"
    )
    assert command.call(kind="undo", now=WHEN, given=None) == (
        "undo-2026-12-09-17-19-00.csv"
    )


def test_a_later_time_makes_a_different_name() -> None:
    command = BuildTimestampedPath()
    first = command.call(kind="groups", now=WHEN, given=None)
    second = command.call(kind="groups", now=LATER, given=None)
    assert first == "groups-2026-12-09-17-19-00.csv"
    assert second == "groups-2026-12-09-17-19-01.csv"


def test_an_explicit_path_is_kept() -> None:
    command = BuildTimestampedPath()
    given = "custom/out.csv"
    assert command.call(kind="plan", now=WHEN, given=given) == given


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
        folder=str(folder),
        output=None,
        threshold=DEFAULT_THRESHOLD,
        now=WHEN,
    )
    written = tmp_path / "groups-2026-12-09-17-19-00.csv"
    assert written.is_file()
    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out.endswith(" -> groups-2026-12-09-17-19-00.csv\n")
