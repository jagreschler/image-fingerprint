from pathlib import Path

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.queries.band_phash import BandPhash
from image_fingerprint.queries.match_cached_hashes import MatchCachedHashes
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.cached_fingerprint import CachedFingerprint
from image_fingerprint.value_objects.folder_overlap import FolderOverlap


class FindFolderOverlaps:
    def call(self, *, threshold: int = DEFAULT_THRESHOLD) -> tuple[FolderOverlap, ...]:
        photos = self._present()
        counts: dict[tuple[str, str], int] = {}
        buckets: dict[tuple[int, int], list[int]] = {}
        bands = BandPhash()
        matcher = MatchCachedHashes()
        for index, photo in enumerate(photos):
            self._count(
                photo=photo,
                photos=photos,
                buckets=buckets,
                counts=counts,
                threshold=threshold,
                bands=bands,
                matcher=matcher,
            )
            self._add(phash=photo.phash, index=index, buckets=buckets, threshold=threshold, bands=bands)
        return self._ranked(counts)

    def _present(self) -> tuple[CachedFingerprint, ...]:
        stored = FingerprintCache.current().photos()
        kept = []
        for photo in stored:
            if self._usable(photo):
                kept.append(photo)
        return tuple(kept)

    def _usable(self, photo: CachedFingerprint) -> bool:
        if not Path(photo.path).is_file():
            return False
        if len(photo.phash) != 16:
            return False
        try:
            int(photo.phash, 16)
        except ValueError:
            return False
        return True

    def _count(
        self,
        *,
        photo: CachedFingerprint,
        photos: tuple[CachedFingerprint, ...],
        buckets: dict[tuple[int, int], list[int]],
        counts: dict[tuple[str, str], int],
        threshold: int,
        bands: BandPhash,
        matcher: MatchCachedHashes,
    ) -> None:
        seen: set[int] = set()
        folder = str(Path(photo.path).parent)
        keys = bands.call(phash=photo.phash, threshold=threshold)
        for key in keys:
            earlier = buckets.get(key)
            if earlier is None:
                continue
            for other_index in earlier:
                if other_index in seen:
                    continue
                seen.add(other_index)
                other = photos[other_index]
                other_folder = str(Path(other.path).parent)
                if other_folder == folder:
                    continue
                matched = matcher.call(left=other, right=photo, threshold=threshold)
                if not matched:
                    continue
                pair = self._pair(left=other_folder, right=folder)
                counts[pair] = counts.get(pair, 0) + 1

    def _add(
        self,
        *,
        phash: str,
        index: int,
        buckets: dict[tuple[int, int], list[int]],
        threshold: int,
        bands: BandPhash,
    ) -> None:
        keys = bands.call(phash=phash, threshold=threshold)
        for key in keys:
            entries = buckets.get(key)
            if entries is None:
                entries = []
                buckets[key] = entries
            entries.append(index)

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
