import sys
from datetime import datetime

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.collect_jpeg_paths import CollectJpegPaths
from image_fingerprint.commands.collect_photo_fingerprints import (
    CollectPhotoFingerprints,
)
from image_fingerprint.commands.find_common_parent import FindCommonParent
from image_fingerprint.commands.group_photos import GroupPhotos
from image_fingerprint.commands.write_groups_csv import WriteGroupsCsv


def group_subcommand(
    *,
    folders: tuple[str, ...],
    threshold: int,
    output: str | None = None,
    now: datetime | None = None,
) -> None:
    namer = BuildTimestampedPath()
    output_path = namer.call(kind="groups", given=output, now=now)
    parent = FindCommonParent()
    base = parent.call(folders=folders)
    lister = CollectJpegPaths()
    try:
        paths = lister.call(folders=folders, base=base)
    except FileNotFoundError as error:
        print(f"No such folder: {error}", file=sys.stderr)
        raise SystemExit(1) from None
    collector = CollectPhotoFingerprints()
    photos = collector.call(folder=base, paths=paths)
    grouper = GroupPhotos()
    rows = grouper.call(photos=photos, threshold=threshold)
    writer = WriteGroupsCsv()
    try:
        writer.call(rows=rows, output=output_path, folder=base)
    except OSError:
        print(f"Can't write: {output_path}", file=sys.stderr)
        raise SystemExit(1) from None
    group_count = len({row.group for row in rows})
    photo_word = "photo" if len(rows) == 1 else "photos"
    group_word = "group" if group_count == 1 else "groups"
    print(f"{len(rows)} {photo_word} in {group_count} {group_word} -> {output_path}")
