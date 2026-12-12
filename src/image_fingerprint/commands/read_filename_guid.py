import re
from pathlib import Path

_LEADING_GUID = re.compile(
    r"^([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12})(?=$|-)"
)


class ReadFilenameGuid:
    def call(self, *, filename: str) -> str | None:
        stem = Path(filename).stem
        match = _LEADING_GUID.match(stem)
        if match is None:
            return None
        return match.group(1)
