---
status: ratified
date: 2026-12-03
---

# 0011: Interim PyPI distribution name

## Context

Decision 0005 chose `stations` as the future PyPI distribution name. That name
is already registered to an unrelated project, so the Python reference package
cannot be published under that distribution name unless PyPI transfers it.
The package lives under `python/` because the repository also owns the
language-neutral contract and pattern language.

## Decision

1. Use `stations-pattern` as the PyPI distribution name while the PEP 541
   request for `stations` is pending.
2. Keep the import package and command-line executable named `stations`.
   Installing `stations-pattern` provides `import stations` and the `stations`
   command.
3. This changes only the distribution name selected by decision 0005. It does
   not change the Python package layout, import namespace, CLI name, or
   language-neutral project name. Revisit the distribution name if PyPI
   transfers `stations` before the first public release.

## Consequences

- Consumer dependency declarations use `stations-pattern` as the distribution
  name while imports continue to use `stations`.
- Release versioning remains in `python/pyproject.toml` and uses `verkit` with
  `--project-root python`.
