import os
from pathlib import Path


class FindCommonParent:
    def call(self, *, folders: tuple[str, ...]) -> str:
        resolved = tuple(str(Path(folder).resolve()) for folder in folders)
        return os.path.commonpath(resolved)
