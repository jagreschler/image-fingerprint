import argparse
import sys
from importlib.metadata import version

from image_fingerprint.commands.fingerprint_image import FingerprintImage


def main() -> None:
    package_version = version("image-fingerprint")
    parser = build_parser(package_version=package_version)
    arguments = parser.parse_args()
    if arguments.command != "fingerprint":
        parser.print_help()
        return
    command = FingerprintImage()
    try:
        fingerprint = command.call(path=arguments.path)
    except FileNotFoundError:
        print(f"No such file: {arguments.path}", file=sys.stderr)
        raise SystemExit(1) from None
    except ValueError:
        print(f"Not an image: {arguments.path}", file=sys.stderr)
        raise SystemExit(1) from None
    print(fingerprint)


def build_parser(*, package_version: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="image-fingerprint",
        description="Group similar photos into a CSV.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=package_version,
    )
    subcommands = parser.add_subparsers(dest="command", required=False)
    fingerprint_parser = subcommands.add_parser(
        "fingerprint",
        help="Print the perceptual hash of one image.",
    )
    fingerprint_parser.add_argument("path", help="Path to an image file.")
    return parser


if __name__ == "__main__":
    main()
