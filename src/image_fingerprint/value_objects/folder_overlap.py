from dataclasses import dataclass


@dataclass(frozen=True)
class FolderOverlap:
    left: str
    right: str
    count: int
