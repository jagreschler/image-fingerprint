import time
from collections.abc import Callable
from typing import TextIO

INTERVAL = 0.1
_CLEAR = "\r\x1b[2K"


class FingerprintProgress:
    def __init__(
        self,
        *,
        label: str,
        stream: TextIO,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._label = label
        self._stream = stream
        self._clock = time.monotonic if clock is None else clock
        self._drawn_at: float | None = None

    def draw(self, *, done: int, total: int, cached: int | None = None) -> None:
        if not self._visible():
            return
        now = self._clock()
        if not self._due(done=done, total=total, now=now):
            return
        self._paint(done=done, total=total, cached=cached, finished=False, now=now)

    def clear(self) -> None:
        if not self._visible():
            return
        self._stream.write(_CLEAR)
        self._stream.flush()

    def redraw(self, *, done: int, total: int, cached: int | None = None) -> None:
        if not self._visible():
            return
        self._paint(done=done, total=total, cached=cached, finished=False, now=self._clock())

    def finish(self, *, done: int, total: int, cached: int | None = None) -> None:
        if not self._visible() or total == 0:
            return
        self._paint(done=done, total=total, cached=cached, finished=True, now=self._clock())

    def _visible(self) -> bool:
        return self._stream.isatty()

    def _due(self, *, done: int, total: int, now: float) -> bool:
        if done == total or self._drawn_at is None:
            return True
        return now - self._drawn_at >= INTERVAL

    def _paint(
        self,
        *,
        done: int,
        total: int,
        cached: int | None,
        finished: bool,
        now: float,
    ) -> None:
        line = f"\r{self._label} {done:,} of {total:,}"
        if cached is not None:
            line += f" ({cached:,} from cache)"
        if finished:
            line += "\n"
        self._stream.write(line)
        self._stream.flush()
        self._drawn_at = now
