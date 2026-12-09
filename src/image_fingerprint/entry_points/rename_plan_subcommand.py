import sys
from pathlib import Path

from image_fingerprint.commands.new_uuid4 import NewUuid4
from image_fingerprint.commands.plan_renames import PlanRenames
from image_fingerprint.commands.read_groups_csv import ReadGroupsCsv
from image_fingerprint.commands.read_modified_time import ReadModifiedTime
from image_fingerprint.commands.write_rename_plan import WriteRenamePlan


def rename_plan_subcommand(*, groups_csv: str, folder: str, output: str) -> None:
    reader = ReadGroupsCsv()
    try:
        files = reader.call(path=groups_csv)
    except FileNotFoundError:
        print(f"No such file: {groups_csv}", file=sys.stderr)
        raise SystemExit(1) from None
    except ValueError:
        print(f"Not a groups CSV: {groups_csv}", file=sys.stderr)
        raise SystemExit(1) from None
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
        writer.call(rows=rows, output=output)
    except OSError:
        print(f"Can't write: {output}", file=sys.stderr)
        raise SystemExit(1) from None
    file_count = len(rows)
    group_count = len({row.group for row in rows})
    file_word = "file" if file_count == 1 else "files"
    group_word = "group" if group_count == 1 else "groups"
    print(f"{file_count} {file_word} to rename in {group_count} {group_word} -> {output}")
