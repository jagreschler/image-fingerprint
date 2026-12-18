import sys
from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.handle_empty_files import HandleEmptyFiles
from image_fingerprint.commands.new_uuid4 import NewUuid4
from image_fingerprint.commands.plan_renames import PlanRenames
from image_fingerprint.commands.plan_root_moves import PlanRootMoves
from image_fingerprint.commands.read_groups_csv import ReadGroupsCsv
from image_fingerprint.commands.read_modified_time import ReadModifiedTime
from image_fingerprint.commands.write_rename_plan import WriteRenamePlan
from image_fingerprint.entry_points.chosen_folder import chosen_folder
from image_fingerprint.queries.choose_guid_depth import ChooseGuidDepth
from image_fingerprint.queries.find_jpegs_with_guid_prefix import FindJpegsWithGuidPrefix
from image_fingerprint.queries.guid_folder_depth import DEFAULT_PER_FOLDER
from image_fingerprint.value_objects.grouped_file import GroupedFile
from image_fingerprint.value_objects.rename_plan_row import RenamePlanRow


def rename_plan_subcommand(
    *,
    groups_csv: str,
    output: str | None = None,
    folder: str | None = None,
    move_to: str | None = None,
    per_folder: int = DEFAULT_PER_FOLDER,
    now: datetime | None = None,
    delete_empty: bool = False,
    scan_empty: bool = True,
) -> None:
    namer = BuildTimestampedPath()
    output_path = namer.call(kind="plan", given=output, now=now, suffix=".csv")
    reader = ReadGroupsCsv()
    try:
        files = reader.call(path=groups_csv)
    except FileNotFoundError:
        print(f"No such file: {groups_csv}", file=sys.stderr)
        raise SystemExit(1) from None
    except ValueError:
        print(f"Not a groups CSV: {groups_csv}", file=sys.stderr)
        raise SystemExit(1) from None
    if len(files) == 0:
        _write_plan(rows=(), output_path=output_path, folder=".", depth=None)
        _print_summary(rows=(), output_path=output_path)
        return
    folder = chosen_folder(given=folder, csv_path=groups_csv)
    if not Path(folder).is_dir():
        print(f"No such folder: {folder}", file=sys.stderr)
        raise SystemExit(1) from None
    if scan_empty:
        HandleEmptyFiles().call(
            roots=_empty_roots(folder=folder, move_to=move_to),
            delete=delete_empty,
        )
    depth: int | None = None
    photos: tuple[str, ...] = ()
    if move_to is not None:
        listed = FindJpegsWithGuidPrefix()
        photos = listed.call(root=move_to)
        chooser = ChooseGuidDepth()
        depth = chooser.call(
            per_folder=per_folder,
            folder=folder,
            relative_paths=_paths_in_groups(files),
            photos=photos,
        )
    planner = PlanRenames()
    rows = planner.call(
        folder=folder,
        files=files,
        new_guid=NewUuid4(),
        modified_time=ReadModifiedTime(),
        move_to=move_to,
        depth=depth,
    )
    if depth is not None:
        library = PlanRootMoves()
        extra = library.call(
            folder=folder,
            root=move_to,
            depth=depth,
            planned=rows,
            photos=photos,
        )
        rows = rows + extra
    _write_plan(rows=rows, output_path=output_path, folder=folder, depth=depth)
    _print_summary(rows=rows, output_path=output_path)


def _empty_roots(*, folder: str, move_to: str | None) -> tuple[str, ...]:
    if move_to is None:
        return (folder,)
    if Path(move_to).resolve() == Path(folder).resolve():
        return (folder,)
    return (folder, move_to)


def _paths_in_groups(files: tuple[GroupedFile, ...]) -> tuple[str, ...]:
    counts: dict[int, int] = {}
    for item in files:
        counts[item.group] = counts.get(item.group, 0) + 1
    return tuple(item.path for item in files if counts[item.group] >= 2)


def _write_plan(
    *,
    rows: tuple[RenamePlanRow, ...],
    output_path: str,
    folder: str,
    depth: int | None,
) -> None:
    writer = WriteRenamePlan()
    try:
        writer.call(rows=rows, output=output_path, folder=folder, depth=depth)
    except OSError:
        print(f"Can't write: {output_path}", file=sys.stderr)
        raise SystemExit(1) from None


def _print_summary(*, rows: tuple[RenamePlanRow, ...], output_path: str) -> None:
    file_count = len(rows)
    group_count = len({row.group for row in rows})
    file_word = "file" if file_count == 1 else "files"
    group_word = "group" if group_count == 1 else "groups"
    print(f"{file_count} {file_word} to rename in {group_count} {group_word} -> {output_path}")
