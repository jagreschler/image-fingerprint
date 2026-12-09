import csv
from pathlib import Path

from image_fingerprint.value_objects.file_rename import FileRename


class ReadFileRenames:
    def call(self, *, path: str) -> tuple[FileRename, ...]:
        csv_path = Path(path)
        if not csv_path.is_file():
            raise FileNotFoundError(path)
        renames = []
        with csv_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = reader.fieldnames or []
            if "old_path" not in fieldnames or "new_path" not in fieldnames:
                raise ValueError(path)
            for record in reader:
                old_path = record.get("old_path")
                new_path = record.get("new_path")
                if old_path is None or new_path is None or old_path == "" or new_path == "":
                    raise ValueError(path)
                renames.append(FileRename(old_path=old_path, new_path=new_path))
        return tuple(renames)
