import sys
from pathlib import Path

from image_fingerprint.commands.fingerprint_image import FingerprintImage
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint


class CollectPhotoFingerprints:
    def call(
        self,
        *,
        folder: str,
        paths: tuple[str, ...],
    ) -> tuple[PhotoFingerprint, ...]:
        command = FingerprintImage()
        root = Path(folder)
        photos = []
        for relative in paths:
            image_path = root / relative
            try:
                fingerprint = command.call(path=str(image_path))
            except (ValueError, FileNotFoundError):
                print(f"Skipping, not an image: {relative}", file=sys.stderr)
                continue
            photo = PhotoFingerprint(path=relative, fingerprint=fingerprint)
            photos.append(photo)
        return tuple(photos)
