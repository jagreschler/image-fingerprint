import csv
from pathlib import Path


class ReadRepairPaths:
    def call(self, *, path: str) -> tuple[str, ...]:
        csv_path = Path(path)
        if not csv_path.is_file():
            raise FileNotFoundError(path)
        names: list[str] = []
        with csv_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = reader.fieldnames or []
            if "path" not in fieldnames:
                raise ValueError(path)
            for record in reader:
                relative = record.get("path")
                if relative is None or relative == "":
                    raise ValueError(path)
                names.append(relative)
        return tuple(names)
