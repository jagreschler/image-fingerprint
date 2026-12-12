from collections.abc import Iterator
from pathlib import Path

import pytest

from image_fingerprint.repositories.fingerprint_cache import FingerprintCache


@pytest.fixture(autouse=True)
def fingerprint_cache(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    path = tmp_path / "cache" / "fingerprints.sqlite"
    monkeypatch.setenv("IMAGE_FINGERPRINT_CACHE", str(path))
    yield path
    FingerprintCache.close_current()
