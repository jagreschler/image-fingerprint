from pathlib import Path

import imagehash
from PIL import Image, ImageFile, UnidentifiedImageError

from image_fingerprint.commands.read_cached_fingerprint import ReadCachedFingerprint
from image_fingerprint.commands.store_cached_fingerprint import StoreCachedFingerprint


class FingerprintImage:
    def call(self, *, path: str) -> str:
        image_path = Path(path)
        if not image_path.is_file():
            raise FileNotFoundError(path)
        resolved = str(image_path.resolve())
        recorded = image_path.stat()
        cached = ReadCachedFingerprint().call(
            path=resolved,
            size=recorded.st_size,
            mtime_ns=recorded.st_mtime_ns,
        )
        if cached is not None and cached[0] is not None:
            return cached[0]
        allow_truncated = ImageFile.LOAD_TRUNCATED_IMAGES
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        try:
            fingerprint = self._hash(path=path, image_path=image_path)
        finally:
            ImageFile.LOAD_TRUNCATED_IMAGES = allow_truncated
        StoreCachedFingerprint().call(
            path=resolved,
            size=recorded.st_size,
            mtime_ns=recorded.st_mtime_ns,
            phash=fingerprint,
        )
        return fingerprint

    def _hash(self, *, path: str, image_path: Path) -> str:
        try:
            with Image.open(image_path) as image:
                digest = imagehash.phash(image)
        except (UnidentifiedImageError, OSError) as error:
            raise ValueError(path) from error
        return str(digest)
