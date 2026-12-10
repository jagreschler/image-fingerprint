from dataclasses import dataclass

from image_fingerprint.value_objects.cached_fingerprint import CachedFingerprint


@dataclass(frozen=True)
class IndexedPhoto:
    photo: CachedFingerprint
    bits: int
    folder: str
