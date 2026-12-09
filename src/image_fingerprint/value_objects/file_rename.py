from dataclasses import dataclass


@dataclass(frozen=True)
class FileRename:
    old_path: str
    new_path: str
