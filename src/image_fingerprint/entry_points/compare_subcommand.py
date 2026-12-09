from image_fingerprint.commands.compare_fingerprints import CompareFingerprints
from image_fingerprint.entry_points.read_fingerprint import read_fingerprint


def compare_subcommand(*, first_path: str, second_path: str, threshold: int) -> None:
    first = read_fingerprint(path=first_path)
    second = read_fingerprint(path=second_path)
    command = CompareFingerprints()
    comparison = command.call(first=first, second=second, threshold=threshold)
    if comparison.is_match:
        verdict = "same picture"
    else:
        verdict = "different pictures"
    print(f"distance {comparison.distance}: {verdict}")
