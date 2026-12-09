import argparse
from importlib.metadata import version

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.compare_subcommand import compare_subcommand
from image_fingerprint.entry_points.fingerprint_subcommand import (
    fingerprint_subcommand,
)
from image_fingerprint.entry_points.group_subcommand import group_subcommand
from image_fingerprint.entry_points.rename_plan_subcommand import (
    rename_plan_subcommand,
)


def main() -> None:
    package_version = version("image-fingerprint")
    parser = build_parser(package_version=package_version)
    arguments = parser.parse_args()
    if arguments.command == "fingerprint":
        fingerprint_subcommand(path=arguments.path)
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
            folder=arguments.folder,
            output=arguments.output,
            threshold=arguments.threshold,
        )
        return
    if arguments.command == "rename-plan":
        rename_plan_subcommand(
            groups_csv=arguments.groups_csv,
            folder=arguments.folder,
            output=arguments.output,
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
    fingerprint_parser = subcommands.add_parser(
        "fingerprint",
        help="Print the perceptual hash of one image.",
    )
    fingerprint_parser.add_argument("path", help="Path to an image file.")
    compare_parser = subcommands.add_parser(
        "compare",
        help="Compare two images by fingerprint distance.",
    )
    compare_parser.add_argument(
        "path_a",
        metavar="PATH_A",
        help="Path to the first image.",
    )
    compare_parser.add_argument(
        "path_b",
        metavar="PATH_B",
        help="Path to the second image.",
    )
    compare_parser.add_argument(
        "--threshold",
        type=int,
        default=DEFAULT_THRESHOLD,
        help="Maximum differing bits that still count as the same picture.",
    )
    group_parser = subcommands.add_parser(
        "group",
        help="Group similar photos in a folder into a CSV.",
    )
    group_parser.add_argument("folder", help="Folder of photos to group.")
    group_parser.add_argument(
        "--output",
        required=True,
        help="CSV file to write.",
    )
    group_parser.add_argument(
        "--threshold",
        type=int,
        default=DEFAULT_THRESHOLD,
        help="Maximum differing bits that still count as the same picture.",
    )
    rename_plan_parser = subcommands.add_parser(
        "rename-plan",
        help="Write a preview of new photo names.",
    )
    rename_plan_parser.add_argument(
        "groups_csv",
        metavar="GROUPS_CSV",
        help="Groups CSV from the group command.",
    )
    rename_plan_parser.add_argument(
        "--folder",
        required=True,
        help="Folder the group paths are relative to.",
    )
    rename_plan_parser.add_argument(
        "--output",
        required=True,
        help="CSV file to write.",
    )
    return parser


if __name__ == "__main__":
    main()
