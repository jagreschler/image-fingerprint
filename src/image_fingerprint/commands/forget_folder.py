from pathlib import Path

from image_fingerprint.repositories.fingerprint_cache import FingerprintCache


class ForgetFolder:
    def call(self, *, path: str) -> int:
        expanded = Path(path).expanduser()
        resolved = str(expanded.resolve())
        return FingerprintCache.current().forget(folder=resolved)
