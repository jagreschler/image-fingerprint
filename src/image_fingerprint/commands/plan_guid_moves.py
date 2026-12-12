from pathlib import Path

from image_fingerprint.commands.build_guid_folder_path import BuildGuidFolderPath
from image_fingerprint.value_objects.file_rename import FileRename


class PlanGuidMoves:
    def call(
        self,
        *,
        folder: str,
        root: str,
        renames: tuple[FileRename, ...],
        depth: int,
    ) -> tuple[FileRename, ...]:
        builder = BuildGuidFolderPath()
        placed = []
        for rename in renames:
            source = str((Path(folder) / rename.old_path).resolve())
            destination = builder.call(root=root, filename=rename.new_path, depth=depth)
            placed.append(FileRename(old_path=source, new_path=destination))
        return tuple(placed)
