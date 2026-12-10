from dataclasses import dataclass


@dataclass(frozen=True)
class DuplicatePair:
    left_path: str
    right_path: str
    left_folder: str
    right_folder: str
    distance: int
