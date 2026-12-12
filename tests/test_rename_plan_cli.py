import csv
import os
import subprocess
from datetime import datetime
from pathlib import Path

GUID = "6a3c314e-2ce5-425d-8899-aa5b01072e4a"


def file_bytes(folder: Path) -> dict[str, bytes]:
    recorded = {}
    for path in folder.rglob("*"):
        if path.is_file():
            recorded[path.relative_to(folder).as_posix()] = path.read_bytes()
    return recorded


def write_groups(path: Path, rows: tuple[tuple[int, str], ...]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["group", "path", "fingerprint"])
        for group, relative in rows:
            writer.writerow([group, relative, "0" * 16])


def place(folder: Path, relative: str, when: int) -> None:
    path = folder / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(relative.encode("utf-8"))
    os.utime(path, (when, when))


def run_plan(folder: Path, groups: Path, output: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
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


def test_plan_names_a_pair_and_leaves_files_untouched(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    older = 1_700_000_000
    newer = 1_700_000_100
    place(folder, "older.JPG", older)
    place(folder, "newer.JPG", newer)
    before = file_bytes(folder)
    names_before = sorted(before)
    groups = tmp_path / "groups.csv"
    write_groups(groups, ((1, "older.JPG"), (1, "newer.JPG")))
    output = tmp_path / "plan.csv"
    completed = run_plan(folder, groups, output)
    with output.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        header = reader.fieldnames
    planned = {row["old_path"]: row["new_path"] for row in rows}
    original_name = Path(planned["older.JPG"]).name
    edited_name = Path(planned["newer.JPG"]).name
    guid = original_name[:36]
    stamp = datetime.fromtimestamp(newer).strftime("%Y-%m-%d-%H-%M-%S")
    assert completed.returncode == 0
    assert completed.stderr == ""
    assert completed.stdout == f"2 files to rename in 1 group -> {output}\n"
    assert file_bytes(folder) == before
    assert sorted(file_bytes(folder)) == names_before
    assert original_name == f"{guid}-original.JPG"
    assert edited_name == f"{guid}-edited-{stamp}.JPG"
    assert header == ["old_path", "new_path", "folder"]
    assert rows[0]["folder"] == str(folder.resolve())


def test_summary_uses_singular_and_plural(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    place(folder, f"{GUID}-original.JPG", 1_700_000_000)
    place(folder, "shot.JPG", 1_700_000_050)
    place(folder, "c.JPG", 1_700_000_000)
    place(folder, "d.JPG", 1_700_000_100)
    place(folder, "e.JPG", 1_700_000_000)
    place(folder, "f.JPG", 1_700_000_100)
    place(folder, "g.JPG", 1_700_000_200)
    one_groups = tmp_path / "one-groups.csv"
    write_groups(one_groups, ((1, f"{GUID}-original.JPG"), (1, "shot.JPG")))
    one_output = tmp_path / "one.csv"
    one_run = run_plan(folder, one_groups, one_output)
    many_groups = tmp_path / "many-groups.csv"
    write_groups(
        many_groups,
        (
            (2, "c.JPG"),
            (2, "d.JPG"),
            (3, "e.JPG"),
            (3, "f.JPG"),
            (3, "g.JPG"),
        ),
    )
    many_output = tmp_path / "many.csv"
    many_run = run_plan(folder, many_groups, many_output)
    assert one_run.stdout == f"1 file to rename in 1 group -> {one_output}\n"
    assert many_run.stdout == f"5 files to rename in 2 groups -> {many_output}\n"
