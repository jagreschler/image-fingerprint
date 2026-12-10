from collections.abc import Callable

from image_fingerprint.commands.lookup_cached_photo import LookupCachedPhoto
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache


class RememberPhash:
    def call(self, *, path: str, compute: Callable[[str], str]) -> str:
        resolved, size, mtime_ns, cached = LookupCachedPhoto().call(path=path)
        if cached is not None and cached.phash is not None:
            return cached.phash
        fingerprint = compute(path)
        FingerprintCache.current().store(
            path=resolved,
            size=size,
            mtime_ns=mtime_ns,
            phash=fingerprint,
        )
        return fingerprint
