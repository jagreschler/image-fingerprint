import argparse
import json
import os
import re
import sys
from pathlib import Path

_HEADING = re.compile(r"\A#{1,6}[ \t]+\S")
_SECTION_HEADING = re.compile(r"\A#{1,6}[ \t]+What this does and why[ \t]*\Z")
_BODY_END = "<!-- CURSOR_AGENT_PR_BODY_END -->"


class BuildPrereleaseNotes:
    def __init__(self, *, body: str | None, title: str, pull_request_number: int, repository: str):
        self.body = body
        self.title = title
        self.pull_request_number = pull_request_number
        self.repository = repository

    def call(self) -> str:
        section = self._section_text()
        link = f"https://github.com/{self.repository}/pull/{self.pull_request_number}"
        if section is None:
            text = self.title.strip()
        else:
            text = section
        if text == "":
            return f"{link}\n"
        notes = f"{text}\n\n{link}\n"
        return notes

    def _section_text(self) -> str | None:
        if self.body is None:
            return None
        unix_text = self.body.replace("\r\n", "\n")
        lines = unix_text.split("\n")
        start = self._section_start(lines)
        if start is None:
            return None
        collected = []
        for line in lines[start:]:
            if _HEADING.match(line):
                break
            if line.strip() == _BODY_END:
                break
            collected.append(line)
        text = "\n".join(collected).strip()
        if text == "":
            return None
        return text

    def _section_start(self, lines: list[str]) -> int | None:
        for index, line in enumerate(lines):
            if _SECTION_HEADING.match(line):
                return index + 1
        return None


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pull-request")
    parser.add_argument("--number")
    options = parser.parse_args(argv)
    payload_path = Path(options.pull_request)
    payload_text = payload_path.read_text(encoding="utf-8")
    payload = json.loads(payload_text)
    notes = BuildPrereleaseNotes(
        body=payload.get("body"),
        title=payload.get("title") or "",
        pull_request_number=int(options.number),
        repository=os.environ["GITHUB_REPOSITORY"],
    ).call()
    sys.stdout.write(notes)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
