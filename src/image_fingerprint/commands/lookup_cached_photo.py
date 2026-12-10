from pathlib import Path

from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.cached_hashes import CachedHashes


class LookupCachedPhoto:
    def call(self, *, path: str) -> tuple[str, int, int, CachedHashes | None]:
        image_path = Path(path)
        if not image_path.is_file():
            raise FileNotFoundError(path)
        resolved = str(image_path.resolve())
        recorded = image_path.stat()
        cached = FingerprintCache.current().read(
            path=resolved,
            size=recorded.st_size,
            mtime_ns=recorded.st_mtime_ns,
        )
        return resolved, recorded.st_size, recorded.st_mtime_ns, cached
