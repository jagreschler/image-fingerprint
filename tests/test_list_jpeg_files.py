from pathlib import Path

import pytest

from image_fingerprint.commands.list_jpeg_files import ListJpegFiles
from tests.image_builders import save_checkerboard


def test_lists_jpeg_files_recursively_in_sorted_order(tmp_path: Path) -> None:
    save_checkerboard(tmp_path / "b.JPG")
    save_checkerboard(tmp_path / "a.jpeg")
    nested = tmp_path / "nested"
    nested.mkdir()
    save_checkerboard(nested / "c.Jpg")
    (tmp_path / "notes.txt").write_text("hello", encoding="utf-8")
    save_checkerboard(tmp_path / "picture.png")
    command = ListJpegFiles()
    paths = command.call(folder=str(tmp_path))
    assert paths == ("a.jpeg", "b.JPG", "nested/c.Jpg")


def test_missing_folder_raises(tmp_path: Path) -> None:
    missing = tmp_path / "missing"
    command = ListJpegFiles()
    with pytest.raises(FileNotFoundError):
        command.call(folder=str(missing))
