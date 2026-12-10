import argparse

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD


def register_subcommands(*, subcommands: argparse._SubParsersAction) -> None:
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
        help="Group similar photos across one or more folders into a CSV.",
    )
    group_parser.add_argument(
        "folders",
        nargs="+",
        metavar="FOLDER",
        help="Folder of photos to group. Repeat to match photos across folders.",
    )
    group_parser.add_argument(
        "--output",
        help="CSV file to write. Defaults to groups-<timestamp>.csv.",
    )
    group_parser.add_argument(
        "--threshold",
        type=int,
        default=DEFAULT_THRESHOLD,
        help="Maximum differing bits that still count as the same picture.",
    )
    overlaps_parser = subcommands.add_parser(
        "overlaps",
        help="List folders that share likely-duplicate photos from the cache.",
    )
    overlaps_parser.add_argument(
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
        help="Folder the paths are relative to. Overrides the folder stored in the CSV.",
    )
    rename_plan_parser.add_argument(
        "--output",
        help="CSV file to write. Defaults to plan-<timestamp>.csv.",
    )
    rename_plan_parser.add_argument(
        "--move-to",
        help="Check names in ROOT/<first GUID character>/ and move a taken edited time forward.",
    )
    apply_parser = subcommands.add_parser(
        "apply-renames",
        help="Rename files from a plan CSV and write an undo CSV.",
    )
    apply_parser.add_argument(
        "plan_csv",
        metavar="PLAN_CSV",
        help="Rename plan CSV with old_path and new_path.",
    )
    apply_parser.add_argument(
        "--folder",
        help="Folder the paths are relative to. Overrides the folder stored in the CSV.",
    )
    apply_parser.add_argument(
        "--undo",
        help="Undo CSV to write. Defaults to undo-<timestamp>.csv.",
    )
    apply_parser.add_argument(
        "--move-to",
        help="Also move each renamed file into ROOT/<first GUID character>/.",
    )
    sort_parser = subcommands.add_parser(
        "sort",
        help="Group one or more folders, plan new names, and rename the photos.",
    )
    sort_parser.add_argument(
        "folders",
        nargs="+",
        metavar="FOLDER",
        help="Folder of photos to sort. Repeat to match photos across folders.",
    )
    sort_parser.add_argument(
        "--move-to",
        help="Also move each renamed file into ROOT/<first GUID character>/.",
    )
    sort_parser.add_argument(
        "--threshold",
        type=int,
        default=DEFAULT_THRESHOLD,
        help="Maximum differing bits that still count as the same picture.",
    )
    repair_parser = subcommands.add_parser(
        "repair",
        help="Append a missing JPEG end marker to files listed in a CSV.",
    )
    repair_parser.add_argument(
        "repair_csv",
        metavar="REPAIR_CSV",
        help="CSV of photos that do not end with the JPEG end marker.",
    )
    repair_parser.add_argument(
        "--folder",
        help="Folder the paths are relative to. Overrides the folder stored in the CSV.",
    )
    undo_parser = subcommands.add_parser(
        "undo-renames",
        help="Reverse renames recorded in an undo CSV.",
    )
    undo_parser.add_argument(
        "undo_csv",
        metavar="UNDO_CSV",
        help="Undo CSV written by apply-renames.",
    )
    undo_parser.add_argument(
        "--folder",
        help="Folder the paths are relative to. Overrides the folder stored in the CSV.",
    )
