from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD

BORDERLINE_WIDTH = 2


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
        if not self.is_borderline(distance=phash_distance, threshold=threshold):
            return True
        total = phash_distance + dhash_distance + ahash_distance
        return total < threshold * 3

    def is_borderline(self, *, distance: int, threshold: int) -> bool:
        band_start = threshold - BORDERLINE_WIDTH + 1
        return band_start <= distance <= threshold
