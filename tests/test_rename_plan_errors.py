import csv
import subprocess
from pathlib import Path

import pytest

from tests.cli_assertions import assert_one_line_cli_error


def write_groups(path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["group", "path", "fingerprint"])
        writer.writerow([1, "a.JPG", "0" * 16])
        writer.writerow([1, "b.JPG", "0" * 16])


def test_missing_groups_csv_exits_with_an_error(tmp_path: Path) -> None:
    missing = tmp_path / "groups.csv"
    folder = tmp_path / "photos"
    folder.mkdir()
    output = tmp_path / "plan.csv"
    completed = subprocess.run(
        [
            "image-fingerprint",
            "rename-plan",
            str(missing),
            "--folder",
            str(folder),
            "--output",
            str(output),
        ],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, missing, "file")


def test_missing_folder_exits_with_an_error(tmp_path: Path) -> None:
    groups = tmp_path / "groups.csv"
    write_groups(groups)
    missing = tmp_path / "photos"
    output = tmp_path / "plan.csv"
    completed = subprocess.run(
        [
            "image-fingerprint",
            "rename-plan",
            str(groups),
            "--folder",
            str(missing),
            "--output",
            str(output),
        ],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, missing, "folder")


def test_unwritable_output_exits_with_an_error(tmp_path: Path) -> None:
    groups = tmp_path / "groups.csv"
    write_groups(groups)
    folder = tmp_path / "photos"
    folder.mkdir()
    (folder / "a.JPG").write_bytes(b"a")
    (folder / "b.JPG").write_bytes(b"b")
    output = tmp_path / "missing" / "plan.csv"
    completed = subprocess.run(
        [
            "image-fingerprint",
            "rename-plan",
            str(groups),
            "--folder",
            str(folder),
            "--output",
            str(output),
        ],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, output, "write")


@pytest.mark.parametrize(
    "contents",
    [
        "name,file\n1,a.JPG\n",
        "group,path\nnope,a.JPG\n",
    ],
)
def test_bad_groups_csv_exits_with_an_error(tmp_path: Path, contents: str) -> None:
    groups = tmp_path / "groups.csv"
    groups.write_text(contents, encoding="utf-8")
    folder = tmp_path / "photos"
    folder.mkdir()
    output = tmp_path / "plan.csv"
    completed = subprocess.run(
        [
            "image-fingerprint",
            "rename-plan",
            str(groups),
            "--folder",
            str(folder),
            "--output",
            str(output),
        ],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, groups, "csv")
