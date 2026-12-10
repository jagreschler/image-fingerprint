import sys
from collections.abc import Callable
from typing import TextIO

from image_fingerprint.commands.fingerprint_extra_hashes import FingerprintExtraHashes
from image_fingerprint.commands.match_photos import MatchPhotos
from image_fingerprint.groups.photo_groups import PhotoGroups
from image_fingerprint.indexes.phash_index import PhashIndex
from image_fingerprint.presenters.count_progress import CountProgress
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint


class ConnectPhotoGroups:
    def __init__(
        self,
        *,
        ordered: tuple[PhotoFingerprint, ...],
        bits: tuple[int, ...],
        groups: PhotoGroups,
        folder: str,
        threshold: int,
    ) -> None:
        self._ordered = ordered
        self._bits = bits
        self._groups = groups
        self._folder = folder
        self._threshold = threshold
        self._index = PhashIndex(threshold=threshold)
        self._matcher = MatchPhotos()
        self._extra_hashes = FingerprintExtraHashes()

    def call(
        self,
        *,
        stream: TextIO | None,
        clock: Callable[[], float] | None,
    ) -> None:
        output = sys.stderr if stream is None else stream
        progress = CountProgress(label="Grouping", stream=output, clock=clock)
        total = len(self._ordered)
        for position, photo in enumerate(self._ordered):
            self._join_earlier(position=position, photo=photo)
            self._index.add(index=position, phash=self._bits[position])
            progress.draw(done=position + 1, total=total, cached=None)
        progress.finish(done=total, total=total, cached=None)

    def _join_earlier(self, *, position: int, photo: PhotoFingerprint) -> None:
        left_bits = self._bits[position]
        for other_index in self._index.candidates(phash=left_bits):
            difference = left_bits ^ self._bits[other_index]
            distance = difference.bit_count()
            if distance > self._threshold:
                continue
            matched = self._matcher.call(
                left=self._ordered[other_index],
                right=photo,
                folder=self._folder,
                threshold=self._threshold,
                extra_hashes=self._extra_hashes,
            )
            if not matched:
                continue
            self._groups.join(left=other_index, right=position)
