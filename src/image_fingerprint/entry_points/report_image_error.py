import sys
from typing import NoReturn


def report_image_error(error: Exception) -> NoReturn:
    if isinstance(error, FileNotFoundError):
        message = f"No such file: {error}"
    else:
        message = f"Not an image: {error}"
    print(message, file=sys.stderr)
    raise SystemExit(1) from None
