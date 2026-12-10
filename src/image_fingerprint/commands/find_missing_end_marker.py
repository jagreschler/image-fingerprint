from pathlib import Path

from image_fingerprint.queries.has_end_marker import HasEndMarker


class FindMissingEndMarker:
    def call(self, *, folder: str, paths: tuple[str, ...]) -> tuple[str, ...]:
        root = Path(folder)
        checker = HasEndMarker()
        missing: list[str] = []
        for relative in paths:
            has_marker = checker.call(path=root / relative)
            if not has_marker:
                missing.append(relative)
        return tuple(missing)
