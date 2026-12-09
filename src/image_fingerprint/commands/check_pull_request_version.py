import os
import sys
from pathlib import Path

from image_fingerprint.commands.read_project_version import ReadProjectVersion


class CheckPullRequestVersion:
    def __init__(self, *, version: str, pull_request_number: int):
        self.version = version
        self.pull_request_number = pull_request_number

    def call(self) -> None:
        expected = f"0.{self.pull_request_number}.0"
        if self.version == expected:
            return
        raise ValueError(f"Set version in pyproject.toml to {expected}")


def main() -> int:
    number_text = os.environ.get("PR_NUMBER", "").strip()
    if number_text == "":
        print("PR_NUMBER is required", file=sys.stderr)
        return 1
    number = int(number_text)
    path = Path(os.environ.get("PYPROJECT", "pyproject.toml"))
    text = path.read_text(encoding="utf-8")
    version = ReadProjectVersion(text=text).call()
    try:
        CheckPullRequestVersion(version=version, pull_request_number=number).call()
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
