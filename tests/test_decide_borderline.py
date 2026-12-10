from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.commands.decide_borderline import BORDERLINE_START, DecideBorderline


def test_phash_eight_with_dhash_eighteen_and_ahash_fifteen_is_not_a_match() -> None:
    command = DecideBorderline()
    matched = command.call(
        phash_distance=DEFAULT_THRESHOLD,
        dhash_distance=18,
        ahash_distance=15,
        threshold=DEFAULT_THRESHOLD,
    )
    assert matched is False


def test_a_borderline_average_under_the_threshold_is_a_match() -> None:
    command = DecideBorderline()
    matched = command.call(
        phash_distance=DEFAULT_THRESHOLD,
        dhash_distance=5,
        ahash_distance=6,
        threshold=DEFAULT_THRESHOLD,
    )
    assert matched is True


def test_an_average_of_exactly_the_threshold_is_not_a_match() -> None:
    command = DecideBorderline()
    matched = command.call(
        phash_distance=DEFAULT_THRESHOLD,
        dhash_distance=DEFAULT_THRESHOLD,
        ahash_distance=DEFAULT_THRESHOLD,
        threshold=DEFAULT_THRESHOLD,
    )
    assert matched is False


def test_phash_six_matches_even_when_the_other_distances_disagree() -> None:
    command = DecideBorderline()
    matched = command.call(
        phash_distance=BORDERLINE_START - 1,
        dhash_distance=18,
        ahash_distance=15,
        threshold=DEFAULT_THRESHOLD,
    )
    assert matched is True


def test_a_distance_past_the_band_matches_when_it_is_within_the_threshold() -> None:
    command = DecideBorderline()
    matched = command.call(
        phash_distance=DEFAULT_THRESHOLD + 1,
        dhash_distance=40,
        ahash_distance=40,
        threshold=DEFAULT_THRESHOLD + 1,
    )
    assert matched is True


def test_phash_past_the_threshold_is_not_a_match() -> None:
    command = DecideBorderline()
    matched = command.call(
        phash_distance=DEFAULT_THRESHOLD + 1,
        dhash_distance=0,
        ahash_distance=0,
        threshold=DEFAULT_THRESHOLD,
    )
    assert matched is False
