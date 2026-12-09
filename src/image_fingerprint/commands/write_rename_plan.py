import csv
from pathlib import Path

from image_fingerprint.value_objects.rename_plan_row import RenamePlanRow


class WriteRenamePlan:
    def call(self, *, rows: tuple[RenamePlanRow, ...], output: str) -> None:
        output_path = Path(output)
        with output_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["old_path", "new_path"])
            for row in rows:
                writer.writerow([row.old_path, row.new_path])
