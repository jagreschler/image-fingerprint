from collections.abc import Callable
from pathlib import Path

from image_fingerprint.commands.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.cached_hashes import CachedHashes


class RememberHashes:
    def phash(self, *, path: str, compute: Callable[[str], str]) -> str:
        cache = FingerprintCache.current()
        resolved, size, mtime_ns, cached = self._lookup(cache=cache, path=path)
        if cached is not None and cached.phash is not None:
            return cached.phash
        fingerprint = compute(path)
        cache.store(path=resolved, size=size, mtime_ns=mtime_ns, phash=fingerprint)
        return fingerprint

    def extra(
        self,
        *,
        path: str,
        compute: Callable[[str], tuple[str, str]],
    ) -> tuple[str, str]:
        cache = FingerprintCache.current()
        resolved, size, mtime_ns, cached = self._lookup(cache=cache, path=path)
        if cached is not None and cached.dhash is not None and cached.ahash is not None:
            return (cached.dhash, cached.ahash)
        difference, average = compute(path)
        cache.store(
            path=resolved,
            size=size,
            mtime_ns=mtime_ns,
            dhash=difference,
            ahash=average,
        )
        return (difference, average)

    def _lookup(
        self,
        *,
        cache: FingerprintCache,
        path: str,
    ) -> tuple[str, int, int, CachedHashes | None]:
        image_path = Path(path)
        if not image_path.is_file():
            raise FileNotFoundError(path)
        resolved = str(image_path.resolve())
        recorded = image_path.stat()
        cached = cache.read(path=resolved, size=recorded.st_size, mtime_ns=recorded.st_mtime_ns)
        return resolved, recorded.st_size, recorded.st_mtime_ns, cached
