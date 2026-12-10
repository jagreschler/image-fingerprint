from pathlib import Path

import imagehash
from PIL import Image, ImageFile, UnidentifiedImageError

from image_fingerprint.commands.read_cached_fingerprint import ReadCachedFingerprint
from image_fingerprint.commands.store_cached_fingerprint import StoreCachedFingerprint


class FingerprintExtraHashes:
    def __init__(self) -> None:
        self._saved: dict[str, tuple[str, str]] = {}

    def call(self, *, path: str) -> tuple[str, str]:
        saved = self._saved.get(path)
        if saved is not None:
            return saved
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
        if cached is not None and cached[1] is not None and cached[2] is not None:
            found = (cached[1], cached[2])
            self._saved[path] = found
            return found
        hashed = self._hash(path)
        self._saved[path] = hashed
        StoreCachedFingerprint().call(
            path=resolved,
            size=recorded.st_size,
            mtime_ns=recorded.st_mtime_ns,
            dhash=hashed[0],
            ahash=hashed[1],
        )
        return hashed

    def _hash(self, path: str) -> tuple[str, str]:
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
