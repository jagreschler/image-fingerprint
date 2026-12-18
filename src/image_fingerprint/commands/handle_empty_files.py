from pathlib import Path

from image_fingerprint.commands.delete_empty_files import DeleteEmptyFiles
from image_fingerprint.presenters.present_empty_files import PresentEmptyFiles
from image_fingerprint.queries.find_empty_files import FindEmptyFiles


class HandleEmptyFiles:
    def call(self, *, roots: tuple[str, ...], delete: bool) -> None:
        finder = FindEmptyFiles()
        deleter = DeleteEmptyFiles()
        presenter = PresentEmptyFiles()
        seen: set[str] = set()
        for root in roots:
            key = str(Path(root).resolve())
            if key in seen:
                continue
            seen.add(key)
            if not Path(root).is_dir():
                continue
            found = finder.call(root=root)
            if len(found.paths) == 0:
                continue
            if delete:
                count = deleter.call(root=root, paths=found.paths)
                presenter.call(root=root, found=len(found.paths), deleted=count)
                continue
            presenter.call(root=root, found=len(found.paths), deleted=None)
