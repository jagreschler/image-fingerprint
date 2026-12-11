import csv
import subprocess
from pathlib import Path

import pytest

from image_fingerprint.queries.read_plan_depth import ReadPlanDepth


def test_a_plan_without_a_depth_column_returns_none(tmp_path: Path) -> None:
    path = _plan(tmp_path, ("old_path", "new_path", "folder"), ("a.jpg", "b.jpg", "/photos"))
    assert ReadPlanDepth().call(path=str(path)) is None


def test_the_recorded_depth_is_returned(tmp_path: Path) -> None:
    path = _plan(
        tmp_path,
        ("old_path", "new_path", "folder", "depth"),
        ("a.jpg", "b.jpg", "/photos", "2"),
    )
    assert ReadPlanDepth().call(path=str(path)) == 2


def test_a_blank_depth_returns_none(tmp_path: Path) -> None:
    path = _plan(
        tmp_path,
        ("old_path", "new_path", "folder", "depth"),
        ("a.jpg", "b.jpg", "/photos", "  "),
    )
    assert ReadPlanDepth().call(path=str(path)) is None


def test_a_depth_that_is_not_a_positive_whole_number_is_rejected(tmp_path: Path) -> None:
    command = ReadPlanDepth()
    word = _plan(
        tmp_path,
        ("old_path", "new_path", "folder", "depth"),
        ("a.jpg", "b.jpg", "/photos", "abc"),
    )
    zero = _plan(
        tmp_path / "zero.csv",
        ("old_path", "new_path", "folder", "depth"),
        ("a.jpg", "b.jpg", "/photos", "0"),
    )
    with pytest.raises(ValueError):
        command.call(path=str(word))
    with pytest.raises(ValueError):
        command.call(path=str(zero))


def test_apply_prints_not_a_rename_csv_once_for_a_bad_depth(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    plan = _plan(
        tmp_path / "plan.csv",
        ("old_path", "new_path", "folder", "depth"),
        ("shot.jpg", "shot.jpg", str(folder), "nope"),
    )
    completed = subprocess.run(
        [
            "image-fingerprint",
            "apply-renames",
            str(plan),
            "--folder",
            str(folder),
            "--move-to",
            str(tmp_path / "by-guid"),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 1
    assert completed.stdout == ""
    assert completed.stderr == f"Not a rename CSV: {plan}\n"


def _plan(path: Path, header: tuple[str, ...], row: tuple[str, ...]) -> Path:
    if path.suffix != ".csv":
        path = path / "plan.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerow(row)
    return path
