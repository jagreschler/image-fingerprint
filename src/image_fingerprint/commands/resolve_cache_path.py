import os
import sys
from pathlib import Path


class ResolveCachePath:
    def call(self) -> Path:
        override = os.environ.get("IMAGE_FINGERPRINT_CACHE")
        if override:
            return Path(override)
        return self._directory() / "fingerprints.sqlite"

    def _directory(self) -> Path:
        if sys.platform == "darwin":
            return Path.home() / "Library" / "Caches" / "image-fingerprint"
        configured = os.environ.get("XDG_CACHE_HOME")
        if configured:
            return Path(configured) / "image-fingerprint"
        return Path.home() / ".cache" / "image-fingerprint"
