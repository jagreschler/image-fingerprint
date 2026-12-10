import sqlite3
import sys

from image_fingerprint.queries.find_folder_overlaps import FindFolderOverlaps
from image_fingerprint.queries.rank_folder_overlaps import RankFolderOverlaps


def overlaps_subcommand(*, threshold: int) -> None:
    try:
        pairs = FindFolderOverlaps().call(threshold=threshold)
    except sqlite3.Error:
        print("Can't read the fingerprint cache.", file=sys.stderr)
        raise SystemExit(1) from None
    overlaps = RankFolderOverlaps().call(pairs=pairs)
    if len(overlaps) == 0:
        print("No likely duplicates across folders.")
        return
    for overlap in overlaps:
        if overlap.count == 1:
            label = "likely duplicate"
        else:
            label = "likely duplicates"
        print(f"{overlap.count} {label}: {overlap.left} <-> {overlap.right}")
