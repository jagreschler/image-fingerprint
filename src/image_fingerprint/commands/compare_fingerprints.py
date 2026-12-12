from image_fingerprint.queries.fingerprint_bits import FingerprintBits
from image_fingerprint.value_objects.fingerprint_comparison import FingerprintComparison

DEFAULT_THRESHOLD = 8


class CompareFingerprints:
    def __init__(self) -> None:
        self._bits = FingerprintBits()

    def call(
        self,
        *,
        first: str,
        second: str,
        threshold: int = DEFAULT_THRESHOLD,
    ) -> FingerprintComparison:
        first_bits = self._bits.call(fingerprint=first)
        second_bits = self._bits.call(fingerprint=second)
        difference = first_bits ^ second_bits
        distance = difference.bit_count()
        is_match = distance <= threshold
        return FingerprintComparison(distance=distance, is_match=is_match)
