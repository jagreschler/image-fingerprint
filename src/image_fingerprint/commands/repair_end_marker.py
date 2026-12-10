import os
from pathlib import Path

from image_fingerprint.commands.find_missing_end_marker import FindMissingEndMarker
from image_fingerprint.queries.has_end_marker import END_MARKER


class RepairEndMarker:
    def call(
        self,
        *,
        folder: str,
        paths: tuple[str, ...],
    ) -> tuple[int, int, tuple[str, ...]]:
        checker = FindMissingEndMarker()
        root = Path(folder)
        repaired = 0
        already_fine = 0
        missing: list[str] = []
        for relative in paths:
            full = root / relative
            if not full.is_file():
                missing.append(relative)
                continue
            needs = checker.call(folder=folder, paths=(relative,))
            if len(needs) == 0:
                already_fine += 1
                continue
            recorded = full.stat()
            with full.open("ab") as handle:
                handle.write(END_MARKER)
            os.utime(full, ns=(recorded.st_atime_ns, recorded.st_mtime_ns))
            repaired += 1
        return repaired, already_fine, tuple(missing)
