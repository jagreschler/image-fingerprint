from pathlib import Path

from image_fingerprint.queries.guid_folder_depth import GuidFolderDepth


class ChooseGuidDepth:
    def call(
        self,
        *,
        per_folder: int,
        folder: str,
        relative_paths: tuple[str, ...],
        photos: tuple[str, ...],
    ) -> int:
        counted = {Path(path).resolve() for path in photos}
        base = Path(folder)
        for relative in relative_paths:
            counted.add((base / relative).resolve())
        command = GuidFolderDepth()
        return command.call(total=len(counted), per_folder=per_folder)
