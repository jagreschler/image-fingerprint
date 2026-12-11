import sys
from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.apply_renames import ApplyRenames
from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.plan_guid_moves import PlanGuidMoves
from image_fingerprint.commands.read_file_renames import ReadFileRenames
from image_fingerprint.entry_points.chosen_folder import chosen_folder
from image_fingerprint.errors.rename_failed import RenameFailed
from image_fingerprint.queries.choose_guid_depth import ChooseGuidDepth
from image_fingerprint.queries.find_jpegs_with_guid_prefix import FindJpegsWithGuidPrefix
from image_fingerprint.queries.guid_folder_depth import DEFAULT_PER_FOLDER
from image_fingerprint.queries.read_plan_depth import ReadPlanDepth
from image_fingerprint.value_objects.file_rename import FileRename


def apply_renames_subcommand(
    *,
    plan_path: str,
    undo_path: str | None = None,
    folder: str | None = None,
    move_to: str | None = None,
    per_folder: int = DEFAULT_PER_FOLDER,
    now: datetime | None = None,
) -> None:
    namer = BuildTimestampedPath()
    undo_file = namer.call(kind="undo", given=undo_path, now=now, suffix=".csv")
    renames = _read_plan(plan_path)
    folder = chosen_folder(given=folder, csv_path=plan_path)
    if not Path(folder).is_dir():
        print(f"No such folder: {folder}", file=sys.stderr)
        raise SystemExit(1) from None
    try:
        recorded = ReadPlanDepth().call(path=plan_path)
    except ValueError:
        print(f"Not a rename CSV: {plan_path}", file=sys.stderr)
        raise SystemExit(1) from None
    planned = _moves(
        folder=folder,
        root=move_to,
        renames=renames,
        recorded=recorded,
        per_folder=per_folder,
    )
    command = ApplyRenames()
    try:
        result = command.call(folder=folder, renames=planned, undo_path=undo_file)
    except RenameFailed as error:
        print(
            f"Rename failed: {error.old_path} -> {error.new_path} ({error.reason}). "
            f"Undo file lists what was done: {undo_file}",
            file=sys.stderr,
        )
        raise SystemExit(1) from None
    except OSError:
        print(f"Can't write: {undo_file}", file=sys.stderr)
        raise SystemExit(1) from None
    if result.problems:
        for line in result.problems:
            print(line, file=sys.stderr)
        raise SystemExit(1) from None
    word = "file" if result.renamed == 1 else "files"
    print(f"Renamed {result.renamed} {word} -> undo: {undo_file}")


def _moves(
    *,
    folder: str,
    root: str | None,
    renames: tuple[FileRename, ...],
    recorded: int | None,
    per_folder: int,
) -> tuple[FileRename, ...]:
    if root is None:
        return renames
    depth = recorded
    if depth is None:
        photos = FindJpegsWithGuidPrefix().call(root=root)
        chooser = ChooseGuidDepth()
        depth = chooser.call(
            per_folder=per_folder,
            folder=folder,
            relative_paths=tuple(item.old_path for item in renames),
            photos=photos,
        )
    planner = PlanGuidMoves()
    try:
        return planner.call(folder=folder, root=root, renames=renames, depth=depth)
    except ValueError as error:
        print(f"No GUID in {error}", file=sys.stderr)
        raise SystemExit(1) from None


def _read_plan(plan_path: str) -> tuple[FileRename, ...]:
    reader = ReadFileRenames()
    try:
        return reader.call(path=plan_path)
    except FileNotFoundError:
        print(f"No such file: {plan_path}", file=sys.stderr)
        raise SystemExit(1) from None
    except ValueError:
        print(f"Not a rename CSV: {plan_path}", file=sys.stderr)
        raise SystemExit(1) from None
