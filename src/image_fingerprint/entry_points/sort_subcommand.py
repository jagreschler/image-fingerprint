from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.handle_empty_files import HandleEmptyFiles
from image_fingerprint.commands.read_file_renames import ReadFileRenames
from image_fingerprint.entry_points.apply_renames_subcommand import (
    apply_renames_subcommand,
)
from image_fingerprint.entry_points.group_subcommand import group_subcommand
from image_fingerprint.entry_points.rename_plan_subcommand import (
    rename_plan_subcommand,
)
from image_fingerprint.queries.guid_folder_depth import DEFAULT_PER_FOLDER


def sort_subcommand(
    *,
    folders: tuple[str, ...],
    threshold: int,
    move_to: str | None = None,
    per_folder: int = DEFAULT_PER_FOLDER,
    now: datetime | None = None,
    delete_empty: bool = False,
) -> None:
    namer = BuildTimestampedPath()
    moment = now or datetime.now()
    groups_path = namer.call(kind="groups", now=moment, suffix=".csv")
    plan_path = namer.call(kind="plan", now=moment, suffix=".csv")
    undo_path = namer.call(kind="undo", now=moment, suffix=".csv")
    group_subcommand(
        folders=folders,
        threshold=threshold,
        output=groups_path,
        now=moment,
        delete_empty=delete_empty,
    )
    extra = _move_to_root(folders=folders, move_to=move_to)
    if len(extra) > 0:
        HandleEmptyFiles().call(roots=extra, delete=delete_empty)
    rename_plan_subcommand(
        groups_csv=groups_path,
        output=plan_path,
        move_to=move_to,
        per_folder=per_folder,
        now=moment,
        scan_empty=False,
    )
    reader = ReadFileRenames()
    renames = reader.call(path=plan_path)
    if len(renames) == 0:
        return
    apply_renames_subcommand(
        plan_path=plan_path,
        undo_path=undo_path,
        move_to=move_to,
        per_folder=per_folder,
        now=moment,
    )


def _move_to_root(*, folders: tuple[str, ...], move_to: str | None) -> tuple[str, ...]:
    if move_to is None:
        return ()
    target = Path(move_to).resolve()
    for folder in folders:
        if Path(folder).resolve() == target:
            return ()
    return (move_to,)
