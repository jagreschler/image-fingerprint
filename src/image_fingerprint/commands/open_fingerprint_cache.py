import sqlite3
from pathlib import Path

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
    def call(self, *, path: Path) -> sqlite3.Connection | None:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            return self._connect(path)
        except (sqlite3.Error, OSError):
            return self._rebuild(path)

    def _rebuild(self, path: Path) -> sqlite3.Connection | None:
        try:
            if path.is_file():
                path.unlink()
            path.parent.mkdir(parents=True, exist_ok=True)
            return self._connect(path)
        except (sqlite3.Error, OSError):
            return None

    def _connect(self, path: Path) -> sqlite3.Connection:
        connection = sqlite3.connect(path, isolation_level="DEFERRED")
        try:
            connection.execute(_CREATE)
            connection.execute(_COLUMNS)
            connection.commit()
        except sqlite3.Error:
            connection.close()
            raise
        return connection
