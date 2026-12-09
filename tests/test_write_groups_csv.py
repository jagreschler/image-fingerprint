import csv
from pathlib import Path

from image_fingerprint.commands.write_groups_csv import WriteGroupsCsv
from image_fingerprint.value_objects.grouped_photo import GroupedPhoto


def test_writes_header_and_one_row_per_photo(tmp_path: Path) -> None:
    rows = (
        GroupedPhoto(group=1, path="a.jpg", fingerprint="0" * 16),
        GroupedPhoto(group=1, path="b.jpg", fingerprint="f" * 16),
    )
    output = tmp_path / "groups.csv"
    folder = tmp_path / "photos"
    command = WriteGroupsCsv()
    command.call(rows=rows, output=str(output), folder=str(folder))
    with output.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        written = list(reader)
    stored = str(folder.resolve())
    assert reader.fieldnames == ["group", "path", "fingerprint", "folder"]
    assert written == [
        {"group": "1", "path": "a.jpg", "fingerprint": "0" * 16, "folder": stored},
        {"group": "1", "path": "b.jpg", "fingerprint": "f" * 16, "folder": stored},
    ]


def test_a_comma_in_the_path_stays_one_column(tmp_path: Path) -> None:
    rows = (
        GroupedPhoto(group=1, path="trip,day.jpg", fingerprint="ab" * 8),
    )
    output = tmp_path / "groups.csv"
    command = WriteGroupsCsv()
    command.call(rows=rows, output=str(output), folder=str(tmp_path))
    with output.open(encoding="utf-8", newline="") as handle:
        written = list(csv.DictReader(handle))
    assert written[0]["path"] == "trip,day.jpg"
