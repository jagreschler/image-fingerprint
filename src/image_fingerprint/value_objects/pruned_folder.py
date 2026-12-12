from dataclasses import dataclass


@dataclass(frozen=True)
class PrunedFolder:
    folder: str
    count: int
