import argparse
from importlib.metadata import version

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.entry_points.apply_renames_subcommand import (
    apply_renames_subcommand,
)
from image_fingerprint.entry_points.compare_subcommand import compare_subcommand
from image_fingerprint.entry_points.duplicate_report_subcommand import (
    duplicate_report_subcommand,
)
from image_fingerprint.entry_points.fingerprint_subcommand import (
    fingerprint_subcommand,
)
from image_fingerprint.entry_points.forget_subcommand import forget_subcommand
from image_fingerprint.entry_points.group_subcommand import group_subcommand
from image_fingerprint.entry_points.overlaps_subcommand import overlaps_subcommand
from image_fingerprint.entry_points.prune_subcommand import prune_subcommand
from image_fingerprint.entry_points.register_subcommands import register_subcommands
from image_fingerprint.entry_points.rename_plan_subcommand import (
    rename_plan_subcommand,
)
from image_fingerprint.entry_points.repair_subcommand import repair_subcommand
from image_fingerprint.entry_points.sort_subcommand import sort_subcommand
from image_fingerprint.entry_points.undo_renames_subcommand import (
    undo_renames_subcommand,
)
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache


def main() -> None:
    try:
        _main()
    finally:
        FingerprintCache.close_current()


def _main() -> None:
    package_version = version("image-fingerprint")
    parser = build_parser(package_version=package_version)
    arguments = parser.parse_args()
    if arguments.command == "fingerprint":
        fingerprint_subcommand(path=arguments.path)
        return
    if arguments.command == "forget":
        forget_subcommand(path=arguments.path)
        return
    if arguments.command == "prune":
        prune_subcommand(path=arguments.path)
        return
    if arguments.command == "compare":
        compare_subcommand(
            first_path=arguments.path_a,
            second_path=arguments.path_b,
            threshold=arguments.threshold,
        )
        return
    if arguments.command == "group":
        group_subcommand(
            folders=tuple(arguments.folders),
            output=arguments.output,
            threshold=arguments.threshold,
            delete_empty=arguments.delete_empty,
        )
        return
    if arguments.command == "overlaps":
        overlaps_subcommand(threshold=arguments.threshold)
        return
    if arguments.command == "duplicate-report":
        namer = BuildTimestampedPath()
        output = namer.call(
            kind="duplicate-report",
            given=arguments.output,
            suffix=".html",
        )
        duplicate_report_subcommand(threshold=arguments.threshold, output=output)
        return
    if arguments.command == "rename-plan":
        rename_plan_subcommand(
            groups_csv=arguments.groups_csv,
            folder=arguments.folder,
            output=arguments.output,
            move_to=arguments.move_to,
            per_folder=arguments.per_folder,
            delete_empty=arguments.delete_empty,
        )
        return
    if arguments.command == "apply-renames":
        apply_renames_subcommand(
            plan_path=arguments.plan_csv,
            folder=arguments.folder,
            undo_path=arguments.undo,
            move_to=arguments.move_to,
            per_folder=arguments.per_folder,
        )
        return
    if arguments.command == "sort":
        sort_subcommand(
            folders=tuple(arguments.folders),
            threshold=arguments.threshold,
            move_to=arguments.move_to,
            per_folder=arguments.per_folder,
            delete_empty=arguments.delete_empty,
        )
        return
    if arguments.command == "repair":
        repair_subcommand(
            repair_csv=arguments.repair_csv,
            folder=arguments.folder,
        )
        return
    if arguments.command == "undo-renames":
        undo_renames_subcommand(
            undo_path=arguments.undo_csv,
            folder=arguments.folder,
        )
        return
    parser.print_help()


def build_parser(*, package_version: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="image-fingerprint",
        description="Group similar photos into a CSV.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=package_version,
    )
    subcommands = parser.add_subparsers(dest="command", required=False)
    register_subcommands(subcommands=subcommands)
    return parser


if __name__ == "__main__":
    main()
