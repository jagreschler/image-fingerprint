from pathlib import Path

from image_fingerprint.commands.advance_edited_stamp import AdvanceEditedStamp
from image_fingerprint.commands.build_rename_destination import BuildRenameDestination
from image_fingerprint.value_objects.grouped_file import GroupedFile


class ShiftTakenEditedNames:
    def call(
        self,
        *,
        folder: str,
        move_to: str | None,
        named: tuple[tuple[GroupedFile, str], ...],
        taken: set[str],
        depth: int | None,
    ) -> tuple[tuple[GroupedFile, str], ...]:
        locator = BuildRenameDestination()
        advancer = AdvanceEditedStamp()
        claimed = set(taken)
        shifted: list[tuple[GroupedFile, str]] = []
        keepers = [
            (member, relative_path)
            for member, relative_path in named
            if relative_path == member.path
        ]
        changers = [
            (member, relative_path)
            for member, relative_path in named
            if relative_path != member.path
        ]
        for member, relative_path in keepers:
            self._claim(
                folder=folder,
                move_to=move_to,
                relative_path=relative_path,
                claimed=claimed,
                locator=locator,
                depth=depth,
            )
            shifted.append((member, relative_path))
        for member, relative_path in changers:
            filename = Path(relative_path).name
            if advancer.call(filename=filename) is None:
                self._claim(
                    folder=folder,
                    move_to=move_to,
                    relative_path=relative_path,
                    claimed=claimed,
                    locator=locator,
                    depth=depth,
                )
                shifted.append((member, relative_path))
                continue
            current = str((Path(folder) / member.path).resolve())
            free_path = self._free_path(
                folder=folder,
                move_to=move_to,
                relative_path=relative_path,
                claimed=claimed,
                current=current,
                locator=locator,
                advancer=advancer,
                depth=depth,
            )
            self._claim(
                folder=folder,
                move_to=move_to,
                relative_path=free_path,
                claimed=claimed,
                locator=locator,
                depth=depth,
            )
            shifted.append((member, free_path))
        return tuple(shifted)

    def _claim(
        self,
        *,
        folder: str,
        move_to: str | None,
        relative_path: str,
        claimed: set[str],
        locator: BuildRenameDestination,
        depth: int | None,
    ) -> None:
        destination = locator.call(
            folder=folder,
            move_to=move_to,
            relative_path=relative_path,
            depth=depth,
        )
        claimed.add(destination)

    def _free_path(
        self,
        *,
        folder: str,
        move_to: str | None,
        relative_path: str,
        claimed: set[str],
        current: str,
        locator: BuildRenameDestination,
        advancer: AdvanceEditedStamp,
        depth: int | None,
    ) -> str:
        candidate = relative_path
        destination = locator.call(
            folder=folder,
            move_to=move_to,
            relative_path=candidate,
            depth=depth,
        )
        while destination in claimed or self._blocks(destination, current):
            advanced = advancer.call(filename=Path(candidate).name)
            if advanced is None:
                return candidate
            candidate = self._replace_name(candidate, advanced)
            destination = locator.call(
                folder=folder,
                move_to=move_to,
                relative_path=candidate,
                depth=depth,
            )
        return candidate

    def _blocks(self, destination: str, current: str) -> bool:
        path = Path(destination)
        if not path.exists():
            return False
        return path.resolve() != Path(current)

    def _replace_name(self, relative_path: str, filename: str) -> str:
        parent = Path(relative_path).parent.as_posix()
        if parent == ".":
            return filename
        return f"{parent}/{filename}"
