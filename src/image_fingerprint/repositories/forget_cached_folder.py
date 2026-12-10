from image_fingerprint.repositories.fingerprint_cache import FingerprintCache


class ForgetCachedFolder:
    def call(self, *, folder: str) -> int:
        cache = FingerprintCache.current()
        connection = cache.connection()
        prefix = folder + "/"
        cursor = connection.execute(
            "DELETE FROM fingerprints WHERE path = ? OR substr(path, 1, ?) = ?",
            (folder, len(prefix), prefix),
        )
        connection.commit()
        return cursor.rowcount
