FINGERPRINT_LENGTH = 16
HEX_CHARACTERS = frozenset("0123456789abcdefABCDEF")


class FingerprintBits:
    def call(self, *, fingerprint: str) -> int:
        characters = set(fingerprint)
        if len(fingerprint) != FINGERPRINT_LENGTH or not characters <= HEX_CHARACTERS:
            raise ValueError(fingerprint)
        return int(fingerprint, 16)
