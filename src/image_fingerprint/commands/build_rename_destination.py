from pathlib import Path

from image_fingerprint.commands.build_guid_folder_path import BuildGuidFolderPath


class BuildRenameDestination:
    def call(
        self,
        *,
        folder: str,
        move_to: str | None,
        relative_path: str,
        depth: int | None,
    ) -> str:
        if move_to is None:
            return str((Path(folder) / relative_path).resolve())
        if depth is None:
            raise ValueError(relative_path)
        builder = BuildGuidFolderPath()
        filename = Path(relative_path).name
        return builder.call(root=move_to, filename=filename, depth=depth)
