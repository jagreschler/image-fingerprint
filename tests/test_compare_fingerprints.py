import re

import pytest

from image_fingerprint.commands.compare_fingerprints import (
    DEFAULT_THRESHOLD,
    CompareFingerprints,
)

FINGERPRINT_LENGTH = 16


def fingerprint_with_bits_flipped(fingerprint: str, bit_count: int) -> str:
    value = int(fingerprint, 16)
    mask = (1 << bit_count) - 1
    flipped = value ^ mask
    return f"{flipped:0{FINGERPRINT_LENGTH}x}"


def test_identical_fingerprints_match_with_distance_zero() -> None:
    fingerprint = "0" * FINGERPRINT_LENGTH
    command = CompareFingerprints()
    comparison = command.call(first=fingerprint, second=fingerprint)
    assert comparison.distance == 0
    assert comparison.is_match is True


def test_default_threshold_is_eight_bits() -> None:
    assert DEFAULT_THRESHOLD == 8


def test_one_flipped_bit_has_distance_one() -> None:
    fingerprint = "f" * FINGERPRINT_LENGTH
    other = fingerprint_with_bits_flipped(fingerprint, 1)
    command = CompareFingerprints()
    comparison = command.call(first=fingerprint, second=other)
    assert int(fingerprint, 16) ^ int(other, 16) == 1
    assert comparison.distance == 1
    assert comparison.is_match is True


def test_distance_equal_to_the_threshold_matches() -> None:
    fingerprint = "0" * FINGERPRINT_LENGTH
    other = fingerprint_with_bits_flipped(fingerprint, DEFAULT_THRESHOLD)
    command = CompareFingerprints()
    comparison = command.call(
        first=fingerprint,
        second=other,
        threshold=DEFAULT_THRESHOLD,
    )
    assert comparison.distance == DEFAULT_THRESHOLD
    assert comparison.is_match is True


def test_distance_one_past_the_threshold_does_not_match() -> None:
    fingerprint = "0" * FINGERPRINT_LENGTH
    bit_count = DEFAULT_THRESHOLD + 1
    other = fingerprint_with_bits_flipped(fingerprint, bit_count)
    command = CompareFingerprints()
    comparison = command.call(
        first=fingerprint,
        second=other,
        threshold=DEFAULT_THRESHOLD,
    )
    assert comparison.distance == bit_count
    assert comparison.is_match is False


@pytest.mark.parametrize("bad", ["abc", "zzzzzzzzzzzzzzzz"])
def test_bad_fingerprint_raises_value_error(bad: str) -> None:
    fingerprint = "f" * FINGERPRINT_LENGTH
    command = CompareFingerprints()
    with pytest.raises(ValueError, match=re.escape(bad)):
        command.call(first=bad, second=fingerprint)
    with pytest.raises(ValueError, match=re.escape(bad)):
        command.call(first=fingerprint, second=bad)
