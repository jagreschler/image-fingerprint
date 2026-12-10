import sqlite3

from image_fingerprint.commands.open_fingerprint_cache import OpenFingerprintCache


class MoveCachedFingerprint:
    def call(self, *, source: str, destination: str) -> None:
        if source == destination:
            return
        connection = OpenFingerprintCache().call()
        if connection is None:
            return
        try:
            connection.execute("DELETE FROM fingerprints WHERE path = ?", (destination,))
            connection.execute(
                "UPDATE fingerprints SET path = ? WHERE path = ?",
                (destination, source),
            )
            connection.commit()
        except sqlite3.Error:
            return
        finally:
            connection.close()
