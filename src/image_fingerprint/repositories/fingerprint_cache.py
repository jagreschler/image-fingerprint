from __future__ import annotations

import sqlite3
from pathlib import Path

from image_fingerprint.commands.open_fingerprint_cache import OpenFingerprintCache
from image_fingerprint.commands.resolve_cache_path import ResolveCachePath
from image_fingerprint.value_objects.cached_fingerprint import CachedFingerprint
from image_fingerprint.value_objects.cached_hashes import CachedHashes

COMMIT_EVERY = 500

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

    def __init__(self, *, connection: sqlite3.Connection | None, path: Path) -> None:
        self._connection = connection
        self._path = path
        self._pending = 0

    @classmethod
    def current(cls) -> FingerprintCache:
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
        self._pending = 0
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
            cached = self.read(path=path, size=size, mtime_ns=mtime_ns)
            kept_phash = phash if cached is None or phash is not None else cached.phash
            kept_dhash = dhash if cached is None or dhash is not None else cached.dhash
            kept_ahash = ahash if cached is None or ahash is not None else cached.ahash
            connection.execute(
                _UPSERT,
                (path, size, mtime_ns, kept_phash, kept_dhash, kept_ahash),
            )
            self._pending += 1
            if self._pending >= COMMIT_EVERY:
                connection.commit()
                self._pending = 0
        except sqlite3.Error:
            return

    def photos(self) -> tuple[CachedFingerprint, ...]:
        connection = self._connection
        if connection is None:
            raise sqlite3.OperationalError("fingerprint cache is not open")
        rows = connection.execute(
            "SELECT path, phash, dhash, ahash FROM fingerprints WHERE phash IS NOT NULL",
        ).fetchall()
        collected = []
        for row in rows:
            photo = CachedFingerprint(path=row[0], phash=row[1], dhash=row[2], ahash=row[3])
            collected.append(photo)
        return tuple(collected)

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

    def forget(self, *, folder: str) -> int:
        connection = self._connection
        if connection is None:
            raise sqlite3.OperationalError("fingerprint cache is not open")
        prefix = folder + "/"
        deleted = connection.execute(
            "DELETE FROM fingerprints WHERE path = ? OR substr(path, 1, ?) = ?",
            (folder, len(prefix), prefix),
        )
        connection.commit()
        return deleted.rowcount
