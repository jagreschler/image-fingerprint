from pathlib import Path

from image_fingerprint.commands.list_jpeg_files import ListJpegFiles
from image_fingerprint.commands.read_filename_guid import ReadFilenameGuid
from image_fingerprint.queries.guid_folder_depth import GuidFolderDepth


class ChooseGuidDepth:
    def call(
        self,
        *,
        root: str,
        per_folder: int,
        folder: str,
        relative_paths: tuple[str, ...],
    ) -> int:
        counted = self._existing(root=root)
        base = Path(folder)
        for relative in relative_paths:
            full = (base / relative).resolve()
            counted.add(full)
        command = GuidFolderDepth()
        return command.call(total=len(counted), per_folder=per_folder)

    def _existing(self, *, root: str) -> set[Path]:
        lister = ListJpegFiles()
        try:
            relatives = lister.call(folder=root)
        except FileNotFoundError:
            return set()
        reader = ReadFilenameGuid()
        found: set[Path] = set()
        base = Path(root)
        for relative in relatives:
            if reader.call(filename=relative) is None:
                continue
            found.add((base / relative).resolve())
        return found
