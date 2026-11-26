# Contributing

Thanks for helping out!

## Setup

```bash
python3 -m venv venv && source venv/bin/activate
pip install --upgrade pip
pip install -e ".[dev]"
```

## Before opening a pull request

CI runs these checks on Python 3.9 to 3.13, and all of them must pass:

```bash
ruff check .
ruff format --check .
mypy
pytest
```

- Add or update tests in `tests/` for every behavior change.
- Public functions need docstrings. They are the API docs.
- Add a line under **Unreleased** in `CHANGELOG.md`.
- The library must stay dependency-free. Dev tools go in `[project.optional-dependencies].dev`.

## Releasing

1. Bump `__version__` in `src/members_csv/__init__.py`.
2. Move the **Unreleased** notes in `CHANGELOG.md` under the new version.
3. Commit, then tag and push: `git tag v0.2.0 && git push --tags`.
4. Create a GitHub Release from the tag (`gh release create v0.2.0 --generate-notes`).
