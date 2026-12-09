import re
from pathlib import Path

_UUID = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)


class ReadFilenameGuid:
    def call(self, *, filename: str) -> str | None:
        stem = Path(filename).stem
        if _UUID.match(stem):
            return stem
        if stem.endswith("-original"):
            prefix = stem[: -len("-original")]
            if _UUID.match(prefix):
                return prefix
        edited_prefix, separator, _rest = stem.partition("-edited")
        if separator == "-edited" and _UUID.match(edited_prefix):
            return edited_prefix
        return None
