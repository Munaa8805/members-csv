# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

`members-csv` is a dependency-free Python (>=3.9) library and CLI for reading member records from CSV files. It is distributed via GitHub (`pip install git+https://...`), so the README is the user-facing API documentation and must stay in sync with the code.

## Commands

```bash
source venv/bin/activate
pip install -e ".[dev]"                          # editable install + pytest, ruff, mypy
pytest                                           # tests in tests/ + doctests in src/
pytest tests/test_reader.py::test_skip_invalid   # single test
ruff check . && ruff format --check .            # lint / format (CI fails on either)
mypy                                             # strict type check of src/
members-csv examples/members.csv -n 5            # run the CLI
```

CI (`.github/workflows/ci.yml`) runs all of the above on Python 3.9 to 3.13.

## Architecture

`src/` layout, package `members_csv`:
- `reader.py` holds all parsing logic. `iter_members` is the core generator, and `read_members` / `read_names` are thin wrappers around it. `source` can be a path **or** an open text file object (stdin, StringIO, uploads). File objects passed in are never closed.
- `models.py`: `Member`, a frozen dataclass. Only `first_name`/`last_name` are required. The known optional columns (`id`, `email`, `gender`, `ip_address`) become typed attributes, and any other column goes into `extra`.
- `exceptions.py`: everything the library raises derives from `MembersCSVError`. `InvalidRowError` carries `line_number`.
- `cli.py`: argparse wrapper over `iter_members`. `main(argv)` returns an exit code (0 ok, 1 data/file error, 2 bad args) and is the `members-csv` console script.
- `__init__.py` defines the public API (`__all__`) and `__version__`, which is the single source of the version that hatchling reads.

## Conventions

- Keep Python 3.9 compatible: use `typing.Optional/List/Dict` (the ruff UP rules for `X | None` are disabled on purpose) and `from __future__ import annotations`.
- No runtime dependencies. Dev tools go only in the `dev` extra.
- Docstring examples run as doctests, so keep them executable (or mark them `# doctest: +SKIP`).
- When public behavior changes, update `README.md` (API reference, CSV format) and the `Unreleased` section of `CHANGELOG.md`.
- `examples/members.csv` is 1,000 rows of sample data, and `tests/data/sample.csv` is its first 3 rows, which the tests assert against.
