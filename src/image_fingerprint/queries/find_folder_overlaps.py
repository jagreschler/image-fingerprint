from pathlib import Path

from image_fingerprint.queries.match_cached_hashes import MatchCachedHashes
from image_fingerprint.queries.phash_index import HASH_HEX_LENGTH, PhashIndex
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.cached_fingerprint import CachedFingerprint
from image_fingerprint.value_objects.folder_overlap import FolderOverlap


class FindFolderOverlaps:
    def call(self, *, threshold: int) -> tuple[FolderOverlap, ...]:
        photos, bits, folders = self._present()
        index = PhashIndex(threshold=threshold)
        matcher = MatchCachedHashes()
        counts: dict[tuple[str, str], int] = {}
        for position, photo in enumerate(photos):
            folder = folders[position]
            photo_bits = bits[position]
            for other_index in index.candidates(phash=photo_bits):
                if folders[other_index] == folder:
                    continue
                distance = (photo_bits ^ bits[other_index]).bit_count()
                if distance > threshold:
                    continue
                matched = matcher.call(
                    left=photos[other_index],
                    right=photo,
                    threshold=threshold,
                    distance=distance,
                )
                if not matched:
                    continue
                pair = self._pair(left=folders[other_index], right=folder)
                counts[pair] = counts.get(pair, 0) + 1
            index.add(index=position, phash=photo_bits)
        return self._ranked(counts)

    def _present(
        self,
    ) -> tuple[tuple[CachedFingerprint, ...], tuple[int, ...], tuple[str, ...]]:
        photos = []
        bits = []
        folders = []
        for photo in FingerprintCache.current().photos():
            parsed = self._bits(photo)
            if parsed is None:
                continue
            photos.append(photo)
            bits.append(parsed)
            folders.append(str(Path(photo.path).parent))
        return tuple(photos), tuple(bits), tuple(folders)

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
