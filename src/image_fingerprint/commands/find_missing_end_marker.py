import os
from pathlib import Path

_END_MARKER = b"\xff\xd9"


class FindMissingEndMarker:
    def call(self, *, folder: str, paths: tuple[str, ...]) -> tuple[str, ...]:
        root = Path(folder)
        missing: list[str] = []
        for relative in paths:
            if self._missing(root / relative):
                missing.append(relative)
        return tuple(missing)

    def _missing(self, path: Path) -> bool:
        try:
            with path.open("rb") as handle:
                handle.seek(0, os.SEEK_END)
                if handle.tell() < 2:
                    return True
                handle.seek(-2, os.SEEK_END)
                return handle.read(2) != _END_MARKER
        except OSError:
            return False
