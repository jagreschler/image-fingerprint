from image_fingerprint.commands.build_prerelease_notes import BuildPrereleaseNotes


def _notes(*, body: str, title: str) -> str:
    return BuildPrereleaseNotes(
        body=body,
        title=title,
        pull_request_number=3,
        repository="jagreschler/image-fingerprint",
    ).call()


def test_notes_use_the_section_and_link_the_pull_request() -> None:
    body = "\n".join(
        [
            "## What this does and why",
            "Each merged pull request is a numbered snapshot.",
            "## How",
            "The workflow tags the merge commit.",
        ]
    )
    notes = _notes(body=body, title="Version per pull request")
    lines = notes.strip().splitlines()
    assert "Each merged pull request is a numbered snapshot." in notes
    assert "The workflow tags the merge commit." not in notes
    assert "Version per pull request" not in notes
    assert lines[-1] == "https://github.com/jagreschler/image-fingerprint/pull/3"


def test_missing_section_uses_the_title_and_the_link() -> None:
    body = "## Summary\nA writeup that is not the section."
    notes = _notes(body=body, title="Version per pull request")
    lines = notes.strip().splitlines()
    assert "Version per pull request" in notes
    assert "A writeup that is not the section." not in notes
    assert lines[-1] == "https://github.com/jagreschler/image-fingerprint/pull/3"


def test_blank_section_uses_the_title() -> None:
    body = "## What this does and why\n\n## Next\nDetails."
    notes = _notes(body=body, title="Version per pull request")
    assert "Version per pull request" in notes
    assert "Details." not in notes


def test_notes_stop_before_the_pull_request_footer() -> None:
    body = "\n".join(
        [
            "## What this does and why",
            "Each merged pull request is a numbered snapshot.",
            "",
            "<!-- CURSOR_AGENT_PR_BODY_END -->",
            "<div>Open in Web</div>",
        ]
    )
    notes = _notes(body=body, title="Version per pull request")
    assert "Each merged pull request is a numbered snapshot." in notes
    assert "Open in Web" not in notes
    assert "CURSOR_AGENT_PR_BODY_END" not in notes
