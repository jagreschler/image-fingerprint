from image_fingerprint.repositories.fingerprint_cache import FingerprintCache


class CachedPathsUnder:
    def call(self, *, folder: str) -> tuple[str, ...]:
        cache = FingerprintCache.current()
        connection = cache.connection()
        prefix = folder + "/"
        cursor = connection.execute(
            "SELECT path FROM fingerprints WHERE path = ? OR substr(path, 1, ?) = ?",
            (folder, len(prefix), prefix),
        )
        rows = cursor.fetchall()
        collected = []
        for row in rows:
            collected.append(row[0])
        return tuple(collected)
