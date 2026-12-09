import sys
from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.new_uuid4 import NewUuid4
from image_fingerprint.commands.plan_renames import PlanRenames
from image_fingerprint.commands.read_groups_csv import ReadGroupsCsv
from image_fingerprint.commands.read_modified_time import ReadModifiedTime
from image_fingerprint.commands.write_rename_plan import WriteRenamePlan
from image_fingerprint.entry_points.chosen_folder import chosen_folder


def rename_plan_subcommand(
    *,
    groups_csv: str,
    output: str | None = None,
    folder: str | None = None,
    move_to: str | None = None,
    now: datetime | None = None,
) -> None:
    namer = BuildTimestampedPath()
    output_path = namer.call(kind="plan", given=output, now=now)
    reader = ReadGroupsCsv()
    try:
        files = reader.call(path=groups_csv)
    except FileNotFoundError:
        print(f"No such file: {groups_csv}", file=sys.stderr)
        raise SystemExit(1) from None
    except ValueError:
        print(f"Not a groups CSV: {groups_csv}", file=sys.stderr)
        raise SystemExit(1) from None
    folder = chosen_folder(given=folder, csv_path=groups_csv)
    if not Path(folder).is_dir():
        print(f"No such folder: {folder}", file=sys.stderr)
        raise SystemExit(1) from None
    planner = PlanRenames()
    rows = planner.call(
        folder=folder,
        files=files,
        new_guid=NewUuid4(),
        modified_time=ReadModifiedTime(),
        move_to=move_to,
    )
    writer = WriteRenamePlan()
    try:
        writer.call(rows=rows, output=output_path, folder=folder)
    except OSError:
        print(f"Can't write: {output_path}", file=sys.stderr)
        raise SystemExit(1) from None
    file_count = len(rows)
    group_count = len({row.group for row in rows})
    file_word = "file" if file_count == 1 else "files"
    group_word = "group" if group_count == 1 else "groups"
    print(f"{file_count} {file_word} to rename in {group_count} {group_word} -> {output_path}")
