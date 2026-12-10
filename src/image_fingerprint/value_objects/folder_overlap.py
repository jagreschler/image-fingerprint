from dataclasses import dataclass

from image_fingerprint.value_objects.duplicate_pair import DuplicatePair


@dataclass(frozen=True)
class FolderOverlap:
    left: str
    right: str
    pairs: tuple[DuplicatePair, ...]

    @property
    def count(self) -> int:
        return len(self.pairs)
