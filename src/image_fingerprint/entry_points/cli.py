import argparse
from importlib.metadata import version


def main() -> None:
    package_version = version("image-fingerprint")
    parser = build_parser(package_version=package_version)
    parser.parse_args()
    parser.print_help()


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
    return parser


if __name__ == "__main__":
    main()
