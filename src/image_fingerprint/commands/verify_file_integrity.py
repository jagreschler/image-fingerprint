import sys
from collections.abc import Callable
from typing import TextIO

from image_fingerprint.commands.find_missing_end_marker import FindMissingEndMarker
from image_fingerprint.presenters.fingerprint_progress import FingerprintProgress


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
        progress = FingerprintProgress(
            label="Verifying file integrity",
            stream=output,
            clock=clock,
        )
        checker = FindMissingEndMarker()
        missing: list[str] = []
        total = len(paths)
        for index, relative in enumerate(paths, start=1):
            found = checker.call(folder=folder, paths=(relative,))
            if len(found) == 1:
                missing.append(relative)
            progress.draw(done=index, total=total)
        progress.finish(done=total, total=total)
        return tuple(missing)
