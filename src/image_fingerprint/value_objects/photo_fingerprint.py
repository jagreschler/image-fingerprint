from dataclasses import dataclass


@dataclass(frozen=True)
class PhotoFingerprint:
    path: str
    fingerprint: str
