from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.new_uuid4 import NewUuid4
from image_fingerprint.commands.read_filename_guid import ReadFilenameGuid
from image_fingerprint.value_objects.grouped_file import GroupedFile


class ResolveGroupGuid:
    def call(
        self,
        *,
        members: tuple[GroupedFile, ...],
        new_guid: NewUuid4,
        times: dict[str, datetime],
    ) -> str:
        reader = ReadFilenameGuid()
        carried: list[tuple[GroupedFile, str]] = []
        ordered = sorted(members, key=lambda member: member.path)
        for member in ordered:
            guid = reader.call(filename=member.path)
            if guid is None:
                continue
            carried.append((member, guid))
        distinct = {guid.lower() for _, guid in carried}
        if len(distinct) > 1:
            return self._picked(carried=tuple(carried), times=times)
        if len(distinct) == 1:
            return carried[0][1]
        return new_guid.call()

    def _picked(
        self,
        *,
        carried: tuple[tuple[GroupedFile, str], ...],
        times: dict[str, datetime],
    ) -> str:
        originals = [
            (member, guid)
            for member, guid in carried
            if Path(member.path).stem == f"{guid}-original"
        ]
        pool = originals or list(carried)
        ordered = sorted(pool, key=lambda item: (times[item[0].path], item[0].path))
        return ordered[0][1]
