DEFAULT_PER_FOLDER = 100


class GuidFolderDepth:
    def call(self, *, total: int, per_folder: int) -> int:
        if total < 0:
            raise ValueError("total must be at least 0")
        if per_folder < 1:
            raise ValueError("per_folder must be at least 1")
        depth = 1
        while total > per_folder * 16**depth:
            depth += 1
        return depth
