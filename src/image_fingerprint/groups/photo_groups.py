from image_fingerprint.value_objects.grouped_photo import GroupedPhoto
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint


class PhotoGroups:
    def __init__(self, *, count: int) -> None:
        self._parent = list(range(count))

    def join(self, *, left: int, right: int) -> None:
        left_root = self._root(left)
        right_root = self._root(right)
        if left_root == right_root:
            return
        if left_root < right_root:
            self._parent[right_root] = left_root
            return
        self._parent[left_root] = right_root

    def rows(self, *, photos: tuple[PhotoFingerprint, ...]) -> tuple[GroupedPhoto, ...]:
        group_for_root: dict[int, int] = {}
        collected = []
        next_group = 1
        for index, photo in enumerate(photos):
            root = self._root(index)
            group = group_for_root.get(root)
            if group is None:
                group = next_group
                group_for_root[root] = group
                next_group += 1
            row = GroupedPhoto(group=group, path=photo.path, fingerprint=photo.fingerprint)
            collected.append(row)
        return tuple(collected)

    def _root(self, index: int) -> int:
        current = index
        while self._parent[current] != current:
            current = self._parent[current]
        return current
