from image_fingerprint.commands.fingerprint_extra_hashes import FingerprintExtraHashes
from image_fingerprint.commands.match_photos import MatchPhotos
from image_fingerprint.groups.photo_groups import PhotoGroups
from image_fingerprint.value_objects.grouped_photo import GroupedPhoto
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint


def group_by_pairs(
    *,
    photos: tuple[PhotoFingerprint, ...],
    folder: str,
    threshold: int,
) -> tuple[GroupedPhoto, ...]:
    ordered = tuple(sorted(photos, key=lambda photo: photo.path))
    groups = PhotoGroups(count=len(ordered))
    matcher = MatchPhotos()
    extra_hashes = FingerprintExtraHashes()
    for left_index, left in enumerate(ordered):
        for right_index in range(left_index + 1, len(ordered)):
            right = ordered[right_index]
            matched = matcher.call(
                left=left,
                right=right,
                folder=folder,
                threshold=threshold,
                extra_hashes=extra_hashes,
            )
            if matched:
                groups.join(left=left_index, right=right_index)
    return groups.rows(photos=ordered)
