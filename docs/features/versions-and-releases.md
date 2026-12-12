# Versions and releases

Every pull request into `develop` sets `version` in `pyproject.toml` to `0.` plus the pull request number plus `.0`. This pull request is number 3, so the version is `0.3.0`. The git tag uses the same number: `v0.3.0`. The file and the tag stay in agreement.

A check runs on pull requests into `develop`. It fails when `pyproject.toml` has any other version, and the message names the version to write. For pull request 3, a file that still says `0.2.0` fails with `Set version in pyproject.toml to 0.3.0`.

Merging a feature pull request into `develop` tags that merge commit and publishes a GitHub pre-release. The pull request number comes from the merge event. A pre-release is a release people can open. GitHub does not offer it as the latest version, so `main` stays the version people are meant to use. The notes are the text under "What this does and why", then a link to the pull request. If that heading is missing, the notes are the pull request title and the same link. If the tag already exists, or the commit already has a version tag, the job stops. Copying the weekly release merge from `main` back onto `develop` publishes nothing.

A weekly release is a separate pull request from `develop` into `main`, approved by a person. That merge does not create a pre-release. It publishes a full release for the version already in `pyproject.toml`. When the pre-release tag is already there, the job marks that same tag as the latest full release. A tag pushed by hand gets a release only when that tag has no release yet.

The workflows create tags and releases. They do not push commits to `develop` or `main`.

## Main files

- `pyproject.toml`
- `scripts/commands/check_pull_request_version.py`
- `scripts/commands/read_project_version.py`
- `scripts/commands/read_merge_pull_request.py`
- `scripts/commands/choose_release_step.py`
- `scripts/commands/build_prerelease_notes.py`
- `.github/workflows/check-version.yml`
- `.github/workflows/tag-version.yml`
- `.github/workflows/release-on-tag.yml`
- `tests/test_check_pull_request_version.py`
- `tests/test_read_project_version.py`
- `tests/test_read_merge_pull_request.py`
- `tests/test_choose_release_step.py`
- `tests/test_build_prerelease_notes.py`
