from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.folder_prefix import FolderPrefix


class ForgetCachedFolder:
    def call(self, *, folder: str) -> int:
        cache = FingerprintCache.current()
        connection = cache.connection()
        prefix = FolderPrefix(folder=folder)
        statement = "DELETE FROM fingerprints WHERE " + prefix.clause
        cursor = connection.execute(statement, prefix.parameters)
        connection.commit()
        return cursor.rowcount
