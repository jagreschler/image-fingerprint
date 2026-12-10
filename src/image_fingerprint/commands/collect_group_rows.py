import sys

from image_fingerprint.commands.file_already_placed import FileAlreadyPlaced
from image_fingerprint.commands.find_name_collision import FindNameCollision
from image_fingerprint.value_objects.grouped_file import GroupedFile
from image_fingerprint.value_objects.rename_plan_row import RenamePlanRow


class CollectGroupRows:
    def call(
        self,
        *,
        folder: str,
        move_to: str | None,
        group: int,
        named: tuple[tuple[GroupedFile, str], ...],
        reserved: set[str],
        depth: int | None,
    ) -> tuple[RenamePlanRow, ...]:
        leaving = self._leaving(folder=folder, move_to=move_to, named=named, depth=depth)
        if self._blocked(folder=folder, named=named, leaving=leaving, reserved=reserved):
            print(f"Skipping group {group}: name already used", file=sys.stderr)
            return ()
        rows = [
            RenamePlanRow(old_path=member.path, new_path=new_path, group=group)
            for member, new_path in leaving
        ]
        rows.sort(key=lambda row: row.old_path)
        return tuple(rows)

    def _leaving(
        self,
        *,
        folder: str,
        move_to: str | None,
        named: tuple[tuple[GroupedFile, str], ...],
        depth: int | None,
    ) -> tuple[tuple[GroupedFile, str], ...]:
        checker = FileAlreadyPlaced()
        moving = []
        for member, new_path in named:
            placed = checker.call(
                folder=folder,
                move_to=move_to,
                member_path=member.path,
                new_path=new_path,
                depth=depth,
            )
            if not placed:
                moving.append((member, new_path))
        return tuple(moving)

    def _blocked(
        self,
        *,
        folder: str,
        named: tuple[tuple[GroupedFile, str], ...],
        leaving: tuple[tuple[GroupedFile, str], ...],
        reserved: set[str],
    ) -> bool:
        moving_away = {member.path for member, _new_path in leaving}
        staying = {
            member.path
            for member, _new_path in named
            if member.path not in moving_away
        }
        occupied = set(reserved)
        occupied.update(staying)
        new_paths = tuple(new_path for _member, new_path in leaving)
        collision = FindNameCollision()
        return collision.call(
            folder=folder,
            new_paths=new_paths,
            reserved=occupied,
            moving_away=moving_away,
        )
