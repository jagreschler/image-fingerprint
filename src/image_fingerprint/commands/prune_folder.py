from pathlib import Path

from image_fingerprint.errors.folder_not_found import FolderNotFound
from image_fingerprint.queries.cached_paths_under import CachedPathsUnder
from image_fingerprint.repositories.delete_cached_paths import DeleteCachedPaths
from image_fingerprint.value_objects.pruned_folder import PrunedFolder


class PruneFolder:
    def call(self, *, path: str) -> PrunedFolder:
        expanded = Path(path).expanduser()
        folder = expanded.resolve()
        resolved = str(folder)
        if not folder.is_dir():
            raise FolderNotFound(path=resolved)
        stored = CachedPathsUnder().call(folder=resolved)
        missing = []
        for photo in stored:
            if not Path(photo).exists():
                missing.append(photo)
        count = DeleteCachedPaths().call(paths=tuple(missing))
        return PrunedFolder(folder=resolved, count=count)
