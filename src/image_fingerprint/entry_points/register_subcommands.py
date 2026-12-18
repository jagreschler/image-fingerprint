import argparse

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.register_file_subcommands import (
    per_folder_value,
    register_file_subcommands,
)
from image_fingerprint.queries.guid_folder_depth import DEFAULT_PER_FOLDER


def register_subcommands(*, subcommands: argparse._SubParsersAction) -> None:
    fingerprint_parser = subcommands.add_parser(
        "fingerprint",
        help="Print the perceptual hash of one image.",
    )
    fingerprint_parser.add_argument("path", help="Path to an image file.")
    forget_parser = subcommands.add_parser(
        "forget",
        help="Remove cached fingerprints for photos inside a folder.",
    )
    forget_parser.add_argument(
        "path",
        metavar="PATH",
        help="Folder to forget. Photos stay on disk. ./ and ~ are accepted.",
    )
    prune_parser = subcommands.add_parser(
        "prune",
        help="Remove cached fingerprints whose files are gone.",
    )
    prune_parser.add_argument(
        "path",
        metavar="FOLDER",
        help="Folder to prune. Rows for files still on disk stay. ./ and ~ are accepted.",
    )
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
    _add_delete_empty(group_parser)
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
    report_parser = subcommands.add_parser(
        "duplicate-report",
        help="Write an HTML page of likely-duplicate photos from the cache.",
    )
    report_parser.add_argument(
        "--threshold",
        type=int,
        default=DEFAULT_THRESHOLD,
        help="Maximum differing bits that still count as the same picture.",
    )
    report_parser.add_argument(
        "--output",
        help="HTML file to write. Defaults to duplicate-report-<timestamp>.html.",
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
        help="Move each renamed file into GUID-prefix folders under ROOT, all at one depth.",
    )
    sort_parser.add_argument(
        "--per-folder",
        type=per_folder_value,
        default=DEFAULT_PER_FOLDER,
        help="How many photos belong in one GUID folder. The default is 100.",
    )
    sort_parser.add_argument(
        "--threshold",
        type=int,
        default=DEFAULT_THRESHOLD,
        help="Maximum differing bits that still count as the same picture.",
    )
    _add_delete_empty(sort_parser)
    register_file_subcommands(subcommands=subcommands)


def _add_delete_empty(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--delete-empty",
        action="store_true",
        help="Delete 0-byte files under each scanned folder.",
    )
