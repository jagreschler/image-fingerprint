import argparse
import re
import sys

_MERGE_SUBJECT = re.compile(r"\AMerge pull request #(\d+)\b")


class ReadMergePullRequest:
    def __init__(self, *, subject: str):
        self.subject = subject

    def call(self) -> int | None:
        match = _MERGE_SUBJECT.match(self.subject)
        if match is None:
            return None
        number = int(match.group(1))
        return number


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--subject")
    options = parser.parse_args(argv)
    number = ReadMergePullRequest(subject=options.subject).call()
    if number is None:
        return 0
    print(f"NUMBER={number}")
    print(f"TAG=v0.{number}.0")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
