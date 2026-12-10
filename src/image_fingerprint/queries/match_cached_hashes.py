from image_fingerprint.commands.compare_fingerprints import CompareFingerprints
from image_fingerprint.commands.decide_borderline import DecideBorderline
from image_fingerprint.value_objects.cached_fingerprint import CachedFingerprint


class MatchCachedHashes:
    def __init__(self) -> None:
        self._compare = CompareFingerprints()
        self._decide = DecideBorderline()

    def call(
        self,
        *,
        left: CachedFingerprint,
        right: CachedFingerprint,
        threshold: int,
        distance: int,
    ) -> bool:
        if not self._decide.is_borderline(distance=distance, threshold=threshold):
            return distance <= threshold
        if left.dhash is None or left.ahash is None or right.dhash is None or right.ahash is None:
            return False
        try:
            dhash = self._compare.call(first=left.dhash, second=right.dhash, threshold=threshold)
            ahash = self._compare.call(first=left.ahash, second=right.ahash, threshold=threshold)
        except ValueError:
            return False
        return self._decide.call(
            phash_distance=distance,
            dhash_distance=dhash.distance,
            ahash_distance=ahash.distance,
            threshold=threshold,
        )
