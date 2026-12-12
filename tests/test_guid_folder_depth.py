from pathlib import Path

import argparse

import pytest

from image_fingerprint.commands.build_guid_folder_path import BuildGuidFolderPath
from image_fingerprint.entry_points.register_file_subcommands import per_folder_value
from image_fingerprint.queries.choose_guid_depth import ChooseGuidDepth
from image_fingerprint.queries.find_jpegs_with_guid_prefix import FindJpegsWithGuidPrefix
from image_fingerprint.queries.guid_folder_depth import GuidFolderDepth

EXAMPLE = "f1bd5a37-5273-4678-8829-1f6be7905a78"


def test_depth_is_the_smallest_that_fits_the_limit() -> None:
    command = GuidFolderDepth()
    assert command.call(total=0, per_folder=100) == 1
    assert command.call(total=1, per_folder=100) == 1
    assert command.call(total=1600, per_folder=100) == 1
    assert command.call(total=1601, per_folder=100) == 2
    assert command.call(total=25600, per_folder=100) == 2
    assert command.call(total=25601, per_folder=100) == 3
    assert command.call(total=409600, per_folder=100) == 3
    assert command.call(total=409601, per_folder=100) == 4
    assert command.call(total=16, per_folder=1) == 1
    assert command.call(total=17, per_folder=1) == 2
    assert command.call(total=256, per_folder=1) == 2
    assert command.call(total=257, per_folder=1) == 3


def test_a_bad_total_or_limit_names_the_argument() -> None:
    command = GuidFolderDepth()
    with pytest.raises(ValueError, match="per_folder must be at least 1"):
        command.call(total=1, per_folder=0)
    with pytest.raises(ValueError, match="total must be at least 0"):
        command.call(total=-1, per_folder=100)


def test_per_folder_must_be_a_whole_number_of_at_least_one() -> None:
    message = "--per-folder must be a whole number of at least 1"
    with pytest.raises(argparse.ArgumentTypeError, match=message):
        per_folder_value("abc")
    with pytest.raises(argparse.ArgumentTypeError, match=message):
        per_folder_value("0")
    assert per_folder_value("100") == 100


def test_depth_two_uses_the_first_character_then_the_first_two(tmp_path: Path) -> None:
    command = BuildGuidFolderPath()
    filename = f"{EXAMPLE}-original.jpg"
    path = command.call(root=str(tmp_path), filename=filename, depth=2)
    assert Path(path) == (tmp_path / "f" / "f1" / filename).resolve()


def test_depth_three_adds_the_third_character(tmp_path: Path) -> None:
    command = BuildGuidFolderPath()
    filename = f"{EXAMPLE}-original.jpg"
    path = command.call(root=str(tmp_path), filename=filename, depth=3)
    assert Path(path) == (tmp_path / "f" / "f1" / "f1b" / filename).resolve()


def test_sixteen_library_photos_stay_at_depth_one(tmp_path: Path) -> None:
    root = tmp_path / "root"
    _library(root, 16)
    depth = ChooseGuidDepth().call(
        per_folder=1,
        folder=str(tmp_path),
        relative_paths=(),
        photos=FindJpegsWithGuidPrefix().call(root=str(root)),
    )
    assert depth == 1


def test_seventeen_library_photos_need_depth_two(tmp_path: Path) -> None:
    root = tmp_path / "root"
    _library(root, 17)
    depth = ChooseGuidDepth().call(
        per_folder=1,
        folder=str(tmp_path),
        relative_paths=(),
        photos=FindJpegsWithGuidPrefix().call(root=str(root)),
    )
    assert depth == 2


def _library(root: Path, count: int) -> None:
    root.mkdir()
    for index in range(count):
        guid = f"{index:08x}-1111-4111-8111-111111111111"
        folder = root / guid[0]
        folder.mkdir(exist_ok=True)
        (folder / f"{guid}-original.jpg").write_bytes(b"jpeg")
