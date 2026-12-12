import csv
from pathlib import Path


class ReadPlanDepth:
    def call(self, *, path: str) -> int | None:
        with Path(path).open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = reader.fieldnames or []
            if "depth" not in fieldnames:
                return None
            for record in reader:
                text = (record.get("depth") or "").strip()
                if text == "":
                    continue
                return self._depth(text)
        return None

    def _depth(self, text: str) -> int:
        try:
            depth = int(text)
        except ValueError:
            raise ValueError(text) from None
        if depth < 1:
            raise ValueError(text)
        return depth
