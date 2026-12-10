HASH_BITS = 64
HASH_HEX_LENGTH = HASH_BITS // 4


class PhashIndex:
    def __init__(self, *, threshold: int) -> None:
        part_count = min(max(threshold, 0) + 1, HASH_BITS)
        width = HASH_BITS // part_count
        extra = HASH_BITS % part_count
        shifts = []
        masks = []
        shift = HASH_BITS
        for index in range(part_count):
            size = width
            if index < extra:
                size = width + 1
            shift -= size
            shifts.append(shift)
            masks.append((1 << size) - 1)
        self._shifts = tuple(shifts)
        self._masks = tuple(masks)
        self._buckets: list[dict[int, list[int]]] = [{} for _ in shifts]
        self._seen: list[int] = []
        self._found: list[int] = []
        self._stamp = 0

    def add(self, *, index: int, phash: int) -> None:
        if index >= len(self._seen):
            self._seen.extend([0] * (index + 1 - len(self._seen)))
        for band, shift in enumerate(self._shifts):
            value = (phash >> shift) & self._masks[band]
            bucket = self._buckets[band].get(value)
            if bucket is None:
                bucket = []
                self._buckets[band][value] = bucket
            bucket.append(index)

    def candidates(self, *, phash: int) -> list[int]:
        self._stamp += 1
        stamp = self._stamp
        seen = self._seen
        found = self._found
        found.clear()
        for band, shift in enumerate(self._shifts):
            value = (phash >> shift) & self._masks[band]
            bucket = self._buckets[band].get(value)
            if bucket is None:
                continue
            for item in bucket:
                if seen[item] == stamp:
                    continue
                seen[item] = stamp
                found.append(item)
        return found
