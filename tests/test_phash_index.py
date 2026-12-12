from image_fingerprint.indexes.phash_index import PhashIndex


def test_a_hash_within_the_threshold_is_a_candidate() -> None:
    index = PhashIndex(threshold=8)
    index.add(index=0, phash=0)
    assert index.candidates(phash=0xFF) == (0,)


def test_candidates_stay_stable_after_the_next_lookup() -> None:
    index = PhashIndex(threshold=8)
    index.add(index=0, phash=0)
    first = index.candidates(phash=0)
    index.add(index=1, phash=0)
    second = index.candidates(phash=0)
    assert isinstance(first, tuple)
    assert first == (0,)
    assert second == (0, 1)
