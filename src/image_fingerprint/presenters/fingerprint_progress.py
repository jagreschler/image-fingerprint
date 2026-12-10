import time
from collections.abc import Callable
from typing import TextIO

INTERVAL = 0.1
_CLEAR = "\r\x1b[2K"


class FingerprintProgress:
    def __init__(self, *, stream: TextIO, clock: Callable[[], float] | None = None) -> None:
        self._stream = stream
        self._clock = time.monotonic if clock is None else clock
        self._drawn_at: float | None = None
        self._done = 0
        self._total = 0
        self._cached = 0

    def draw(self, *, done: int, total: int, cached: int) -> None:
        self._remember(done=done, total=total, cached=cached)
        if not self._visible():
            return
        now = self._clock()
        if not self._due(done=done, total=total, now=now):
            return
        self._paint(finished=False, now=now)

    def clear(self) -> None:
        if not self._visible():
            return
        self._stream.write(_CLEAR)
        self._stream.flush()

    def redraw(self) -> None:
        if not self._visible():
            return
        self._paint(finished=False, now=self._clock())

    def finish(self) -> None:
        if not self._visible() or self._total == 0:
            return
        self._paint(finished=True, now=self._clock())

    def _remember(self, *, done: int, total: int, cached: int) -> None:
        self._done = done
        self._total = total
        self._cached = cached

    def _visible(self) -> bool:
        return self._stream.isatty()

    def _due(self, *, done: int, total: int, now: float) -> bool:
        if done == total or self._drawn_at is None:
            return True
        return now - self._drawn_at >= INTERVAL

    def _paint(self, *, finished: bool, now: float) -> None:
        line = f"\rFingerprinting {self._done:,} of {self._total:,} ({self._cached:,} from cache)"
        if finished:
            line += "\n"
        self._stream.write(line)
        self._stream.flush()
        self._drawn_at = now
