from datetime import datetime


class BuildTimestampedPath:
    def call(self, *, kind: str, now: datetime, given: str | None = None) -> str:
        if given:
            return given
        stamp = now.strftime("%Y-%m-%d-%H-%M-%S")
        return f"{kind}-{stamp}.csv"
