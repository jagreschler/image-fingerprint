import sys
from collections.abc import Callable
from pathlib import Path
from typing import TextIO

from image_fingerprint.presenters.count_progress import CountProgress
from image_fingerprint.queries.has_end_marker import HasEndMarker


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
        checker = HasEndMarker()
        root = Path(folder)
        missing: list[str] = []
        total = len(paths)
        for index, relative in enumerate(paths, start=1):
            has_marker = checker.call(path=root / relative)
            if not has_marker:
                missing.append(relative)
            progress.draw(done=index, total=total, cached=None)
        progress.finish(done=total, total=total, cached=None)
        return tuple(missing)
