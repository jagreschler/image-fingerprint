class RenameFailed(Exception):
    def __init__(self, *, old_path: str, new_path: str, reason: str) -> None:
        self.old_path = old_path
        self.new_path = new_path
        self.reason = reason
        super().__init__(f"{old_path} -> {new_path} ({reason})")
