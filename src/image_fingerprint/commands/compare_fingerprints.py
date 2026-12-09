from image_fingerprint.value_objects.fingerprint_comparison import FingerprintComparison

DEFAULT_THRESHOLD = 8
FINGERPRINT_LENGTH = 16
HEX_CHARACTERS = frozenset("0123456789abcdefABCDEF")


class CompareFingerprints:
    def call(
        self,
        *,
        first: str,
        second: str,
        threshold: int = DEFAULT_THRESHOLD,
    ) -> FingerprintComparison:
        first_bits = self._bits(first)
        second_bits = self._bits(second)
        difference = first_bits ^ second_bits
        distance = difference.bit_count()
        is_match = distance <= threshold
        return FingerprintComparison(distance=distance, is_match=is_match)

    def _bits(self, fingerprint: str) -> int:
        characters = set(fingerprint)
        if len(fingerprint) != FINGERPRINT_LENGTH or not characters <= HEX_CHARACTERS:
            raise ValueError(fingerprint)
        return int(fingerprint, 16)
