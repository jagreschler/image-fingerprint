from pathlib import Path

from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.cached_photo_lookup import CachedPhotoLookup


class LookupCachedPhoto:
    def call(self, *, path: str) -> CachedPhotoLookup:
        image_path = Path(path)
        if not image_path.is_file():
            raise FileNotFoundError(path)
        resolved = str(image_path.resolve())
        recorded = image_path.stat()
        hashes = FingerprintCache.current().read(
            path=resolved,
            size=recorded.st_size,
            mtime_ns=recorded.st_mtime_ns,
        )
        return CachedPhotoLookup(
            path=resolved,
            size=recorded.st_size,
            mtime_ns=recorded.st_mtime_ns,
            hashes=hashes,
        )
