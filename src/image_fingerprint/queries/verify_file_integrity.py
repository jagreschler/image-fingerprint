import sys
from collections.abc import Callable
from pathlib import Path
from typing import TextIO

from image_fingerprint.presenters.count_progress import CountProgress
from image_fingerprint.queries.needs_end_marker_repair import NeedsEndMarkerRepair


class VerifyFileIntegrity:
    def call(
        self,
        *,
        folder: str,
        paths: tuple[str, ...],
        stream: TextIO | None = None,
        clock: Callable[[], float] | None = None,
    ) -> tuple[str, ...]:
        output = sys.stderr if stream is None else stream
        progress = CountProgress(
            label="Verifying file integrity",
            stream=output,
            clock=clock,
        )
        checker = NeedsEndMarkerRepair()
        root = Path(folder)
        missing: list[str] = []
        total = len(paths)
        for index, relative in enumerate(paths, start=1):
            try:
                needs_repair = checker.call(path=root / relative)
            except OSError:
                needs_repair = False
            if needs_repair:
                missing.append(relative)
            progress.draw(done=index, total=total, cached=None)
        progress.finish(done=total, total=total, cached=None)
        return tuple(missing)
