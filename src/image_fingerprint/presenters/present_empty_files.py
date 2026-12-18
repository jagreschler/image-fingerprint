import shlex


class PresentEmptyFiles:
    def call(self, *, root: str, deleted: int | None) -> None:
        if deleted is None:
            print(f"find {shlex.quote(root)} -size 0 -print -delete")
            return
        if deleted == 0:
            return
        word = "file" if deleted == 1 else "files"
        print(f"Deleted {deleted} empty {word} in {root}")
