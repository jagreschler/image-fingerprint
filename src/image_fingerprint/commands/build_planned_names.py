from datetime import datetime
from pathlib import Path

from image_fingerprint.value_objects.grouped_file import GroupedFile


class BuildPlannedNames:
    def call(
        self,
        *,
        members: tuple[GroupedFile, ...],
        guid: str,
        times: dict[str, datetime],
    ) -> tuple[tuple[GroupedFile, str], ...]:
        original = self._original(members=members, times=times)
        extension = Path(original.path).suffix
        original_name = f"{guid}-original{extension}"
        named = [(original, self._with_name(original.path, original_name))]
        buckets: dict[tuple[str, str, str], list[GroupedFile]] = {}
        for member in members:
            if member.path == original.path:
                continue
            when = times[member.path]
            stamp = when.strftime("%Y-%m-%d-%H-%M-%S")
            parent = Path(member.path).parent.as_posix()
            member_extension = Path(member.path).suffix
            key = (parent, stamp, member_extension)
            buckets.setdefault(key, []).append(member)
        for key, bucket in buckets.items():
            _parent, stamp, member_extension = key
            ordered = sorted(bucket, key=lambda member: member.path)
            for index, member in enumerate(ordered):
                number = index + 1
                if number == 1:
                    filename = f"{guid}-edited-{stamp}{member_extension}"
                else:
                    filename = f"{guid}-edited-{stamp}-{number}{member_extension}"
                named.append((member, self._with_name(member.path, filename)))
        return tuple(named)

    def _original(
        self,
        *,
        members: tuple[GroupedFile, ...],
        times: dict[str, datetime],
    ) -> GroupedFile:
        marked = [
            member
            for member in members
            if Path(member.path).stem.endswith("-original")
        ]
        pool = marked or list(members)
        ordered = sorted(pool, key=lambda member: (times[member.path], member.path))
        return ordered[0]

    def _with_name(self, relative: str, filename: str) -> str:
        parent = Path(relative).parent.as_posix()
        if parent == ".":
            return filename
        return f"{parent}/{filename}"
