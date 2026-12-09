from pathlib import Path

from image_fingerprint.commands.advance_edited_stamp import AdvanceEditedStamp
from image_fingerprint.commands.build_guid_folder_path import BuildGuidFolderPath
from image_fingerprint.value_objects.grouped_file import GroupedFile


class ShiftTakenEditedNames:
    def call(
        self,
        *,
        root: str,
        named: tuple[tuple[GroupedFile, str], ...],
        taken: set[str],
    ) -> tuple[tuple[GroupedFile, str], ...]:
        builder = BuildGuidFolderPath()
        advancer = AdvanceEditedStamp()
        claimed = set(taken)
        shifted: list[tuple[GroupedFile, str]] = []
        for member, relative_path in named:
            if relative_path == member.path:
                shifted.append((member, relative_path))
                continue
            filename = Path(relative_path).name
            if advancer.call(filename=filename) is None:
                destination = builder.call(root=root, filename=filename)
                claimed.add(destination)
                shifted.append((member, relative_path))
                continue
            free_name = self._free_name(
                root=root,
                filename=filename,
                claimed=claimed,
                builder=builder,
                advancer=advancer,
            )
            destination = builder.call(root=root, filename=free_name)
            claimed.add(destination)
            shifted.append((member, self._replace_name(relative_path, free_name)))
        return tuple(shifted)

    def _free_name(
        self,
        *,
        root: str,
        filename: str,
        claimed: set[str],
        builder: BuildGuidFolderPath,
        advancer: AdvanceEditedStamp,
    ) -> str:
        candidate = filename
        destination = builder.call(root=root, filename=candidate)
        while destination in claimed or Path(destination).exists():
            advanced = advancer.call(filename=candidate)
            if advanced is None:
                return candidate
            candidate = advanced
            destination = builder.call(root=root, filename=candidate)
        return candidate

    def _replace_name(self, relative_path: str, filename: str) -> str:
        parent = Path(relative_path).parent.as_posix()
        if parent == ".":
            return filename
        return f"{parent}/{filename}"
