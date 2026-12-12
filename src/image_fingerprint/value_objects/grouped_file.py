from dataclasses import dataclass


@dataclass(frozen=True)
class GroupedFile:
    group: int
    path: str
