from dataclasses import dataclass


@dataclass(frozen=True)
class EmptyFiles:
    root: str
    paths: tuple[str, ...]
