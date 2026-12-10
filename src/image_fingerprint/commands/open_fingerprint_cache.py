import sqlite3
from pathlib import Path

from image_fingerprint.commands.resolve_cache_path import ResolveCachePath

_CREATE = """
CREATE TABLE IF NOT EXISTS fingerprints (
    path TEXT PRIMARY KEY,
    size INTEGER NOT NULL,
    mtime_ns INTEGER NOT NULL,
    phash TEXT,
    dhash TEXT,
    ahash TEXT
)
"""
_COLUMNS = "SELECT path, size, mtime_ns, phash, dhash, ahash FROM fingerprints LIMIT 1"


class OpenFingerprintCache:
    def call(self) -> sqlite3.Connection | None:
        cache_path = ResolveCachePath().call()
        try:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            return self._connect(cache_path)
        except (sqlite3.Error, OSError):
            return self._rebuild(cache_path)

    def _rebuild(self, cache_path: Path) -> sqlite3.Connection | None:
        try:
            if cache_path.is_file():
                cache_path.unlink()
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            return self._connect(cache_path)
        except (sqlite3.Error, OSError):
            return None

    def _connect(self, cache_path: Path) -> sqlite3.Connection:
        connection = sqlite3.connect(cache_path)
        try:
            connection.execute(_CREATE)
            connection.execute(_COLUMNS)
            connection.commit()
        except sqlite3.Error:
            connection.close()
            raise
        return connection
