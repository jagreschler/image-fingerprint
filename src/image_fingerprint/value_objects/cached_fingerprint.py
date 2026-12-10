from dataclasses import dataclass


@dataclass(frozen=True)
class CachedFingerprint:
    path: str
    phash: str
    dhash: str | None
    ahash: str | None
