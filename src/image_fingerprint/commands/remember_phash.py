from image_fingerprint.protocols.compute_hash import ComputeHash
from image_fingerprint.commands.lookup_cached_photo import LookupCachedPhoto
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.remembered_phash import RememberedPhash


class RememberPhash:
    def call(self, *, path: str, compute: ComputeHash) -> RememberedPhash:
        found = LookupCachedPhoto().call(path=path)
        if found.hashes is not None and found.hashes.phash is not None:
            return RememberedPhash(fingerprint=found.hashes.phash, from_cache=True)
        fingerprint = compute(path=path)
        FingerprintCache.current().store(
            path=found.path,
            size=found.size,
            mtime_ns=found.mtime_ns,
            phash=fingerprint,
        )
        return RememberedPhash(fingerprint=fingerprint, from_cache=False)
