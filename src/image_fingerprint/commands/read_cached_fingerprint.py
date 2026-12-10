import sqlite3

from image_fingerprint.commands.open_fingerprint_cache import OpenFingerprintCache


class ReadCachedFingerprint:
    def call(
        self,
        *,
        path: str,
        size: int,
        mtime_ns: int,
    ) -> tuple[str | None, str | None, str | None] | None:
        connection = OpenFingerprintCache().call()
        if connection is None:
            return None
        try:
            row = connection.execute(
                "SELECT size, mtime_ns, phash, dhash, ahash FROM fingerprints WHERE path = ?",
                (path,),
            ).fetchone()
        except sqlite3.Error:
            return None
        finally:
            connection.close()
        if row is None or row[0] != size or row[1] != mtime_ns:
            return None
        return (row[2], row[3], row[4])
