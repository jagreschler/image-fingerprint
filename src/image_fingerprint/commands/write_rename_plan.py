import csv
from pathlib import Path

from image_fingerprint.value_objects.rename_plan_row import RenamePlanRow


class WriteRenamePlan:
    def call(
        self,
        *,
        rows: tuple[RenamePlanRow, ...],
        output: str,
        folder: str,
        depth: int | None = None,
    ) -> None:
        output_path = Path(output)
        stored = str(Path(folder).resolve())
        header = ["old_path", "new_path", "folder"]
        if depth is not None:
            header.append("depth")
        with output_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            for row in rows:
                values = [row.old_path, row.new_path, stored]
                if depth is not None:
                    values.append(str(depth))
                writer.writerow(values)
