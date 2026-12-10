from dataclasses import dataclass


@dataclass(frozen=True)
class FolderPrefix:
    clause: str
    parameters: tuple[str, int, str]

    def __init__(self, *, folder: str) -> None:
        child = folder + "/"
        object.__setattr__(self, "clause", "path = ? OR substr(path, 1, ?) = ?")
        object.__setattr__(
            self,
            "parameters",
            (folder, len(child), child),
        )
