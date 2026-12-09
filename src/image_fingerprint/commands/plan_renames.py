import sys
from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.build_planned_names import BuildPlannedNames
from image_fingerprint.commands.new_uuid4 import NewUuid4
from image_fingerprint.commands.read_filename_guid import ReadFilenameGuid
from image_fingerprint.commands.read_modified_time import ReadModifiedTime
from image_fingerprint.value_objects.grouped_file import GroupedFile
from image_fingerprint.value_objects.rename_plan_row import RenamePlanRow


class PlanRenames:
    def call(
        self,
        *,
        folder: str,
        files: tuple[GroupedFile, ...],
        new_guid: NewUuid4,
        modified_time: ReadModifiedTime,
    ) -> tuple[RenamePlanRow, ...]:
        grouped: dict[int, list[GroupedFile]] = {}
        for item in files:
            grouped.setdefault(item.group, []).append(item)
        reserved: set[str] = set()
        rows: list[RenamePlanRow] = []
        reader = ReadFilenameGuid()
        for group in sorted(grouped):
            members = tuple(grouped[group])
            if len(members) < 2:
                continue
            planned = self._plan_group(
                folder=folder,
                group=group,
                members=members,
                new_guid=new_guid,
                modified_time=modified_time,
                reader=reader,
                reserved=reserved,
            )
            rows.extend(planned)
            for row in planned:
                reserved.add(row.new_path)
        return tuple(rows)

    def _plan_group(
        self,
        *,
        folder: str,
        group: int,
        members: tuple[GroupedFile, ...],
        new_guid: NewUuid4,
        modified_time: ReadModifiedTime,
        reader: ReadFilenameGuid,
        reserved: set[str],
    ) -> tuple[RenamePlanRow, ...]:
        guid = self._shared_guid(members=members, new_guid=new_guid, reader=reader)
        if guid is None:
            print(f"Skipping group {group}: conflicting GUIDs", file=sys.stderr)
            return ()
        try:
            times = self._times(
                folder=folder,
                members=members,
                modified_time=modified_time,
            )
        except OSError:
            print(f"Skipping group {group}: missing file", file=sys.stderr)
            return ()
        namer = BuildPlannedNames()
        named = namer.call(members=members, guid=guid, times=times)
        new_paths = [new_path for member, new_path in named if new_path != member.path]
        if self._names_collide(folder=folder, new_paths=new_paths, reserved=reserved):
            print(f"Skipping group {group}: name already used", file=sys.stderr)
            return ()
        rows = []
        for member, new_path in named:
            if new_path == member.path:
                continue
            row = RenamePlanRow(old_path=member.path, new_path=new_path, group=group)
            rows.append(row)
        rows.sort(key=lambda row: row.old_path)
        return tuple(rows)

    def _shared_guid(
        self,
        *,
        members: tuple[GroupedFile, ...],
        new_guid: NewUuid4,
        reader: ReadFilenameGuid,
    ) -> str | None:
        found: list[str] = []
        for member in members:
            guid = reader.call(filename=member.path)
            if guid is None or guid in found:
                continue
            found.append(guid)
        if len(found) > 1:
            return None
        if len(found) == 1:
            return found[0]
        return new_guid.call()

    def _times(
        self,
        *,
        folder: str,
        members: tuple[GroupedFile, ...],
        modified_time: ReadModifiedTime,
    ) -> dict[str, datetime]:
        times = {}
        for member in members:
            full_path = str(Path(folder) / member.path)
            times[member.path] = modified_time.call(path=full_path)
        return times

    def _names_collide(
        self,
        *,
        folder: str,
        new_paths: list[str],
        reserved: set[str],
    ) -> bool:
        if len(new_paths) != len(set(new_paths)):
            return True
        root = Path(folder)
        for new_path in new_paths:
            if new_path in reserved or (root / new_path).exists():
                return True
        return False
