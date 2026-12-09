from datetime import datetime
from pathlib import Path

from image_fingerprint.value_objects.grouped_file import GroupedFile
from tests.plan_rename_helpers import GUID, NEWER, OLDER, OTHER, SAME, place, plan


def test_oldest_file_is_the_original_and_extension_case_stays(tmp_path: Path) -> None:
    place(tmp_path, "trip/newer.JPG", "trip/older.jpeg")
    files = (
        GroupedFile(group=1, path="trip/newer.JPG"),
        GroupedFile(group=1, path="trip/older.jpeg"),
    )
    rows, _guids = plan(
        tmp_path,
        files,
        guids=(GUID,),
        times={"trip/older.jpeg": OLDER, "trip/newer.JPG": NEWER},
    )
    planned = {row.old_path: row.new_path for row in rows}
    assert planned["trip/older.jpeg"] == f"trip/{GUID}-original.jpeg"
    assert planned["trip/newer.JPG"] == (
        f"trip/{GUID}-edited-2021-06-07-08-09-10.JPG"
    )


def test_an_existing_original_stays_the_original_even_if_newer(tmp_path: Path) -> None:
    place(tmp_path, "shot.JPG", "keep-original.JPG")
    files = (
        GroupedFile(group=1, path="shot.JPG"),
        GroupedFile(group=1, path="keep-original.JPG"),
    )
    rows, _guids = plan(
        tmp_path,
        files,
        guids=(GUID,),
        times={"shot.JPG": OLDER, "keep-original.JPG": NEWER},
    )
    planned = {row.old_path: row.new_path for row in rows}
    assert planned["keep-original.JPG"] == f"{GUID}-original.JPG"
    assert planned["shot.JPG"] == f"{GUID}-edited-2020-01-02-03-04-05.JPG"


def test_same_second_edits_move_forward_one_second(tmp_path: Path) -> None:
    place(tmp_path, "a.JPG", "b.JPG", "c.JPG", "d.JPG")
    files = tuple(
        GroupedFile(group=1, path=name) for name in ("d.JPG", "b.JPG", "c.JPG", "a.JPG")
    )
    times = {name: SAME for name in ("a.JPG", "b.JPG", "c.JPG", "d.JPG")}
    rows, _guids = plan(tmp_path, files, guids=(GUID,), times=times)
    planned = {row.old_path: row.new_path for row in rows}
    assert planned["a.JPG"] == f"{GUID}-original.JPG"
    assert planned["b.JPG"] == f"{GUID}-edited-2020-01-02-03-04-05.JPG"
    assert planned["c.JPG"] == f"{GUID}-edited-2020-01-02-03-04-06.JPG"
    assert planned["d.JPG"] == f"{GUID}-edited-2020-01-02-03-04-07.JPG"


def test_edits_one_second_apart_keep_three_unique_names(tmp_path: Path) -> None:
    place(tmp_path, "original.JPG", "a.JPG", "b.JPG", "c.JPG")
    at_four = datetime(2020, 1, 2, 3, 4, 4)
    at_five = datetime(2020, 1, 2, 3, 4, 5)
    files = tuple(
        GroupedFile(group=1, path=name)
        for name in ("original.JPG", "a.JPG", "b.JPG", "c.JPG")
    )
    rows, _guids = plan(
        tmp_path,
        files,
        guids=(GUID,),
        times={
            "original.JPG": datetime(2019, 1, 1),
            "a.JPG": at_four,
            "b.JPG": at_four,
            "c.JPG": at_five,
        },
    )
    planned = {row.old_path: row.new_path for row in rows}
    assert len(rows) == 4
    assert planned["original.JPG"] == f"{GUID}-original.JPG"
    assert {
        planned["a.JPG"],
        planned["b.JPG"],
        planned["c.JPG"],
    } == {
        f"{GUID}-edited-2020-01-02-03-04-04.JPG",
        f"{GUID}-edited-2020-01-02-03-04-05.JPG",
        f"{GUID}-edited-2020-01-02-03-04-06.JPG",
    }


def test_an_existing_guid_is_reused(tmp_path: Path) -> None:
    place(tmp_path, f"{GUID}.JPG", "shot.JPG")
    files = (
        GroupedFile(group=1, path=f"{GUID}.JPG"),
        GroupedFile(group=1, path="shot.JPG"),
    )
    rows, guids = plan(
        tmp_path,
        files,
        guids=(OTHER,),
        times={f"{GUID}.JPG": NEWER, "shot.JPG": OLDER},
    )
    planned = {row.old_path: row.new_path for row in rows}
    assert guids.calls == 0
    assert planned["shot.JPG"] == f"{GUID}-original.JPG"
    assert GUID in planned[f"{GUID}.JPG"]
    assert OTHER not in planned[f"{GUID}.JPG"]


def test_sorted_original_and_edit_stay_and_the_new_file_is_an_edit(
    tmp_path: Path,
) -> None:
    original = f"{GUID}-original.JPG"
    edited = f"{GUID}-edited.JPG"
    place(tmp_path, original, edited, "new.JPG")
    files = (
        GroupedFile(group=1, path=original),
        GroupedFile(group=1, path=edited),
        GroupedFile(group=1, path="new.JPG"),
    )
    rows, guids = plan(
        tmp_path,
        files,
        times={original: OLDER, edited: NEWER, "new.JPG": NEWER},
    )
    assert guids.calls == 0
    assert [row.old_path for row in rows] == ["new.JPG"]
    assert rows[0].new_path == f"{GUID}-edited-2021-06-07-08-09-10.JPG"


def test_a_file_already_named_correctly_has_no_row(tmp_path: Path) -> None:
    original = f"{GUID}-original.JPG"
    place(tmp_path, original, "shot.JPG")
    files = (
        GroupedFile(group=1, path=original),
        GroupedFile(group=1, path="shot.JPG"),
    )
    rows, guids = plan(
        tmp_path,
        files,
        times={original: NEWER, "shot.JPG": OLDER},
    )
    assert guids.calls == 0
    assert [row.old_path for row in rows] == ["shot.JPG"]
    assert rows[0].new_path == f"{GUID}-edited-2020-01-02-03-04-05.JPG"
