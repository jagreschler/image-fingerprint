from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.advance_edited_stamp import AdvanceEditedStamp
from image_fingerprint.commands.read_filename_guid import ReadFilenameGuid
from image_fingerprint.value_objects.grouped_file import GroupedFile


class BuildPlannedNames:
    def call(
        self,
        *,
        members: tuple[GroupedFile, ...],
        guid: str,
        times: dict[str, datetime],
    ) -> tuple[tuple[GroupedFile, str], ...]:
        original = self._original(members=members, guid=guid, times=times)
        if self._sorted_role(original.path, guid) is not None:
            original_path = original.path
        else:
            extension = Path(original.path).suffix
            filename = f"{guid}-original{extension}"
            original_path = self._with_name(original.path, filename)
        named = [(original, original_path)]
        buckets: dict[tuple[str, str, str], list[GroupedFile]] = {}
        for member in members:
            if member.path == original.path:
                continue
            if self._sorted_role(member.path, guid) is not None:
                named.append((member, member.path))
                continue
            when = times[member.path]
            stamp = when.strftime("%Y-%m-%d-%H-%M-%S")
            parent = Path(member.path).parent.as_posix()
            extension = Path(member.path).suffix
            key = (parent, stamp, extension)
            buckets.setdefault(key, []).append(member)
        advancer = AdvanceEditedStamp()
        for key, bucket in buckets.items():
            _parent, stamp, extension = key
            ordered = sorted(bucket, key=lambda member: member.path)
            current = f"{guid}-edited-{stamp}{extension}"
            for member in ordered:
                named.append((member, self._with_name(member.path, current)))
                advanced = advancer.call(filename=current)
                if advanced is not None:
                    current = advanced
        return tuple(named)

    def _original(
        self,
        *,
        members: tuple[GroupedFile, ...],
        guid: str,
        times: dict[str, datetime],
    ) -> GroupedFile:
        marked = [
            member
            for member in members
            if self._marked_original(member.path)
        ]
        if marked:
            pool = marked
        else:
            pool = [
                member
                for member in members
                if self._sorted_role(member.path, guid) != "edited"
            ] or list(members)
        ordered = sorted(pool, key=lambda member: (times[member.path], member.path))
        return ordered[0]

    def _marked_original(self, relative: str) -> bool:
        stem = Path(relative).stem
        reader = ReadFilenameGuid()
        found = reader.call(filename=relative)
        if found is not None:
            tail = stem[len(found):]
            if tail.lower() in {"-orig", "-original"}:
                return True
        return stem.endswith("-original")

    def _sorted_role(self, relative: str, guid: str) -> str | None:
        reader = ReadFilenameGuid()
        found = reader.call(filename=relative)
        if found is None or found.lower() != guid.lower():
            return None
        stem = Path(relative).stem
        if stem == f"{found}-original":
            return "original"
        if stem == f"{found}-edited" or stem.startswith(f"{found}-edited-"):
            return "edited"
        return None

    def _with_name(self, relative: str, filename: str) -> str:
        parent = Path(relative).parent.as_posix()
        if parent == ".":
            return filename
        return f"{parent}/{filename}"
