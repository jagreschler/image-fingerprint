from datetime import datetime

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.read_file_renames import ReadFileRenames
from image_fingerprint.entry_points.apply_renames_subcommand import (
    apply_renames_subcommand,
)
from image_fingerprint.entry_points.group_subcommand import group_subcommand
from image_fingerprint.entry_points.rename_plan_subcommand import (
    rename_plan_subcommand,
)


def sort_subcommand(
    *,
    folders: tuple[str, ...],
    threshold: int,
    move_to: str | None = None,
    now: datetime | None = None,
) -> None:
    namer = BuildTimestampedPath()
    groups_path = namer.call(kind="groups", now=now)
    plan_path = namer.call(kind="plan", now=now)
    undo_path = namer.call(kind="undo", now=now)
    group_subcommand(
        folders=folders,
        threshold=threshold,
        output=groups_path,
        now=now,
    )
    rename_plan_subcommand(
        groups_csv=groups_path,
        output=plan_path,
        move_to=move_to,
        now=now,
    )
    reader = ReadFileRenames()
    renames = reader.call(path=plan_path)
    if len(renames) == 0:
        return
    apply_renames_subcommand(
        plan_path=plan_path,
        undo_path=undo_path,
        move_to=move_to,
        now=now,
    )
