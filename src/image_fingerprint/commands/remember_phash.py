from collections.abc import Callable

from image_fingerprint.commands.lookup_cached_photo import LookupCachedPhoto
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache


class RememberPhash:
    def call(self, *, path: str, compute: Callable[[str], str]) -> str:
        found = LookupCachedPhoto().call(path=path)
        if found.hashes is not None and found.hashes.phash is not None:
            return found.hashes.phash
        fingerprint = compute(path)
        FingerprintCache.current().store(
            path=found.path,
            size=found.size,
            mtime_ns=found.mtime_ns,
            phash=fingerprint,
        )
        return fingerprint
