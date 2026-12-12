from image_fingerprint.entry_points.read_fingerprint import read_fingerprint


def fingerprint_subcommand(*, path: str) -> None:
    fingerprint = read_fingerprint(path=path)
    print(fingerprint)
