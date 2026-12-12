from pathlib import Path

from image_fingerprint.commands.list_jpeg_files import ListJpegFiles
from image_fingerprint.commands.read_filename_guid import ReadFilenameGuid


class FindJpegsWithGuidPrefix:
    def call(self, *, root: str) -> tuple[str, ...]:
        lister = ListJpegFiles()
        try:
            relatives = lister.call(folder=root)
        except FileNotFoundError:
            return ()
        reader = ReadFilenameGuid()
        base = Path(root)
        found: list[str] = []
        for relative in relatives:
            if reader.call(filename=relative) is None:
                continue
            found.append(str((base / relative).resolve()))
        found.sort()
        return tuple(found)
