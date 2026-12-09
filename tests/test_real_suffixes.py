from pathlib import Path

from image_fingerprint.value_objects.grouped_file import GroupedFile
from tests.plan_rename_helpers import GUID, NEWER, OLDER, OTHER, place, plan

PAIR = "0011fa67-3708-401d-89bd-d29fd606cb0a"


def test_orig_and_edit_suffixes_reuse_the_guid(tmp_path: Path) -> None:
    original = f"{PAIR}-orig.jpg"
    edited = f"{PAIR}-edit-px.jpg"
    place(tmp_path, original, edited)
    files = (
        GroupedFile(group=1, path=original),
        GroupedFile(group=1, path=edited),
    )
    rows, guids = plan(
        tmp_path,
        files,
        guids=(OTHER,),
        times={original: NEWER, edited: OLDER},
    )
    planned = {row.old_path: row.new_path for row in rows}
    assert guids.calls == 0
    assert PAIR in planned[original]
    assert PAIR in planned[edited]
    assert OTHER not in planned[original]
    assert OTHER not in planned[edited]


def test_orig_is_the_original_even_when_the_edit_is_older(tmp_path: Path) -> None:
    original = f"{GUID}-orig.JPG"
    edited = f"{GUID}-edit-px.JPG"
    place(tmp_path, original, edited)
    files = (
        GroupedFile(group=1, path=original),
        GroupedFile(group=1, path=edited),
    )
    rows, _guids = plan(
        tmp_path,
        files,
        times={original: NEWER, edited: OLDER},
    )
    planned = {row.old_path: row.new_path for row in rows}
    assert planned[original] == f"{GUID}-original.JPG"
    assert planned[edited] == f"{GUID}-edited-2020-01-02-03-04-05.JPG"


def test_real_suffixes_normalize_and_exact_names_stay(tmp_path: Path) -> None:
    original = f"{GUID}-ORIG.jpg"
    edit = f"{GUID}-edit-px.jpg"
    numbered = f"{GUID}-edit-px-01.jpg"
    bare = f"{GUID}.JPEG"
    kept = f"{GUID}-edited-2019-05-06-07-08-09.jpg"
    place(tmp_path, original, edit, numbered, bare, kept)
    files = tuple(
        GroupedFile(group=1, path=name)
        for name in (original, edit, numbered, bare, kept)
    )
    rows, _guids = plan(
        tmp_path,
        files,
        times={
            original: NEWER,
            edit: OLDER,
            numbered: OLDER,
            bare: NEWER,
            kept: OLDER,
        },
    )
    planned = {row.old_path: row.new_path for row in rows}
    assert kept not in planned
    assert planned[original] == f"{GUID}-original.jpg"
    assert planned[numbered] == f"{GUID}-edited-2020-01-02-03-04-05.jpg"
    assert planned[edit] == f"{GUID}-edited-2020-01-02-03-04-05-2.jpg"
    assert planned[bare] == f"{GUID}-edited-2021-06-07-08-09-10.JPEG"
