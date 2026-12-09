from dataclasses import dataclass


@dataclass(frozen=True)
class RenameResult:
    renamed: int
    problems: tuple[str, ...]
