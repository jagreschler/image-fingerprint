from dataclasses import dataclass


@dataclass(frozen=True)
class ForgottenFolder:
    folder: str
    count: int
