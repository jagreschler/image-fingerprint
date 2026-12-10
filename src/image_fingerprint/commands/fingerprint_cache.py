from __future__ import annotations

import atexit
import sqlite3
from pathlib import Path

from image_fingerprint.commands.open_fingerprint_cache import OpenFingerprintCache
from image_fingerprint.commands.resolve_cache_path import ResolveCachePath
from image_fingerprint.value_objects.cached_hashes import CachedHashes

_UPSERT = """
INSERT INTO fingerprints (path, size, mtime_ns, phash, dhash, ahash)
VALUES (?, ?, ?, ?, ?, ?)
ON CONFLICT(path) DO UPDATE SET
    size = excluded.size,
    mtime_ns = excluded.mtime_ns,
    phash = excluded.phash,
    dhash = excluded.dhash,
    ahash = excluded.ahash
"""


class FingerprintCache:
    _current: FingerprintCache | None = None
    _registered = False

    def __init__(self, *, connection: sqlite3.Connection | None, path: Path) -> None:
        self._connection = connection
        self._path = path

    @classmethod
    def current(cls) -> FingerprintCache:
        if not cls._registered:
            atexit.register(cls.close_current)
            cls._registered = True
        path = ResolveCachePath().call()
        held = cls._current
        if held is not None and held._path == path and held._connection is not None:
            return held
        cls.close_current()
        opened = cls(connection=OpenFingerprintCache().call(path=path), path=path)
        cls._current = opened
        return opened

    @classmethod
    def close_current(cls) -> None:
        held = cls._current
        if held is None:
            return
        held.close()
        cls._current = None

    def close(self) -> None:
        connection = self._connection
        if connection is None:
            return
        self._connection = None
        try:
            connection.commit()
            connection.close()
        except sqlite3.Error:
            return

    def read(self, *, path: str, size: int, mtime_ns: int) -> CachedHashes | None:
        connection = self._connection
        if connection is None:
            return None
        try:
            row = connection.execute(
                "SELECT size, mtime_ns, phash, dhash, ahash FROM fingerprints WHERE path = ?",
                (path,),
            ).fetchone()
        except sqlite3.Error:
            return None
        if row is None or row[0] != size or row[1] != mtime_ns:
            return None
        return CachedHashes(phash=row[2], dhash=row[3], ahash=row[4])

    def store(
        self,
        *,
        path: str,
        size: int,
        mtime_ns: int,
        phash: str | None = None,
        dhash: str | None = None,
        ahash: str | None = None,
    ) -> None:
        connection = self._connection
        if connection is None:
            return
        try:
            kept_phash, kept_dhash, kept_ahash = self._merged(
                path=path,
                size=size,
                mtime_ns=mtime_ns,
                phash=phash,
                dhash=dhash,
                ahash=ahash,
            )
            connection.execute(
                _UPSERT,
                (path, size, mtime_ns, kept_phash, kept_dhash, kept_ahash),
            )
        except sqlite3.Error:
            return

    def move(self, *, source: str, destination: str) -> None:
        if source == destination:
            return
        connection = self._connection
        if connection is None:
            return
        try:
            connection.execute("DELETE FROM fingerprints WHERE path = ?", (destination,))
            connection.execute(
                "UPDATE fingerprints SET path = ? WHERE path = ?",
                (destination, source),
            )
        except sqlite3.Error:
            return

    def _merged(
        self,
        *,
        path: str,
        size: int,
        mtime_ns: int,
        phash: str | None,
        dhash: str | None,
        ahash: str | None,
    ) -> tuple[str | None, str | None, str | None]:
        connection = self._connection
        if connection is None:
            return (phash, dhash, ahash)
        row = connection.execute(
            "SELECT size, mtime_ns, phash, dhash, ahash FROM fingerprints WHERE path = ?",
            (path,),
        ).fetchone()
        if row is None or row[0] != size or row[1] != mtime_ns:
            return (phash, dhash, ahash)
        kept_phash = phash if phash is not None else row[2]
        kept_dhash = dhash if dhash is not None else row[3]
        kept_ahash = ahash if ahash is not None else row[4]
        return (kept_phash, kept_dhash, kept_ahash)
