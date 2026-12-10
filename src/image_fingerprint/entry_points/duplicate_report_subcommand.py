import sqlite3
import sys
from pathlib import Path

from image_fingerprint.presenters.render_duplicate_report import RenderDuplicateReport
from image_fingerprint.queries.find_folder_overlaps import FindFolderOverlaps
from image_fingerprint.queries.rank_folder_overlaps import RankFolderOverlaps


def duplicate_report_subcommand(*, threshold: int, output: str) -> None:
    try:
        pairs = FindFolderOverlaps().call(threshold=threshold)
    except sqlite3.Error:
        print("Can't read the fingerprint cache.", file=sys.stderr)
        raise SystemExit(1) from None
    overlaps = RankFolderOverlaps().call(pairs=pairs)
    if len(overlaps) == 0:
        print("No likely duplicates across folders.")
        return
    page = RenderDuplicateReport().call(overlaps=overlaps)
    try:
        Path(output).write_text(page, encoding="utf-8")
    except OSError:
        print(f"Can't write: {output}", file=sys.stderr)
        raise SystemExit(1) from None
    if len(pairs) == 1:
        label = "likely duplicate pair"
    else:
        label = "likely duplicate pairs"
    print(f"{len(pairs)} {label} -> {output}")
