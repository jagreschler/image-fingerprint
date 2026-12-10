from image_fingerprint.repositories.fingerprint_cache import FingerprintCache


class DeleteCachedPaths:
    def call(self, *, paths: tuple[str, ...]) -> int:
        if len(paths) == 0:
            return 0
        cache = FingerprintCache.current()
        connection = cache.connection()
        marks = ", ".join("?" for _ in paths)
        statement = f"DELETE FROM fingerprints WHERE path IN ({marks})"
        cursor = connection.execute(statement, paths)
        connection.commit()
        return cursor.rowcount
