from dataclasses import dataclass

from image_fingerprint.value_objects.cached_hashes import CachedHashes


@dataclass(frozen=True)
class CachedPhotoLookup:
    path: str
    size: int
    mtime_ns: int
    hashes: CachedHashes | None
