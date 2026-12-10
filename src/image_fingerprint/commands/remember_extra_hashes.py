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
        found = LookupCachedPhoto().call(path=path)
        hashes = found.hashes
        if hashes is not None and hashes.dhash is not None and hashes.ahash is not None:
            return (hashes.dhash, hashes.ahash)
        difference, average = compute(path)
        FingerprintCache.current().store(
            path=found.path,
            size=found.size,
            mtime_ns=found.mtime_ns,
            dhash=difference,
            ahash=average,
        )
        return (difference, average)
