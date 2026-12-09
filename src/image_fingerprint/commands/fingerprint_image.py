from pathlib import Path

import imagehash
from PIL import Image, UnidentifiedImageError


class FingerprintImage:
    def call(self, *, path: str) -> str:
        image_path = Path(path)
        if not image_path.is_file():
            raise FileNotFoundError(path)
        try:
            with Image.open(image_path) as image:
                digest = imagehash.phash(image)
        except (UnidentifiedImageError, OSError) as error:
            raise ValueError(path) from error
        fingerprint = str(digest)
        return fingerprint
