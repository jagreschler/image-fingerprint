from pathlib import Path

import imagehash
from PIL import Image, ImageFile, UnidentifiedImageError

from image_fingerprint.commands.remember_hashes import RememberHashes


class FingerprintImage:
    def call(self, *, path: str) -> str:
        return RememberHashes().phash(path=path, compute=self._compute)

    def _compute(self, path: str) -> str:
        image_path = Path(path)
        allow_truncated = ImageFile.LOAD_TRUNCATED_IMAGES
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        try:
            return self._hash(path=path, image_path=image_path)
        finally:
            ImageFile.LOAD_TRUNCATED_IMAGES = allow_truncated

    def _hash(self, *, path: str, image_path: Path) -> str:
        try:
            with Image.open(image_path) as image:
                digest = imagehash.phash(image)
        except (UnidentifiedImageError, OSError) as error:
            raise ValueError(path) from error
        return str(digest)
