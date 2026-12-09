from datetime import datetime
from pathlib import Path


class ReadModifiedTime:
    def call(self, *, path: str) -> datetime:
        timestamp = Path(path).stat().st_mtime
        return datetime.fromtimestamp(timestamp)
