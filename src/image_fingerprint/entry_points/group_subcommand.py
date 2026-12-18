import sys
from collections.abc import Callable
from datetime import datetime
from typing import TextIO

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.collect_jpeg_paths import CollectJpegPaths
from image_fingerprint.commands.handle_empty_files import HandleEmptyFiles
from image_fingerprint.commands.collect_photo_fingerprints import (
    CollectPhotoFingerprints,
)
from image_fingerprint.commands.find_common_parent import FindCommonParent
from image_fingerprint.commands.group_photos import GroupPhotos
from image_fingerprint.commands.write_groups_csv import WriteGroupsCsv
from image_fingerprint.commands.write_needs_repair import WriteNeedsRepair
from image_fingerprint.queries.verify_file_integrity import VerifyFileIntegrity


def group_subcommand(
    *,
    folders: tuple[str, ...],
    threshold: int,
    output: str | None = None,
    now: datetime | None = None,
    stream: TextIO | None = None,
    clock: Callable[[], float] | None = None,
    delete_empty: bool = False,
) -> None:
    namer = BuildTimestampedPath()
    moment = now or datetime.now()
    output_path = namer.call(kind="groups", given=output, now=moment, suffix=".csv")
    parent = FindCommonParent()
    base = parent.call(folders=folders)
    lister = CollectJpegPaths()
    try:
        HandleEmptyFiles().call(roots=folders, delete=delete_empty)
        paths = lister.call(folders=folders, base=base)
    except FileNotFoundError as error:
        print(f"No such folder: {error}", file=sys.stderr)
        raise SystemExit(1) from None
    collector = CollectPhotoFingerprints()
    photos = collector.call(folder=base, paths=paths)
    grouper = GroupPhotos()
    rows = grouper.call(
        photos=photos,
        threshold=threshold,
        folder=base,
        stream=stream,
        clock=clock,
    )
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
    photo_paths = tuple(photo.path for photo in photos)
    _report_needs_repair(
        folder=base,
        paths=photo_paths,
        now=moment,
        stream=stream,
        clock=clock,
    )


def _report_needs_repair(
    *,
    folder: str,
    paths: tuple[str, ...],
    now: datetime,
    stream: TextIO | None,
    clock: Callable[[], float] | None,
) -> None:
    checker = VerifyFileIntegrity()
    missing = checker.call(folder=folder, paths=paths, stream=stream, clock=clock)
    if len(missing) == 0:
        return
    namer = BuildTimestampedPath()
    output_path = namer.call(kind="needs-repair", now=now, suffix=".csv")
    writer = WriteNeedsRepair()
    try:
        writer.call(paths=missing, output=output_path, folder=folder)
    except OSError:
        print(f"Can't write: {output_path}", file=sys.stderr)
        raise SystemExit(1) from None
    if len(missing) == 1:
        print(f"1 file needs repair -> {output_path}")
    else:
        print(f"{len(missing)} files need repair -> {output_path}")
    print(f"image-fingerprint repair {output_path}")
