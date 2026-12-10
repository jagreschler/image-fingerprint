class FolderNotFound(Exception):
    def __init__(self, *, path: str) -> None:
        self.path = path
        super().__init__(path)
