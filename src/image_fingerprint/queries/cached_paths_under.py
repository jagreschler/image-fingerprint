from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.folder_prefix import FolderPrefix


class CachedPathsUnder:
    def call(self, *, folder: str) -> tuple[str, ...]:
        cache = FingerprintCache.current()
        connection = cache.connection()
        prefix = FolderPrefix(folder=folder)
        statement = "SELECT path FROM fingerprints WHERE " + prefix.clause
        cursor = connection.execute(statement, prefix.parameters)
        rows = cursor.fetchall()
        collected = []
        for row in rows:
            collected.append(row[0])
        return tuple(collected)
