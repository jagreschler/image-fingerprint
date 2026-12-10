from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def fingerprint_cache(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "cache" / "fingerprints.sqlite"
    monkeypatch.setenv("IMAGE_FINGERPRINT_CACHE", str(path))
    return path
