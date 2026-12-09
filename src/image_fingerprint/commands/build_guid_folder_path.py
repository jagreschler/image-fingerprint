from pathlib import Path

from image_fingerprint.commands.read_filename_guid import ReadFilenameGuid


class BuildGuidFolderPath:
    def call(self, *, root: str, filename: str) -> str:
        reader = ReadFilenameGuid()
        guid = reader.call(filename=filename)
        if guid is None:
            raise ValueError(filename)
        character = guid[0].lower()
        destination = Path(root).resolve() / character / Path(filename).name
        return str(destination)
