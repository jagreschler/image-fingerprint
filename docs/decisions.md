# Decisions

## 2026-12-08 — New repo, src layout, Git flow

This work lives in a new repository so the fingerprint library can be installed and tested on its own, apart from any photo app that uses it later.

**Src layout** means the installable code sits in `src/image_fingerprint/` rather than a package folder at the repository root. Tests and scripts then import the installed package, which matches what a user gets from `pip install`.

**Git flow** means everyday changes merge into `develop` through pull requests. `main` stays the stable line and is not the target of this work. Version numbers follow the pull request: this setup is `0.1.0` because it is pull request 1.

## 2026-12-08 — Folders by design pattern, one note per feature

Code folders are named for the design pattern the code implements, not for a product feature. The command-line program is an entry point, so it lives in `src/image_fingerprint/entry_points/`. A new pattern folder is added only when code of that pattern exists.

Each feature gets its own note in `docs/features/`. The note says what the feature does in plain English and lists the source and test files that belong to it. `docs/features.md` stays a short index: one line per feature, linking to that note.

Folders show the role of each piece of code. The feature notes show which files belong together when one feature uses more than one role.
