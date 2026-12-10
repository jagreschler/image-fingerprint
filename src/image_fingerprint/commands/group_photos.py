from collections.abc import Callable
from typing import TextIO

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.commands.connect_photo_groups import ConnectPhotoGroups
from image_fingerprint.groups.photo_groups import PhotoGroups
from image_fingerprint.queries.fingerprint_bits import FingerprintBits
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
        bits = self._bits(ordered)
        groups = PhotoGroups(count=len(ordered))
        connector = ConnectPhotoGroups(
            ordered=ordered,
            bits=bits,
            groups=groups,
            folder=folder,
            threshold=threshold,
        )
        connector.call(stream=stream, clock=clock)
        return groups.rows(photos=ordered)

    def _bits(self, photos: tuple[PhotoFingerprint, ...]) -> tuple[int, ...]:
        parser = FingerprintBits()
        collected = []
        for photo in photos:
            collected.append(parser.call(fingerprint=photo.fingerprint))
        return tuple(collected)
