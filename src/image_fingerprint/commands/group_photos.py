from image_fingerprint.commands.compare_fingerprints import (
    DEFAULT_THRESHOLD,
    CompareFingerprints,
)
from image_fingerprint.value_objects.grouped_photo import GroupedPhoto
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint


class GroupPhotos:
    def call(
        self,
        *,
        photos: tuple[PhotoFingerprint, ...],
        threshold: int = DEFAULT_THRESHOLD,
    ) -> tuple[GroupedPhoto, ...]:
        ordered = tuple(sorted(photos, key=lambda photo: photo.path))
        parent = list(range(len(ordered)))
        compare = CompareFingerprints()
        for left_index, left in enumerate(ordered):
            right_index = left_index + 1
            while right_index < len(ordered):
                right = ordered[right_index]
                comparison = compare.call(
                    first=left.fingerprint,
                    second=right.fingerprint,
                    threshold=threshold,
                )
                if comparison.is_match:
                    self._join(parent, left_index, right_index)
                right_index += 1
        return self._rows(ordered, parent)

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
            row = GroupedPhoto(
                group=group,
                path=photo.path,
                fingerprint=photo.fingerprint,
            )
            rows.append(row)
        return tuple(rows)
