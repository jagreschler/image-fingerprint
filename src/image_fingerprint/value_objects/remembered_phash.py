from dataclasses import dataclass


@dataclass(frozen=True)
class RememberedPhash:
    fingerprint: str
    from_cache: bool
