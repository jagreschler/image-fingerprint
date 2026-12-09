import sys
from datetime import datetime

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.collect_photo_fingerprints import (
    CollectPhotoFingerprints,
)
from image_fingerprint.commands.group_photos import GroupPhotos
from image_fingerprint.commands.list_jpeg_files import ListJpegFiles
from image_fingerprint.commands.write_groups_csv import WriteGroupsCsv


def group_subcommand(
    *,
    folder: str,
    threshold: int,
    output: str | None = None,
    now: datetime | None = None,
) -> None:
    when = now or datetime.now()
    namer = BuildTimestampedPath()
    output = namer.call(kind="groups", now=when, given=output)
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
    try:
        writer.call(rows=rows, output=output, folder=folder)
    except OSError:
        print(f"Can't write: {output}", file=sys.stderr)
        raise SystemExit(1) from None
    group_count = len({row.group for row in rows})
    photo_word = "photo" if len(rows) == 1 else "photos"
    group_word = "group" if group_count == 1 else "groups"
    print(f"{len(rows)} {photo_word} in {group_count} {group_word} -> {output}")
