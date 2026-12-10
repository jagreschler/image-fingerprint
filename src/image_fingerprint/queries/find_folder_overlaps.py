from pathlib import Path

from image_fingerprint.hash_size import HASH_HEX_LENGTH
from image_fingerprint.indexes.phash_index import PhashIndex
from image_fingerprint.queries.match_cached_hashes import MatchCachedHashes
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.cached_fingerprint import CachedFingerprint
from image_fingerprint.value_objects.folder_overlap import FolderOverlap
from image_fingerprint.value_objects.indexed_photo import IndexedPhoto


class FindFolderOverlaps:
    def call(self, *, threshold: int) -> tuple[FolderOverlap, ...]:
        photos = self._present()
        index = PhashIndex(threshold=threshold)
        matcher = MatchCachedHashes()
        counts: dict[tuple[str, str], int] = {}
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
                pair = self._pair(left=other.folder, right=photo.folder)
                counts[pair] = counts.get(pair, 0) + 1
            index.add(index=position, phash=photo.bits)
        return self._ranked(counts)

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

    def _pair(self, *, left: str, right: str) -> tuple[str, str]:
        if left <= right:
            return (left, right)
        return (right, left)

    def _ranked(self, counts: dict[tuple[str, str], int]) -> tuple[FolderOverlap, ...]:
        ranked = []
        for pair, count in counts.items():
            overlap = FolderOverlap(left=pair[0], right=pair[1], count=count)
            ranked.append(overlap)
        ranked.sort(key=lambda item: (-item.count, item.left, item.right))
        return tuple(ranked)
