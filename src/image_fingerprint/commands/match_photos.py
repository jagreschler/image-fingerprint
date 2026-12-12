from pathlib import Path

from image_fingerprint.commands.compare_fingerprints import CompareFingerprints
from image_fingerprint.commands.decide_borderline import DecideBorderline
from image_fingerprint.commands.fingerprint_extra_hashes import FingerprintExtraHashes
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint


class MatchPhotos:
    def __init__(self) -> None:
        self._compare = CompareFingerprints()
        self._decide = DecideBorderline()

    def call(
        self,
        *,
        left: PhotoFingerprint,
        right: PhotoFingerprint,
        folder: str,
        threshold: int,
        extra_hashes: FingerprintExtraHashes,
    ) -> bool:
        comparison = self._compare.call(
            first=left.fingerprint,
            second=right.fingerprint,
            threshold=threshold,
        )
        if not self._decide.is_borderline(distance=comparison.distance, threshold=threshold):
            return comparison.is_match
        left_path = str(Path(folder) / left.path)
        right_path = str(Path(folder) / right.path)
        try:
            left_dhash, left_ahash = extra_hashes.call(path=left_path)
            right_dhash, right_ahash = extra_hashes.call(path=right_path)
        except (ValueError, FileNotFoundError):
            return False
        dhash = self._compare.call(first=left_dhash, second=right_dhash)
        ahash = self._compare.call(first=left_ahash, second=right_ahash)
        return self._decide.call(
            phash_distance=comparison.distance,
            dhash_distance=dhash.distance,
            ahash_distance=ahash.distance,
            threshold=threshold,
        )
