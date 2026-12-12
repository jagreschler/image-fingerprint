import random

import pytest

from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.commands.fingerprint_extra_hashes import FingerprintExtraHashes
from image_fingerprint.commands.group_photos import GroupPhotos
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint
from tests.group_by_pairs import group_by_pairs
from tests.tty_stream import TtyStream


def test_fast_groups_match_every_pair(monkeypatch: pytest.MonkeyPatch) -> None:
    def zeros(self: FingerprintExtraHashes, *, path: str) -> tuple[str, str]:
        return "0" * 16, "0" * 16

    monkeypatch.setattr(FingerprintExtraHashes, "call", zeros)
    photos = _generated(seed=30, threshold=DEFAULT_THRESHOLD)
    fast = GroupPhotos().call(photos=photos, folder="photos", threshold=DEFAULT_THRESHOLD)
    slow = group_by_pairs(photos=photos, folder="photos", threshold=DEFAULT_THRESHOLD)
    assert [(row.path, row.group) for row in fast] == [
        (row.path, row.group) for row in slow
    ]


def test_a_tty_shows_grouping_progress() -> None:
    photos = (PhotoFingerprint(path="a.jpg", fingerprint="0" * 16),)
    stream = TtyStream(tty=True)
    GroupPhotos().call(
        photos=photos,
        folder="photos",
        threshold=DEFAULT_THRESHOLD,
        stream=stream,
        clock=lambda: 0.0,
    )
    assert stream.getvalue().endswith("\rGrouping 1 of 1\n")


def test_a_non_tty_grouping_stream_stays_empty() -> None:
    photos = (
        PhotoFingerprint(path="a.jpg", fingerprint="0" * 16),
        PhotoFingerprint(path="b.jpg", fingerprint="0" * 16),
    )
    stream = TtyStream(tty=False)
    rows = GroupPhotos().call(
        photos=photos,
        folder="photos",
        threshold=DEFAULT_THRESHOLD,
        stream=stream,
        clock=lambda: 0.0,
    )
    assert stream.getvalue() == ""
    assert rows[0].group == rows[1].group


def _generated(*, seed: int, threshold: int) -> tuple[PhotoFingerprint, ...]:
    generator = random.Random(seed)
    photos = []
    for index in range(24):
        bits = generator.randrange(1 << 64)
        photos.append(_photo(name=f"r{index:02d}.jpg", bits=bits))
    base = generator.randrange(1 << 64)
    photos.append(_photo(name="base.jpg", bits=base))
    for distance in (0, 4, threshold - 2, threshold - 1, threshold, threshold + 1):
        flipped = base ^ ((1 << distance) - 1)
        photos.append(_photo(name=f"d{distance:02d}.jpg", bits=flipped))
    hop = threshold - 2
    middle = base ^ (((1 << hop) - 1) << hop)
    far = middle ^ (((1 << hop) - 1) << (hop * 2))
    photos.append(_photo(name="middle.jpg", bits=middle))
    photos.append(_photo(name="far.jpg", bits=far))
    return tuple(photos)


def _photo(*, name: str, bits: int) -> PhotoFingerprint:
    return PhotoFingerprint(path=name, fingerprint=f"{bits:016x}")
