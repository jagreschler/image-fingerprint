import sqlite3
import sys

from image_fingerprint.queries.find_folder_overlaps import FindFolderOverlaps


def overlaps_subcommand(*, threshold: int) -> None:
    try:
        overlaps = FindFolderOverlaps().call(threshold=threshold)
    except sqlite3.Error:
        print("Can't read the fingerprint cache.", file=sys.stderr)
        raise SystemExit(1) from None
    if len(overlaps) == 0:
        print("No likely duplicates across folders.")
        return
    for overlap in overlaps:
        if overlap.count == 1:
            label = "likely duplicate"
        else:
            label = "likely duplicates"
        print(f"{overlap.count} {label}: {overlap.left} <-> {overlap.right}")
