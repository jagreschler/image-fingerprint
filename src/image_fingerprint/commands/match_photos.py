from pathlib import Path

from image_fingerprint.commands.compare_fingerprints import CompareFingerprints
from image_fingerprint.commands.decide_borderline import DecideBorderline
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
        decide = DecideBorderline()
        if not decide.is_borderline(distance=comparison.distance, threshold=threshold):
            return comparison.is_match
        left_path = str(Path(folder) / left.path)
        right_path = str(Path(folder) / right.path)
        try:
            left_dhash, left_ahash = extra_hashes.call(path=left_path)
            right_dhash, right_ahash = extra_hashes.call(path=right_path)
        except (ValueError, FileNotFoundError):
            return False
        dhash_distance = compare.call(first=left_dhash, second=right_dhash).distance
        ahash_distance = compare.call(first=left_ahash, second=right_ahash).distance
        return decide.call(
            phash_distance=comparison.distance,
            dhash_distance=dhash_distance,
            ahash_distance=ahash_distance,
            threshold=threshold,
        )
