from collections.abc import Callable

from image_fingerprint.commands.lookup_cached_photo import LookupCachedPhoto
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache


class RememberExtraHashes:
    def call(
        self,
        *,
        path: str,
        compute: Callable[[str], tuple[str, str]],
    ) -> tuple[str, str]:
        resolved, size, mtime_ns, cached = LookupCachedPhoto().call(path=path)
        if cached is not None and cached.dhash is not None and cached.ahash is not None:
            return (cached.dhash, cached.ahash)
        difference, average = compute(path)
        FingerprintCache.current().store(
            path=resolved,
            size=size,
            mtime_ns=mtime_ns,
            dhash=difference,
            ahash=average,
        )
        return (difference, average)
