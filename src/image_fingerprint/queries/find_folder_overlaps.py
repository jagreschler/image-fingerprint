from pathlib import Path

from image_fingerprint.hash_size import HASH_HEX_LENGTH
from image_fingerprint.indexes.phash_index import PhashIndex
from image_fingerprint.queries.match_cached_hashes import MatchCachedHashes
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.cached_fingerprint import CachedFingerprint
from image_fingerprint.value_objects.duplicate_pair import DuplicatePair
from image_fingerprint.value_objects.indexed_photo import IndexedPhoto


class FindFolderOverlaps:
    def call(self, *, threshold: int) -> tuple[DuplicatePair, ...]:
        photos = self._present()
        index = PhashIndex(threshold=threshold)
        matcher = MatchCachedHashes()
        found: list[DuplicatePair] = []
        for position, photo in enumerate(photos):
            for other_index in index.candidates(phash=photo.bits):
                other = photos[other_index]
                if other.folder == photo.folder:
                    continue
                distance = (photo.bits ^ other.bits).bit_count()
                if distance > threshold:
                    continue
                matched = matcher.call(
                    left=other.photo,
                    right=photo.photo,
                    threshold=threshold,
                    distance=distance,
                )
                if not matched:
                    continue
                found.append(self._pair(left=other, right=photo, distance=distance))
            index.add(index=position, phash=photo.bits)
        return tuple(found)

    def _present(self) -> tuple[IndexedPhoto, ...]:
        kept = []
        for photo in FingerprintCache.current().photos():
            parsed = self._bits(photo)
            if parsed is None:
                continue
            kept.append(
                IndexedPhoto(
                    photo=photo,
                    bits=parsed,
                    folder=str(Path(photo.path).parent),
                )
            )
        return tuple(kept)

    def _bits(self, photo: CachedFingerprint) -> int | None:
        if not Path(photo.path).is_file():
            return None
        if len(photo.phash) != HASH_HEX_LENGTH:
            return None
        try:
            return int(photo.phash, 16)
        except ValueError:
            return None

    def _pair(
        self,
        *,
        left: IndexedPhoto,
        right: IndexedPhoto,
        distance: int,
    ) -> DuplicatePair:
        if left.folder <= right.folder:
            first = left
            second = right
        else:
            first = right
            second = left
        return DuplicatePair(
            left_path=first.photo.path,
            right_path=second.photo.path,
            left_folder=first.folder,
            right_folder=second.folder,
            distance=distance,
        )
