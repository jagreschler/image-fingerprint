import sys
from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.build_planned_names import BuildPlannedNames
from image_fingerprint.commands.find_name_collision import FindNameCollision
from image_fingerprint.commands.new_uuid4 import NewUuid4
from image_fingerprint.commands.read_modified_time import ReadModifiedTime
from image_fingerprint.commands.resolve_group_guid import ResolveGroupGuid
from image_fingerprint.commands.shift_taken_edited_names import ShiftTakenEditedNames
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
        move_to: str | None = None,
    ) -> tuple[RenamePlanRow, ...]:
        grouped: dict[int, list[GroupedFile]] = {}
        for item in files:
            grouped.setdefault(item.group, []).append(item)
        reserved: set[str] = set()
        destinations: set[str] = set()
        rows: list[RenamePlanRow] = []
        for group in sorted(grouped):
            members = tuple(grouped[group])
            if len(members) < 2:
                continue
            planned, destinations = self._plan_group(
                folder=folder,
                group=group,
                members=members,
                new_guid=new_guid,
                modified_time=modified_time,
                reserved=reserved,
                move_to=move_to,
                destinations=destinations,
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
        reserved: set[str],
        move_to: str | None,
        destinations: set[str],
    ) -> tuple[tuple[RenamePlanRow, ...], set[str]]:
        try:
            times = self._times(
                folder=folder,
                members=members,
                modified_time=modified_time,
            )
        except OSError:
            print(f"Skipping group {group}: missing file", file=sys.stderr)
            return (), destinations
        resolver = ResolveGroupGuid()
        guid = resolver.call(members=members, new_guid=new_guid, times=times)
        namer = BuildPlannedNames()
        named = namer.call(members=members, guid=guid, times=times)
        claimed = destinations
        if move_to is not None:
            shifter = ShiftTakenEditedNames()
            named, claimed = shifter.call(root=move_to, named=named, taken=destinations)
        if self._blocked(folder=folder, named=named, reserved=reserved):
            print(f"Skipping group {group}: name already used", file=sys.stderr)
            return (), destinations
        rows = []
        for member, new_path in named:
            if new_path == member.path:
                continue
            row = RenamePlanRow(old_path=member.path, new_path=new_path, group=group)
            rows.append(row)
        rows.sort(key=lambda row: row.old_path)
        return tuple(rows), claimed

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

    def _blocked(
        self,
        *,
        folder: str,
        named: tuple[tuple[GroupedFile, str], ...],
        reserved: set[str],
    ) -> bool:
        staying = {member.path for member, new_path in named if new_path == member.path}
        occupied = set(reserved)
        occupied.update(staying)
        new_paths = tuple(
            new_path for member, new_path in named if new_path != member.path
        )
        collision = FindNameCollision()
        return collision.call(folder=folder, new_paths=new_paths, reserved=occupied)
