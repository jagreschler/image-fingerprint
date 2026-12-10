from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD

BORDERLINE_START = 7


class DecideBorderline:
    def call(
        self,
        *,
        phash_distance: int,
        dhash_distance: int,
        ahash_distance: int,
        threshold: int = DEFAULT_THRESHOLD,
    ) -> bool:
        if phash_distance > threshold:
            return False
        in_band = BORDERLINE_START <= phash_distance <= DEFAULT_THRESHOLD
        if not in_band:
            return True
        total = phash_distance + dhash_distance + ahash_distance
        return total < threshold * 3
