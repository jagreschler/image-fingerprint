from pathlib import Path

from image_fingerprint.commands.build_rename_destination import BuildRenameDestination


class FileAlreadyPlaced:
    def call(
        self,
        *,
        folder: str,
        move_to: str | None,
        member_path: str,
        new_path: str,
        depth: int | None,
    ) -> bool:
        if new_path != member_path:
            return False
        if move_to is None:
            return True
        locator = BuildRenameDestination()
        destination = locator.call(
            folder=folder,
            move_to=move_to,
            relative_path=member_path,
            depth=depth,
        )
        current = (Path(folder) / member_path).resolve()
        return current == Path(destination)
