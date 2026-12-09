import sys

from image_fingerprint.commands.collect_photo_fingerprints import (
    CollectPhotoFingerprints,
)
from image_fingerprint.commands.group_photos import GroupPhotos
from image_fingerprint.commands.list_jpeg_files import ListJpegFiles
from image_fingerprint.commands.write_groups_csv import WriteGroupsCsv


def group_subcommand(*, folder: str, output: str, threshold: int) -> None:
    lister = ListJpegFiles()
    try:
        paths = lister.call(folder=folder)
    except FileNotFoundError:
        print(f"No such folder: {folder}", file=sys.stderr)
        raise SystemExit(1) from None
    collector = CollectPhotoFingerprints()
    photos = collector.call(folder=folder, paths=paths)
    grouper = GroupPhotos()
    rows = grouper.call(photos=photos, threshold=threshold)
    writer = WriteGroupsCsv()
    writer.call(rows=rows, output=output)
    group_numbers = {row.group for row in rows}
    print(f"{len(rows)} photos in {len(group_numbers)} groups -> {output}")
