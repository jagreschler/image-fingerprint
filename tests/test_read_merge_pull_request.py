from scripts.commands.read_merge_pull_request import ReadMergePullRequest
from scripts.commands.read_merge_pull_request import main


def test_merge_subject_yields_the_pull_request_number() -> None:
    subject = "Merge pull request #3 from jagreschler/IMF-3-version-per-pr"
    number = ReadMergePullRequest(subject=subject).call()
    assert number == 3


def test_other_subjects_are_not_merged_pull_requests() -> None:
    subjects = [
        "Set the version for this pull request.",
        "Fix the hash (#3)",
        "merge pull request #3 from someone/branch",
        " Merge pull request #3 from someone/branch",
        "Merge pull request #3from someone/branch",
    ]
    for subject in subjects:
        number = ReadMergePullRequest(subject=subject).call()
        assert number is None


def test_main_prints_the_pull_request_number(capsys) -> None:
    subject = "Merge pull request #3 from owner/branch"
    exit_code = main(["--subject", subject])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.out == "NUMBER=3\n"


def test_main_prints_nothing_for_an_ordinary_commit(capsys) -> None:
    exit_code = main(["--subject", "Group similar photos"])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.out == ""
