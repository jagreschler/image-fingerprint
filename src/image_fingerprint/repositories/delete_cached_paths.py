from image_fingerprint.repositories.fingerprint_cache import FingerprintCache


class DeleteCachedPaths:
    def call(self, *, paths: tuple[str, ...]) -> int:
        if len(paths) == 0:
            return 0
        cache = FingerprintCache.current()
        connection = cache.connection()
        before = connection.total_changes
        parameters = []
        for path in paths:
            parameters.append((path,))
        connection.executemany("DELETE FROM fingerprints WHERE path = ?", parameters)
        connection.commit()
        return connection.total_changes - before
