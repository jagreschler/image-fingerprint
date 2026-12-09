import subprocess
from pathlib import Path

from tests.cli_assertions import assert_one_line_cli_error
from tests.image_builders import save_checkerboard


def test_missing_folder_exits_with_an_error(tmp_path: Path) -> None:
    missing = tmp_path / "missing"
    output = tmp_path / "groups.csv"
    completed = subprocess.run(
        ["image-fingerprint", "group", str(missing), "--output", str(output)],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, missing, "folder")
    assert not output.exists()


def test_unwritable_output_exits_with_an_error(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    save_checkerboard(folder / "checker.jpg")
    output = tmp_path / "missing" / "groups.csv"
    completed = subprocess.run(
        ["image-fingerprint", "group", str(folder), "--output", str(output)],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, output, "write")
