DEFAULT_PER_FOLDER = 100


class GuidFolderDepth:
    def call(self, *, total: int, per_folder: int) -> int:
        if per_folder < 1 or total < 0:
            raise ValueError(total if total < 0 else per_folder)
        depth = 1
        while total > per_folder * 16**depth:
            depth += 1
        return depth
