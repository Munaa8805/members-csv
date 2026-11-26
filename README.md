# members-csv

[![CI](https://github.com/YOUR_USERNAME/members-csv/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/members-csv/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

Read member records from CSV files. Use it as a **Python library** in your own
code, or as a **command-line tool**.

- No dependencies, just the Python standard library
- Fully type-hinted (ships `py.typed`) for editor autocomplete and mypy
- Streams large files row by row
- Clear, catchable exceptions with line numbers

---

## Installation

Requires Python 3.9 or newer.

```bash
# Latest from GitHub
pip install git+https://github.com/YOUR_USERNAME/members-csv.git

# A specific release (recommended for applications)
pip install git+https://github.com/YOUR_USERNAME/members-csv.git@v0.1.0
```

In `requirements.txt`:

```text
members-csv @ git+https://github.com/YOUR_USERNAME/members-csv.git@v0.1.0
```

In another project's `pyproject.toml`:

```toml
dependencies = [
    "members-csv @ git+https://github.com/YOUR_USERNAME/members-csv.git@v0.1.0",
]
```

---

## Quick start

### As a library

```python
from members_csv import read_members

for member in read_members("members.csv"):
    print(member.first_name, member.last_name)
```

Just the names:

```python
from members_csv import read_names

names = read_names("members.csv")  # ["Burk Manvelle", "Ingram Mulryan", ...]
```

### As a command-line tool

Installing the package adds a `members-csv` command:

```bash
members-csv members.csv                  # one "First Last" per line
members-csv members.csv --limit 5        # first 5 only
members-csv members.csv --format json    # JSON array of records
members-csv members.csv --format csv     # first_name,last_name CSV
cat members.csv | members-csv -          # read from stdin
python -m members_csv members.csv        # same thing, without the script
```

| Option | Description |
|---|---|
| `file` | Path to the CSV file, or `-` for stdin |
| `-f, --format {text,csv,json}` | Output format (default `text`) |
| `-n, --limit N` | Print at most `N` members |
| `--skip-invalid` | Skip malformed rows instead of failing |
| `--encoding ENC` | File encoding (default `utf-8`) |
| `-V, --version` | Print the version and exit |

Exit codes: `0` success, `1` the file was missing or invalid, `2` bad arguments.

---

## CSV format

The file needs a header row. **Required** columns:

| Column | Type | Notes |
|---|---|---|
| `first_name` | text | |
| `last_name` | text | |

**Optional** columns, which map to `Member` attributes:

| Column | `Member` attribute | Type |
|---|---|---|
| `id` | `id` | `int` (must be a whole number) |
| `email` | `email` | `str` |
| `gender` | `gender` | `str` |
| `ip_address` | `ip_address` | `str` |

Any other columns are kept in `member.extra` as a `dict[str, str]`.

Parsing rules:

- Column order does not matter.
- Whitespace around headers and values is trimmed.
- Empty optional cells become `None`.
- Blank lines are skipped.
- A UTF-8 byte order mark (BOM), which Excel adds, is ignored.

Example:

```csv
id,first_name,last_name,email,gender,ip_address
1,Burk,Manvelle,bmanvelle0@google.it,Male,213.50.69.21
```

A 1,000-row sample is included at [`examples/members.csv`](examples/members.csv).

---

## API reference

Import everything from the top-level package: `from members_csv import ...`

### `read_members(source, *, encoding="utf-8", skip_invalid=False) -> list[Member]`

Reads every row into a list.

- **`source`**: a file path (`str` or `pathlib.Path`) **or** an open text
  file object (`io.StringIO`, `sys.stdin`, an uploaded file, ...). File objects
  you pass in are not closed for you.
- **`encoding`**: used only when `source` is a path.
- **`skip_invalid`**: skip malformed rows instead of raising `InvalidRowError`.

### `iter_members(source, *, encoding="utf-8", skip_invalid=False) -> Iterator[Member]`

Same as `read_members`, but returns a generator that reads one row at a time.
Use it for large files:

```python
from members_csv import iter_members

for member in iter_members("huge.csv"):
    process(member)
```

### `read_names(source, **kwargs) -> list[str]`

Returns `"First Last"` for each row, in file order. Takes the same keyword
arguments as `read_members`.

### `Member`

A frozen (immutable) dataclass:

```python
@dataclass(frozen=True)
class Member:
    first_name: str
    last_name: str
    id: int | None = None
    email: str | None = None
    gender: str | None = None
    ip_address: str | None = None
    extra: dict[str, str] = {}

    @property
    def full_name(self) -> str: ...  # "First Last"
```

Convert it to a dict with `dataclasses.asdict(member)`.

### Exceptions

Every exception this library raises inherits from `MembersCSVError`:

```
MembersCSVError
├── MissingColumnsError   .missing: list[str], .found: list[str]
└── InvalidRowError       .line_number: int, .reason: str
```

| Exception | Raised when |
|---|---|
| `MissingColumnsError` | The header has no `first_name` or no `last_name` column (this includes an empty file) |
| `InvalidRowError` | `id` is not an integer, or both name cells are empty |
| `FileNotFoundError` (built-in) | The path does not exist |

```python
from members_csv import read_members, MembersCSVError, MissingColumnsError

try:
    members = read_members(path)
except MissingColumnsError as e:
    print("Bad header, missing:", e.missing)
except MembersCSVError as e:
    print("Could not read file:", e)
```

---

## Integration examples

**Flask/FastAPI file upload**: wrap the uploaded bytes in a text stream:

```python
import io
from members_csv import read_members

text = io.TextIOWrapper(uploaded_file.file, encoding="utf-8")
members = read_members(text)
```

**pandas**:

```python
import pandas as pd
from dataclasses import asdict
from members_csv import read_members

df = pd.DataFrame(asdict(m) for m in read_members("members.csv"))
```

**Lookup by id**:

```python
by_id = {m.id: m for m in read_members("members.csv")}
```

---

## Development

```bash
git clone https://github.com/YOUR_USERNAME/members-csv.git
cd members-csv
python3 -m venv venv && source venv/bin/activate
pip install --upgrade pip
pip install -e ".[dev]"

pytest                              # tests + doctests
pytest tests/test_reader.py::test_skip_invalid   # a single test
ruff check . && ruff format .       # lint and format
mypy                                # type check (strict)
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
