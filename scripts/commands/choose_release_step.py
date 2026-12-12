import argparse
import sys

from scripts.commands.read_merge_pull_request import ReadMergePullRequest


class ChooseReleaseStep:
    def call(
        self,
        *,
        event: str,
        base: str,
        merged: bool,
        head: str,
        subject: str,
        tags: tuple[str, ...],
    ) -> str:
        if self._tagged(tags):
            return "skip"
        if event == "pull_request" and merged and base == "develop" and head != "develop":
            return "pre-release"
        if event == "push" and base == "main":
            number = ReadMergePullRequest(subject=subject).call()
            if number is not None:
                return "full-release"
        return "skip"

    def _tagged(self, tags: tuple[str, ...]) -> bool:
        for tag in tags:
            if len(tag) > 1 and tag.startswith("v") and tag[1].isdigit():
                return True
        return False


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--event")
    parser.add_argument("--base")
    parser.add_argument("--merged")
    parser.add_argument("--head")
    parser.add_argument("--subject")
    parser.add_argument("--tags")
    options = parser.parse_args(argv)
    tags = tuple(tag for tag in options.tags.split() if tag != "")
    step = ChooseReleaseStep().call(
        event=options.event,
        base=options.base,
        merged=options.merged == "true",
        head=options.head,
        subject=options.subject,
        tags=tags,
    )
    print(step)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
