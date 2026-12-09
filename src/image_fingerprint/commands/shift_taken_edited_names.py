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
    ) -> tuple[tuple[GroupedFile, str], ...]:
        locator = BuildRenameDestination()
        advancer = AdvanceEditedStamp()
        claimed = set(taken)
        shifted: list[tuple[GroupedFile, str]] = []
        for member, relative_path in named:
            if relative_path == member.path:
                shifted.append((member, relative_path))
                continue
            filename = Path(relative_path).name
            if advancer.call(filename=filename) is None:
                destination = locator.call(
                    folder=folder,
                    move_to=move_to,
                    relative_path=relative_path,
                )
                claimed.add(destination)
                shifted.append((member, relative_path))
                continue
            free_path = self._free_path(
                folder=folder,
                move_to=move_to,
                relative_path=relative_path,
                claimed=claimed,
                locator=locator,
                advancer=advancer,
            )
            destination = locator.call(
                folder=folder,
                move_to=move_to,
                relative_path=free_path,
            )
            claimed.add(destination)
            shifted.append((member, free_path))
        return tuple(shifted)

    def _free_path(
        self,
        *,
        folder: str,
        move_to: str | None,
        relative_path: str,
        claimed: set[str],
        locator: BuildRenameDestination,
        advancer: AdvanceEditedStamp,
    ) -> str:
        candidate = relative_path
        destination = locator.call(
            folder=folder,
            move_to=move_to,
            relative_path=candidate,
        )
        while destination in claimed or Path(destination).exists():
            advanced = advancer.call(filename=Path(candidate).name)
            if advanced is None:
                return candidate
            candidate = self._replace_name(candidate, advanced)
            destination = locator.call(
                folder=folder,
                move_to=move_to,
                relative_path=candidate,
            )
        return candidate

    def _replace_name(self, relative_path: str, filename: str) -> str:
        parent = Path(relative_path).parent.as_posix()
        if parent == ".":
            return filename
        return f"{parent}/{filename}"
