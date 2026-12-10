from image_fingerprint.value_objects.duplicate_pair import DuplicatePair
from image_fingerprint.value_objects.folder_overlap import FolderOverlap


class RankFolderOverlaps:
    def call(self, *, pairs: tuple[DuplicatePair, ...]) -> tuple[FolderOverlap, ...]:
        counts: dict[tuple[str, str], int] = {}
        for pair in pairs:
            key = (pair.left_folder, pair.right_folder)
            counts[key] = counts.get(key, 0) + 1
        ranked = []
        for key, count in counts.items():
            overlap = FolderOverlap(left=key[0], right=key[1], count=count)
            ranked.append(overlap)
        ranked.sort(key=lambda item: (-item.count, item.left, item.right))
        return tuple(ranked)
