from image_fingerprint.commands.fingerprint_extra_hashes import FingerprintExtraHashes
from image_fingerprint.commands.match_photos import MatchPhotos
from image_fingerprint.value_objects.grouped_photo import GroupedPhoto
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint


def group_by_pairs(
    *,
    photos: tuple[PhotoFingerprint, ...],
    folder: str,
    threshold: int,
) -> tuple[GroupedPhoto, ...]:
    ordered = tuple(sorted(photos, key=lambda photo: photo.path))
    parent = list(range(len(ordered)))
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
                _join(parent, left_index, right_index)
    return _rows(ordered, parent)


def _join(parent: list[int], left: int, right: int) -> None:
    left_root = _root(parent, left)
    right_root = _root(parent, right)
    if left_root == right_root:
        return
    if left_root < right_root:
        parent[right_root] = left_root
        return
    parent[left_root] = right_root


def _root(parent: list[int], index: int) -> int:
    current = index
    while parent[current] != current:
        current = parent[current]
    return current


def _rows(
    photos: tuple[PhotoFingerprint, ...],
    parent: list[int],
) -> tuple[GroupedPhoto, ...]:
    group_for_root: dict[int, int] = {}
    rows = []
    next_group = 1
    for index, photo in enumerate(photos):
        root = _root(parent, index)
        group = group_for_root.get(root)
        if group is None:
            group = next_group
            group_for_root[root] = group
            next_group += 1
        row = GroupedPhoto(group=group, path=photo.path, fingerprint=photo.fingerprint)
        rows.append(row)
    return tuple(rows)
