from datetime import datetime


class GuidList:
    def __init__(self, guids: tuple[str, ...] = ()) -> None:
        self._guids = list(guids)
        self.calls = 0

    def call(self) -> str:
        self.calls += 1
        return self._guids.pop(0)


class ModifiedTimes:
    def __init__(self, times: dict[str, datetime]) -> None:
        self._times = times

    def call(self, *, path: str) -> datetime:
        return self._times[path]
