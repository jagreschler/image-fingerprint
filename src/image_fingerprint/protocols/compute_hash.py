from typing import Protocol


class ComputeHash(Protocol):
    def __call__(self, *, path: str) -> str: ...
