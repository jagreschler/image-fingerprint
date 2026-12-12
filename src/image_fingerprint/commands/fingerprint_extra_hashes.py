from pathlib import Path

import imagehash
from PIL import Image, ImageFile, UnidentifiedImageError

from image_fingerprint.commands.remember_extra_hashes import RememberExtraHashes


class FingerprintExtraHashes:
    def __init__(self) -> None:
        self._saved: dict[str, tuple[str, str]] = {}

    def call(self, *, path: str) -> tuple[str, str]:
        saved = self._saved.get(path)
        if saved is not None:
            return saved
        hashed = RememberExtraHashes().call(path=path, compute=self._compute)
        self._saved[path] = hashed
        return hashed

    def _compute(self, path: str) -> tuple[str, str]:
        image_path = Path(path)
        if not image_path.is_file():
            raise FileNotFoundError(path)
        allow_truncated = ImageFile.LOAD_TRUNCATED_IMAGES
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        try:
            return self._read(path=path, image_path=image_path)
        finally:
            ImageFile.LOAD_TRUNCATED_IMAGES = allow_truncated

    def _read(self, *, path: str, image_path: Path) -> tuple[str, str]:
        try:
            with Image.open(image_path) as image:
                difference = imagehash.dhash(image)
                average = imagehash.average_hash(image)
        except (UnidentifiedImageError, OSError) as error:
            raise ValueError(path) from error
        return str(difference), str(average)
