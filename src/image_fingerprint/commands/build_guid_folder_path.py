from pathlib import Path

from image_fingerprint.commands.read_filename_guid import ReadFilenameGuid


class BuildGuidFolderPath:
    def call(self, *, root: str, filename: str, depth: int) -> str:
        reader = ReadFilenameGuid()
        guid = reader.call(filename=filename)
        if guid is None or depth < 1:
            raise ValueError(filename)
        lowered = guid.lower()
        destination = Path(root).resolve()
        for length in range(1, depth + 1):
            destination = destination / lowered[:length]
        return str(destination / Path(filename).name)
