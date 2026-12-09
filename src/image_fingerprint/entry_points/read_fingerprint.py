from image_fingerprint.commands.fingerprint_image import FingerprintImage
from image_fingerprint.entry_points.report_image_error import report_image_error


def read_fingerprint(*, path: str) -> str:
    command = FingerprintImage()
    try:
        fingerprint = command.call(path=path)
    except (FileNotFoundError, ValueError) as error:
        report_image_error(error)
    return fingerprint
