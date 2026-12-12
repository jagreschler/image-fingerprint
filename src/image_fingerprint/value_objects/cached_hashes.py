from dataclasses import dataclass


@dataclass(frozen=True)
class CachedHashes:
    phash: str | None
    dhash: str | None
    ahash: str | None
