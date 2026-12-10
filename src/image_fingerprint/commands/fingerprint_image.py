from pathlib import Path

import imagehash
from PIL import Image, ImageFile, UnidentifiedImageError


class FingerprintImage:
    def call(self, *, path: str) -> str:
        image_path = Path(path)
        if not image_path.is_file():
            raise FileNotFoundError(path)
        allow_truncated = ImageFile.LOAD_TRUNCATED_IMAGES
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        try:
            fingerprint = self._hash(path=path, image_path=image_path)
        finally:
            ImageFile.LOAD_TRUNCATED_IMAGES = allow_truncated
        return fingerprint

    def _hash(self, *, path: str, image_path: Path) -> str:
        try:
            with Image.open(image_path) as image:
                digest = imagehash.phash(image)
        except (UnidentifiedImageError, OSError) as error:
            raise ValueError(path) from error
        return str(digest)
