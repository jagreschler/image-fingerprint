from dataclasses import dataclass


@dataclass(frozen=True)
class FolderPrefix:
    folder: str

    @property
    def clause(self) -> str:
        return "path = ? OR substr(path, 1, ?) = ?"

    @property
    def parameters(self) -> tuple[str, int, str]:
        child = self.folder + "/"
        return (self.folder, len(child), child)
