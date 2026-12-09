import sys
from pathlib import Path

from image_fingerprint.commands.new_uuid4 import NewUuid4
from image_fingerprint.commands.plan_renames import PlanRenames
from image_fingerprint.commands.read_csv_folder import ReadCsvFolder
from image_fingerprint.commands.read_groups_csv import ReadGroupsCsv
from image_fingerprint.commands.read_modified_time import ReadModifiedTime
from image_fingerprint.commands.write_rename_plan import WriteRenamePlan


def rename_plan_subcommand(
    *,
    groups_csv: str,
    output: str,
    folder: str | None = None,
) -> None:
    reader = ReadGroupsCsv()
    try:
        files = reader.call(path=groups_csv)
    except FileNotFoundError:
        print(f"No such file: {groups_csv}", file=sys.stderr)
        raise SystemExit(1) from None
    except ValueError:
        print(f"Not a groups CSV: {groups_csv}", file=sys.stderr)
        raise SystemExit(1) from None
    folder = _chosen_folder(given=folder, csv_path=groups_csv)
    if not Path(folder).is_dir():
        print(f"No such folder: {folder}", file=sys.stderr)
        raise SystemExit(1) from None
    planner = PlanRenames()
    rows = planner.call(
        folder=folder,
        files=files,
        new_guid=NewUuid4(),
        modified_time=ReadModifiedTime(),
    )
    writer = WriteRenamePlan()
    try:
        writer.call(rows=rows, output=output, folder=folder)
    except OSError:
        print(f"Can't write: {output}", file=sys.stderr)
        raise SystemExit(1) from None
    file_count = len(rows)
    group_count = len({row.group for row in rows})
    file_word = "file" if file_count == 1 else "files"
    group_word = "group" if group_count == 1 else "groups"
    print(f"{file_count} {file_word} to rename in {group_count} {group_word} -> {output}")


def _chosen_folder(*, given: str | None, csv_path: str) -> str:
    if given:
        return given
    reader = ReadCsvFolder()
    stored = reader.call(path=csv_path)
    if not stored:
        print(f"No folder in {csv_path}. Pass --folder.", file=sys.stderr)
        raise SystemExit(1) from None
    return stored
