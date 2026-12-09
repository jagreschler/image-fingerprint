from dataclasses import dataclass


@dataclass(frozen=True)
class FingerprintComparison:
    distance: int
    is_match: bool
