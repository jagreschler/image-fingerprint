_HASH_BITS = 64


class BandPhash:
    def call(self, *, phash: str, threshold: int) -> tuple[tuple[int, int], ...]:
        bits = int(phash, 16)
        part_count = min(max(threshold, 0) + 1, _HASH_BITS)
        width = _HASH_BITS // part_count
        extra = _HASH_BITS % part_count
        keys = []
        shift = _HASH_BITS
        for index in range(part_count):
            size = width
            if index < extra:
                size = width + 1
            shift -= size
            mask = (1 << size) - 1
            value = (bits >> shift) & mask
            keys.append((index, value))
        return tuple(keys)
