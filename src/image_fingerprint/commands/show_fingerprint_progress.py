import time
from collections.abc import Callable
from typing import TextIO

INTERVAL = 0.1
_CLEAR = "\r\x1b[2K"


class ShowFingerprintProgress:
    def __init__(self, *, stream: TextIO, clock: Callable[[], float] | None = None) -> None:
        self._stream = stream
        self._clock = time.monotonic if clock is None else clock
        self._drawn_at: float | None = None

    def call(
        self,
        *,
        done: int,
        total: int,
        cached: int,
        finished: bool = False,
        clear: bool = False,
        force: bool = False,
    ) -> None:
        if not self._stream.isatty():
            return
        if clear:
            self._stream.write(_CLEAR)
            self._stream.flush()
            return
        now = self._clock()
        if not self._due(done=done, total=total, finished=finished, force=force, now=now):
            return
        line = f"\rFingerprinting {done:,} of {total:,} ({cached:,} from cache)"
        if finished:
            line += "\n"
        self._stream.write(line)
        self._stream.flush()
        self._drawn_at = now

    def _due(
        self,
        *,
        done: int,
        total: int,
        finished: bool,
        force: bool,
        now: float,
    ) -> bool:
        if finished or force or done == total or self._drawn_at is None:
            return True
        return now - self._drawn_at >= INTERVAL
