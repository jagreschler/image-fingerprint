from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.queries.find_folder_overlaps import FindFolderOverlaps


def overlaps_subcommand(*, threshold: int = DEFAULT_THRESHOLD) -> None:
    overlaps = FindFolderOverlaps().call(threshold=threshold)
    if len(overlaps) == 0:
        print("No likely duplicates across folders.")
        return
    for overlap in overlaps:
        if overlap.count == 1:
            label = "likely duplicate"
        else:
            label = "likely duplicates"
        print(f"{overlap.count} {label}: {overlap.left} <-> {overlap.right}")
