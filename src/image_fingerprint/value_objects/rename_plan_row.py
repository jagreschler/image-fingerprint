from dataclasses import dataclass


@dataclass(frozen=True)
class RenamePlanRow:
    old_path: str
    new_path: str
    group: int
