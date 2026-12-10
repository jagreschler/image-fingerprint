from pathlib import Path

from image_fingerprint.commands.compare_fingerprints import (
    DEFAULT_THRESHOLD,
    CompareFingerprints,
)
from image_fingerprint.commands.decide_borderline import BORDERLINE_WIDTH
from image_fingerprint.commands.group_photos import GroupPhotos
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint


def low_bits(count: int) -> str:
    return f"{(1 << count) - 1:016x}"


def test_no_photos_produces_no_rows() -> None:
    command = GroupPhotos()
    rows = command.call(photos=(), folder="photos")
    assert rows == ()


def test_a_clear_match_is_one_group() -> None:
    photos = (
        PhotoFingerprint(path="a.jpg", fingerprint="0" * 16),
        PhotoFingerprint(path="b.jpg", fingerprint=low_bits(DEFAULT_THRESHOLD - BORDERLINE_WIDTH)),
    )
    command = GroupPhotos()
    rows = command.call(photos=photos, folder="photos", threshold=DEFAULT_THRESHOLD)
    assert rows[0].group == rows[1].group == 1


def test_a_missing_borderline_file_is_not_a_match(tmp_path: Path) -> None:
    photos = (
        PhotoFingerprint(path="a.jpg", fingerprint="0" * 16),
        PhotoFingerprint(path="b.jpg", fingerprint=low_bits(DEFAULT_THRESHOLD)),
    )
    command = GroupPhotos()
    rows = command.call(
        photos=photos,
        threshold=DEFAULT_THRESHOLD,
        folder=str(tmp_path),
    )
    assert [row.group for row in rows] == [1, 2]


def test_one_bit_past_the_threshold_is_two_groups() -> None:
    photos = (
        PhotoFingerprint(path="a.jpg", fingerprint="0" * 16),
        PhotoFingerprint(
            path="b.jpg",
            fingerprint=low_bits(DEFAULT_THRESHOLD + 1),
        ),
    )
    command = GroupPhotos()
    rows = command.call(photos=photos, folder="photos", threshold=DEFAULT_THRESHOLD)
    assert [row.group for row in rows] == [1, 2]


def test_a_chain_of_matches_is_one_group() -> None:
    blank = "0" * 16
    hop = DEFAULT_THRESHOLD - BORDERLINE_WIDTH
    neighbor = low_bits(hop)
    far_end = low_bits(hop * 2)
    outsider = "f" * 16
    compare = CompareFingerprints()
    assert compare.call(first=blank, second=neighbor).is_match is True
    assert compare.call(first=neighbor, second=far_end).is_match is True
    assert compare.call(first=blank, second=far_end).is_match is False
    photos = (
        PhotoFingerprint(path="a.jpg", fingerprint=blank),
        PhotoFingerprint(path="b.jpg", fingerprint=neighbor),
        PhotoFingerprint(path="c.jpg", fingerprint=far_end),
        PhotoFingerprint(path="d.jpg", fingerprint=outsider),
    )
    command = GroupPhotos()
    rows = command.call(photos=photos, folder="photos")
    assert [row.group for row in rows] == [1, 1, 1, 2]


def test_group_numbers_follow_the_earliest_path() -> None:
    photos = (
        PhotoFingerprint(path="n.jpg", fingerprint="0" * 16),
        PhotoFingerprint(path="a.jpg", fingerprint="f" * 16),
        PhotoFingerprint(path="m.jpg", fingerprint="0" * 16),
    )
    command = GroupPhotos()
    rows = command.call(photos=photos, folder="photos")
    assert [(row.path, row.group) for row in rows] == [
        ("a.jpg", 1),
        ("m.jpg", 2),
        ("n.jpg", 2),
    ]
