from pathlib import Path

from image_fingerprint.value_objects.grouped_file import GroupedFile
from tests.plan_rename_helpers import NEWER, OLDER, place, plan

OLDEST = "11111111-1111-4111-8111-111111111111"
MIDDLE = "22222222-2222-4222-8222-222222222222"
NEWEST = "33333333-3333-4333-8333-333333333333"
KEPT = "0963af81-4444-4444-8444-444444444444"


def test_three_guids_collapse_to_the_oldest_and_names_stay_unique(
    tmp_path: Path,
) -> None:
    oldest = f"{OLDEST}.jpg"
    middle = f"{MIDDLE}.jpg"
    newest = f"{NEWEST}.jpg"
    place(tmp_path, oldest, middle, newest)
    files = tuple(
        GroupedFile(group=1, path=name) for name in (oldest, middle, newest)
    )
    rows, guids = plan(
        tmp_path,
        files,
        times={oldest: OLDER, middle: NEWER, newest: NEWER},
    )
    planned = {row.old_path: row.new_path for row in rows}
    stamp = "2021-06-07-08-09-10"
    assert guids.calls == 0
    assert planned[oldest] == f"{OLDEST}-original.jpg"
    assert planned[middle] == f"{OLDEST}-edited-{stamp}.jpg"
    assert planned[newest] == f"{OLDEST}-edited-2021-06-07-08-09-11.jpg"
    assert len(set(planned.values())) == 3


def test_an_existing_original_guid_wins_over_an_older_file(tmp_path: Path) -> None:
    original = f"{KEPT}-original.jpg"
    edited = f"{KEPT}-edited-2019-05-06-07-08-09.jpg"
    older = f"{OLDEST}.jpg"
    place(tmp_path, original, edited, older)
    files = (
        GroupedFile(group=1, path=original),
        GroupedFile(group=1, path=edited),
        GroupedFile(group=1, path=older),
    )
    rows, guids = plan(
        tmp_path,
        files,
        times={older: OLDER, original: NEWER, edited: NEWER},
    )
    planned = {row.old_path: row.new_path for row in rows}
    assert guids.calls == 0
    assert original not in planned
    assert edited not in planned
    assert planned[older] == f"{KEPT}-edited-2020-01-02-03-04-05.jpg"
