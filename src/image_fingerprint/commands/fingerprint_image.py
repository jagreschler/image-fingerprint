from image_fingerprint.commands.compute_phash import ComputePhash
from image_fingerprint.commands.remember_phash import RememberPhash


class FingerprintImage:
    def call(self, *, path: str) -> str:
        remembered = RememberPhash().call(path=path, compute=ComputePhash().call)
        return remembered.fingerprint
