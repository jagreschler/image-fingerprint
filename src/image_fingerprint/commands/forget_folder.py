from pathlib import Path

from image_fingerprint.repositories.forget_cached_folder import ForgetCachedFolder
from image_fingerprint.value_objects.forgotten_folder import ForgottenFolder


class ForgetFolder:
    def call(self, *, path: str) -> ForgottenFolder:
        expanded = Path(path).expanduser()
        resolved = str(expanded.resolve())
        count = ForgetCachedFolder().call(folder=resolved)
        return ForgottenFolder(folder=resolved, count=count)
