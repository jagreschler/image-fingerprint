from image_fingerprint.commands.compare_fingerprints import CompareFingerprints
from image_fingerprint.commands.decide_borderline import DecideBorderline
from image_fingerprint.value_objects.cached_fingerprint import CachedFingerprint


class MatchCachedHashes:
    def call(
        self,
        *,
        left: CachedFingerprint,
        right: CachedFingerprint,
        threshold: int,
    ) -> bool:
        compare = CompareFingerprints()
        decide = DecideBorderline()
        try:
            comparison = compare.call(first=left.phash, second=right.phash, threshold=threshold)
        except ValueError:
            return False
        if not decide.is_borderline(distance=comparison.distance, threshold=threshold):
            return comparison.is_match
        if left.dhash is None or left.ahash is None or right.dhash is None or right.ahash is None:
            return False
        try:
            dhash = compare.call(first=left.dhash, second=right.dhash, threshold=threshold)
            ahash = compare.call(first=left.ahash, second=right.ahash, threshold=threshold)
        except ValueError:
            return False
        return decide.call(
            phash_distance=comparison.distance,
            dhash_distance=dhash.distance,
            ahash_distance=ahash.distance,
            threshold=threshold,
        )
