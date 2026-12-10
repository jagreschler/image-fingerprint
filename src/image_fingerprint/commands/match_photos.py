from pathlib import Path

from image_fingerprint.commands.compare_fingerprints import (
    DEFAULT_THRESHOLD,
    CompareFingerprints,
)
from image_fingerprint.commands.decide_borderline import BORDERLINE_START, DecideBorderline
from image_fingerprint.commands.fingerprint_extra_hashes import FingerprintExtraHashes
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint


class MatchPhotos:
    def call(
        self,
        *,
        left: PhotoFingerprint,
        right: PhotoFingerprint,
        folder: str,
        threshold: int,
        extra_hashes: FingerprintExtraHashes,
    ) -> bool:
        compare = CompareFingerprints()
        comparison = compare.call(
            first=left.fingerprint,
            second=right.fingerprint,
            threshold=threshold,
        )
        if comparison.distance > threshold:
            return False
        in_band = BORDERLINE_START <= comparison.distance <= DEFAULT_THRESHOLD
        if not in_band:
            return True
        left_path = str(Path(folder) / left.path)
        right_path = str(Path(folder) / right.path)
        left_dhash, left_ahash = extra_hashes.call(path=left_path)
        right_dhash, right_ahash = extra_hashes.call(path=right_path)
        dhash_distance = compare.call(first=left_dhash, second=right_dhash).distance
        ahash_distance = compare.call(first=left_ahash, second=right_ahash).distance
        decide = DecideBorderline()
        return decide.call(
            phash_distance=comparison.distance,
            dhash_distance=dhash_distance,
            ahash_distance=ahash_distance,
            threshold=threshold,
        )
