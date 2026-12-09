from dataclasses import dataclass


@dataclass(frozen=True)
class GroupedPhoto:
    group: int
    path: str
    fingerprint: str
