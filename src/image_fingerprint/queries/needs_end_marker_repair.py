import os
from pathlib import Path

END_MARKER = b"\xff\xd9"


class NeedsEndMarkerRepair:
    def call(self, *, path: Path) -> bool:
        try:
            with path.open("rb") as handle:
                handle.seek(0, os.SEEK_END)
                if handle.tell() < 2:
                    return True
                handle.seek(-2, os.SEEK_END)
                return handle.read(2) != END_MARKER
        except OSError:
            return False
