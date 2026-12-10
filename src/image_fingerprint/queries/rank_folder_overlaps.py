from image_fingerprint.value_objects.duplicate_pair import DuplicatePair
from image_fingerprint.value_objects.folder_overlap import FolderOverlap


class RankFolderOverlaps:
    def call(self, *, pairs: tuple[DuplicatePair, ...]) -> tuple[FolderOverlap, ...]:
        grouped: dict[tuple[str, str], list[DuplicatePair]] = {}
        for pair in pairs:
            key = (pair.left_folder, pair.right_folder)
            grouped.setdefault(key, []).append(pair)
        ranked = []
        for key, items in grouped.items():
            ordered = tuple(sorted(items, key=lambda item: (item.left_path, item.right_path)))
            overlap = FolderOverlap(left=key[0], right=key[1], pairs=ordered)
            ranked.append(overlap)
        ranked.sort(key=lambda item: (-item.count, item.left, item.right))
        return tuple(ranked)
