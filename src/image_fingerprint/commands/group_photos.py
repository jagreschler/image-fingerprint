import sys
from collections.abc import Callable
from typing import TextIO

from image_fingerprint.commands.compare_fingerprints import (
    DEFAULT_THRESHOLD,
    FINGERPRINT_LENGTH,
    HEX_CHARACTERS,
)
from image_fingerprint.commands.fingerprint_extra_hashes import FingerprintExtraHashes
from image_fingerprint.commands.match_photos import MatchPhotos
from image_fingerprint.indexes.phash_index import PhashIndex
from image_fingerprint.presenters.count_progress import CountProgress
from image_fingerprint.value_objects.grouped_photo import GroupedPhoto
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint


class GroupPhotos:
    def call(
        self,
        *,
        photos: tuple[PhotoFingerprint, ...],
        folder: str,
        threshold: int = DEFAULT_THRESHOLD,
        stream: TextIO | None = None,
        clock: Callable[[], float] | None = None,
    ) -> tuple[GroupedPhoto, ...]:
        ordered = tuple(sorted(photos, key=lambda photo: photo.path))
        parent = list(range(len(ordered)))
        bits = []
        for photo in ordered:
            bits.append(self._bits(photo.fingerprint))
        self._connect(
            ordered=ordered,
            bits=tuple(bits),
            parent=parent,
            folder=folder,
            threshold=threshold,
            stream=stream,
            clock=clock,
        )
        return self._rows(ordered, parent)

    def _bits(self, fingerprint: str) -> int:
        characters = set(fingerprint)
        if len(fingerprint) != FINGERPRINT_LENGTH or not characters <= HEX_CHARACTERS:
            raise ValueError(fingerprint)
        return int(fingerprint, 16)

    def _connect(
        self,
        *,
        ordered: tuple[PhotoFingerprint, ...],
        bits: tuple[int, ...],
        parent: list[int],
        folder: str,
        threshold: int,
        stream: TextIO | None,
        clock: Callable[[], float] | None,
    ) -> None:
        output = sys.stderr if stream is None else stream
        progress = CountProgress(label="Grouping", stream=output, clock=clock)
        index = PhashIndex(threshold=threshold)
        matcher = MatchPhotos()
        extra_hashes = FingerprintExtraHashes()
        total = len(ordered)
        for position, photo in enumerate(ordered):
            self._candidates(
                index=index,
                matcher=matcher,
                extra_hashes=extra_hashes,
                ordered=ordered,
                bits=bits,
                parent=parent,
                position=position,
                photo=photo,
                folder=folder,
                threshold=threshold,
            )
            index.add(index=position, phash=bits[position])
            progress.draw(done=position + 1, total=total, cached=None)
        progress.finish(done=total, total=total, cached=None)

    def _candidates(
        self,
        *,
        index: PhashIndex,
        matcher: MatchPhotos,
        extra_hashes: FingerprintExtraHashes,
        ordered: tuple[PhotoFingerprint, ...],
        bits: tuple[int, ...],
        parent: list[int],
        position: int,
        photo: PhotoFingerprint,
        folder: str,
        threshold: int,
    ) -> None:
        left_bits = bits[position]
        for other_index in index.candidates(phash=left_bits):
            difference = left_bits ^ bits[other_index]
            distance = difference.bit_count()
            if distance > threshold:
                continue
            matched = matcher.call(
                left=ordered[other_index],
                right=photo,
                folder=folder,
                threshold=threshold,
                extra_hashes=extra_hashes,
            )
            if not matched:
                continue
            self._join(parent, other_index, position)

    def _join(self, parent: list[int], left: int, right: int) -> None:
        left_root = self._root(parent, left)
        right_root = self._root(parent, right)
        if left_root == right_root:
            return
        if left_root < right_root:
            parent[right_root] = left_root
            return
        parent[left_root] = right_root

    def _root(self, parent: list[int], index: int) -> int:
        current = index
        while parent[current] != current:
            current = parent[current]
        return current

    def _rows(
        self,
        photos: tuple[PhotoFingerprint, ...],
        parent: list[int],
    ) -> tuple[GroupedPhoto, ...]:
        group_for_root: dict[int, int] = {}
        rows = []
        next_group = 1
        for index, photo in enumerate(photos):
            root = self._root(parent, index)
            group = group_for_root.get(root)
            if group is None:
                group = next_group
                group_for_root[root] = group
                next_group += 1
            row = GroupedPhoto(group=group, path=photo.path, fingerprint=photo.fingerprint)
            rows.append(row)
        return tuple(rows)
