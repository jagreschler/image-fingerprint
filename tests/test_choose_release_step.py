from scripts.commands.choose_release_step import ChooseReleaseStep
from scripts.commands.choose_release_step import main

RELEASE_SUBJECT = "Merge pull request #36 from jagreschler/develop"
FEATURE_SUBJECT = "Merge pull request #37 from jagreschler/IMF-37-skip-release-sync-tagging"


def test_a_release_merge_synced_onto_develop_is_skipped() -> None:
    step = _step(event="push", base="develop", subject=RELEASE_SUBJECT)
    assert step == "skip"


def test_a_release_merge_into_main_promotes_the_full_release() -> None:
    step = _step(event="push", base="main", subject=RELEASE_SUBJECT)
    assert step == "full-release"


def test_a_feature_pull_request_merged_into_develop_is_a_pre_release() -> None:
    step = _step(
        event="pull_request",
        base="develop",
        merged=True,
        head="IMF-37-skip-release-sync-tagging",
        subject=FEATURE_SUBJECT,
    )
    assert step == "pre-release"


def test_a_commit_that_already_has_a_version_tag_is_skipped() -> None:
    step = _step(
        event="pull_request",
        base="develop",
        merged=True,
        head="IMF-37-skip-release-sync-tagging",
        subject=FEATURE_SUBJECT,
        tags=("v0.37.0",),
    )
    assert step == "skip"


def test_a_closed_pull_request_that_was_not_merged_is_skipped() -> None:
    step = _step(
        event="pull_request",
        base="develop",
        merged=False,
        head="IMF-37-skip-release-sync-tagging",
        subject=FEATURE_SUBJECT,
    )
    assert step == "skip"


def test_main_prints_skip_for_the_release_sync(capsys) -> None:
    exit_code = main(
        [
            "--event",
            "push",
            "--base",
            "develop",
            "--merged",
            "false",
            "--head",
            "",
            "--subject",
            RELEASE_SUBJECT,
            "--tags",
            "",
        ]
    )
    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.out == "skip\n"


def test_main_prints_pre_release_for_a_feature_merge(capsys) -> None:
    exit_code = main(
        [
            "--event",
            "pull_request",
            "--base",
            "develop",
            "--merged",
            "true",
            "--head",
            "IMF-37-skip-release-sync-tagging",
            "--subject",
            FEATURE_SUBJECT,
            "--tags",
            "",
        ]
    )
    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.out == "pre-release\n"


def _step(
    *,
    event: str,
    base: str,
    subject: str,
    merged: bool = False,
    head: str = "",
    tags: tuple[str, ...] = (),
) -> str:
    command = ChooseReleaseStep()
    return command.call(
        event=event,
        base=base,
        merged=merged,
        head=head,
        subject=subject,
        tags=tags,
    )
