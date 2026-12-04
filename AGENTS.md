# Stations repository

The Python distribution is a package within this language-neutral repository.
Its PyPI name is `stations-pattern`; the import package and CLI are `stations`.
Packaging metadata and release version live in `python/pyproject.toml`.

## Version and release workflow

- Use `verkit` for version bumps and Git tags; do not hand-edit the version.
- From this repository root, run `stations version release <major|minor|patch>`.
- This delegates to `verkit release <part> --project-root python`; add `--no-push`
  to prepare the commit and tag locally.
- `verkit release` commits the version change, creates a `vX.Y.Z` tag, and pushes
  the branch and tag by default. Add `--no-push` to prepare the release locally.
- The distribution version is read from installed metadata by `stations.__version__`.
- `stations` is already registered on PyPI to an unrelated project. Use
  `stations-pattern` for the Python distribution while the PEP 541 request is
  pending.
