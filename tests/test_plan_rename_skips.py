import os
from datetime import datetime
from pathlib import Path

import pytest

from image_fingerprint.commands.new_uuid4 import NewUuid4
from image_fingerprint.commands.read_filename_guid import ReadFilenameGuid
from image_fingerprint.commands.read_modified_time import ReadModifiedTime
from image_fingerprint.value_objects.grouped_file import GroupedFile
from tests.plan_rename_helpers import GUID, NEWER, OLDER, OTHER, place, plan


def test_a_single_photo_is_not_planned(tmp_path: Path) -> None:
    place(tmp_path, "only.JPG")
    files = (GroupedFile(group=1, path="only.JPG"),)
    rows, guids = plan(tmp_path, files, guids=(GUID,), times={"only.JPG": OLDER})
    assert rows == ()
    assert guids.calls == 0


def test_two_guids_skip_that_group_and_keep_the_other(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    place(tmp_path, f"{GUID}-original.jpg", f"{OTHER}.jpg", "a.jpg", "b.jpg")
    files = (
        GroupedFile(group=4, path=f"{GUID}-original.jpg"),
        GroupedFile(group=4, path=f"{OTHER}.jpg"),
        GroupedFile(group=1, path="a.jpg"),
        GroupedFile(group=1, path="b.jpg"),
    )
    rows, _guids = plan(
        tmp_path,
        files,
        guids=(OTHER,),
        times={
            f"{GUID}-original.jpg": OLDER,
            f"{OTHER}.jpg": NEWER,
            "a.jpg": OLDER,
            "b.jpg": NEWER,
        },
    )
    warning = capsys.readouterr().err.strip()
    assert [row.group for row in rows] == [1, 1]
    assert "\n" not in warning
    assert "4" in warning


def test_a_name_already_on_disk_skips_the_group(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    place(tmp_path, "a.JPG", "b.JPG", f"{GUID}-original.JPG")
    files = (
        GroupedFile(group=2, path="a.JPG"),
        GroupedFile(group=2, path="b.JPG"),
    )
    rows, _guids = plan(
        tmp_path,
        files,
        guids=(GUID,),
        times={"a.JPG": OLDER, "b.JPG": NEWER},
    )
    warning = capsys.readouterr().err.strip()
    assert rows == ()
    assert "\n" not in warning
    assert "2" in warning


def test_a_planned_name_used_by_an_earlier_group_skips_the_later_one(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    place(tmp_path, "a.JPG", "b.JPG", "c.JPG", "d.JPG")
    files = (
        GroupedFile(group=1, path="a.JPG"),
        GroupedFile(group=1, path="b.JPG"),
        GroupedFile(group=2, path="c.JPG"),
        GroupedFile(group=2, path="d.JPG"),
    )
    times = {"a.JPG": OLDER, "b.JPG": NEWER, "c.JPG": OLDER, "d.JPG": NEWER}
    rows, _guids = plan(tmp_path, files, guids=(GUID, GUID), times=times)
    warning = capsys.readouterr().err.strip()
    assert {row.group for row in rows} == {1}
    assert "2" in warning


def test_new_uuid4_is_a_guid_this_planner_recognizes() -> None:
    created = NewUuid4()
    guid = created.call()
    reader = ReadFilenameGuid()
    assert reader.call(filename=f"{guid}.jpg") == guid


def test_modified_time_is_the_local_timestamp(tmp_path: Path) -> None:
    path = tmp_path / "a.JPG"
    path.write_bytes(b"abc")
    stamp = 1_700_000_000
    os.utime(path, (stamp, stamp))
    command = ReadModifiedTime()
    found = command.call(path=str(path))
    assert found == datetime.fromtimestamp(stamp)
