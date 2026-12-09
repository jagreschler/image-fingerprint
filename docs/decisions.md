# Decisions

## 2026-12-08 — New repo, src layout, Git flow

This work lives in a new repository so the fingerprint library can be installed and tested on its own, apart from any photo app that uses it later.

**Src layout** means the installable code sits in `src/image_fingerprint/` rather than a package folder at the repository root. Tests and scripts then import the installed package, which matches what a user gets from `pip install`.

**Git flow** means everyday changes merge into `develop` through pull requests. `main` stays the stable line and is not the target of this work. Version numbers follow the pull request: this setup is `0.1.0` because it is pull request 1.
