import csv
from pathlib import Path


class ReadCsvFolder:
    def call(self, *, path: str) -> str | None:
        csv_path = Path(path)
        if not csv_path.is_file():
            raise FileNotFoundError(path)
        with csv_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = reader.fieldnames or []
            if "folder" not in fieldnames:
                return None
            for record in reader:
                stored = record.get("folder")
                if stored:
                    return stored
        return None
