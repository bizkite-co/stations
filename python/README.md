# stations-pattern (Python reference package)

Language-facing surface for the [stations](../) pattern language.

The PyPI distribution is named `stations-pattern`; the Python import package
and CLI remain `stations`.

## Status

- **Protocols** — pure `typing.Protocol` surface (`stations.protocols`).
- **LocalPathBackend + S3PathBackend** — PathBackend with claim CAS primitives
  (`create_if_absent`, `replace_if_match`) and `stations.backends.claim` helpers.
  Claim is create-if-absent of a sibling `{id}.lease`, not a rename of the payload
  (GLOSSARY § Claim / lease; CONCURRENCY §2).
- **Queue / log / index edges** — `PathQueueEdge`, `PathLogEdge`, `PathIndexEdge`.
- **Engines** — `DefaultTransformEngine` and `DefaultCompactor` (the Protocol
  `TransformEngine` / `Compactor` implementations). Decision 0006 Phase 3 is
  *consumer cutover* of cocli production loops onto these engines, not a future
  package deliverable.
- **`@transform` + ApplicationBuilder** — decorator ergonomics and assembly-time
  graph validation (decision 0008 / Burr lesson).
- **`stations inspect`** — read-only terminal inspector for conforming station roots.

## Install (consumers)

Until PyPI publish, depend by path or git:

```toml
# pyproject.toml
dependencies = [
  "stations-pattern @ git+https://github.com/bizkite-co/stations.git#subdirectory=python",
]
```

or for local hacking:

```bash
uv add --editable /path/to/stations/python
```

## CLI

From the repository root, set up the Python environment and invoke the CLI with uv:

```bash
uv sync --project python
uv run --project python stations inspect .
```

After activating `python/.venv`, the `stations` command is available directly.

```bash
stations inspect /path/to/station-or-queues-root
stations inspect --plain --no-leases ./queues/gm-list
python -m stations inspect .
```

## Version and release

The CLI delegates version releases to `verkit`, which must be installed and on
`PATH`:

```bash
uv run --project python stations version
uv run --project python stations version release patch
uv run --project python stations version release patch --no-push
```

From the repository root, Stations selects `python/pyproject.toml` and passes it to
verkit. The default release commits the version bump, creates a `vX.Y.Z` tag, and pushes
the branch and tag. Use `--no-push` to keep the release local. `verkit` must also be
installed and available on `PATH` for release commands.

## Decorator

```python
from stations import StationDecl, transform, ApplicationBuilder

pending = StationDecl("pending", "queues/x/pending", model=InModel)
done = StationDecl("completed", "queues/x/completed", model=OutModel)

@transform(from_station=pending, to_station=done)
def promote(item: InModel) -> OutModel:
    return OutModel(...)

app = (
    ApplicationBuilder()
    .with_station(pending)
    .with_station(done)
    .with_transform(promote)
    .build()
)
```

## Layout

```
python/
├── pyproject.toml
├── README.md
└── src/stations/
    ├── __init__.py
    ├── protocols.py
    ├── station.py          # StationDecl
    ├── transform.py        # @transform + ApplicationBuilder
    ├── engine.py           # DefaultTransformEngine
    ├── edges.py            # PathQueueEdge / PathLogEdge / PathIndexEdge
    ├── compactor.py        # DefaultCompactor
    ├── inspect.py          # read-only aggregation + render
    ├── cli.py              # stations inspect
    └── backends/
        ├── local.py        # LocalPathBackend
        └── s3.py           # S3PathBackend
```

## Normative docs (repo root)

- `../GLOSSARY.md`, `../spec/*`, `../decisions/0005`, `../decisions/0008`,
  `../decisions/0011`
