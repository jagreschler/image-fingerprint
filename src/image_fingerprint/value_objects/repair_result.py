from dataclasses import dataclass


@dataclass(frozen=True)
class RepairResult:
    repaired: int
    already_fine: int
    missing: tuple[str, ...]
    unreadable: tuple[str, ...]
