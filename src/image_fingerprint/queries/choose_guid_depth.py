from pathlib import Path

from image_fingerprint.queries.guid_folder_depth import GuidFolderDepth
from image_fingerprint.queries.guid_jpegs_under import GuidJpegsUnder


class ChooseGuidDepth:
    def call(
        self,
        *,
        root: str,
        per_folder: int,
        folder: str,
        relative_paths: tuple[str, ...],
    ) -> int:
        listed = GuidJpegsUnder()
        counted = {Path(path) for path in listed.call(root=root)}
        base = Path(folder)
        for relative in relative_paths:
            counted.add((base / relative).resolve())
        command = GuidFolderDepth()
        return command.call(total=len(counted), per_folder=per_folder)
