import re
from datetime import datetime, timedelta

_EDITED_STAMP = re.compile(
    r"^(?P<prefix>.+-edited-)"
    r"(?P<stamp>\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2})"
    r"(?P<ext>\.[^.]+)$"
)


class AdvanceEditedStamp:
    def call(self, *, filename: str) -> str | None:
        matched = _EDITED_STAMP.match(filename)
        if matched is None:
            return None
        when = datetime.strptime(matched.group("stamp"), "%Y-%m-%d-%H-%M-%S")
        later = when + timedelta(seconds=1)
        stamp = later.strftime("%Y-%m-%d-%H-%M-%S")
        return f"{matched.group('prefix')}{stamp}{matched.group('ext')}"
