from datetime import datetime


class BuildTimestampedPath:
    def call(
        self,
        *,
        kind: str,
        given: str | None = None,
        now: datetime | None = None,
        suffix: str = ".csv",
    ) -> str:
        if given:
            return given
        when = now or datetime.now()
        stamp = when.strftime("%Y-%m-%d-%H-%M-%S")
        return f"{kind}-{stamp}{suffix}"
