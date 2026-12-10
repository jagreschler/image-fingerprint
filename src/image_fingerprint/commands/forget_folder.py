from pathlib import Path

from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from image_fingerprint.value_objects.forgotten_folder import ForgottenFolder


class ForgetFolder:
    def call(self, *, path: str) -> ForgottenFolder:
        expanded = Path(path).expanduser()
        resolved = str(expanded.resolve())
        count = FingerprintCache.current().forget(folder=resolved)
        return ForgottenFolder(folder=resolved, count=count)
