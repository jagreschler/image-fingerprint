import sqlite3

from image_fingerprint.commands.open_fingerprint_cache import OpenFingerprintCache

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


class StoreCachedFingerprint:
    def call(
        self,
        *,
        path: str,
        size: int,
        mtime_ns: int,
        phash: str | None = None,
        dhash: str | None = None,
        ahash: str | None = None,
    ) -> None:
        connection = OpenFingerprintCache().call()
        if connection is None:
            return
        try:
            stored = self._merged(
                connection,
                path=path,
                size=size,
                mtime_ns=mtime_ns,
                phash=phash,
                dhash=dhash,
                ahash=ahash,
            )
            connection.execute(_UPSERT, (path, size, mtime_ns, *stored))
            connection.commit()
        except sqlite3.Error:
            return
        finally:
            connection.close()

    def _merged(
        self,
        connection: sqlite3.Connection,
        *,
        path: str,
        size: int,
        mtime_ns: int,
        phash: str | None,
        dhash: str | None,
        ahash: str | None,
    ) -> tuple[str | None, str | None, str | None]:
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
