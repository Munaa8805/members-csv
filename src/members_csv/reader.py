"""Functions for reading members from CSV files."""

from __future__ import annotations

import csv
import os
from contextlib import contextmanager
from typing import IO, Dict, Iterator, List, Optional, Union

from .exceptions import InvalidRowError, MissingColumnsError
from .models import Member

#: Columns that must be present in the CSV header.
REQUIRED_COLUMNS = ("first_name", "last_name")

#: Optional columns that map onto :class:`Member` attributes.
KNOWN_COLUMNS = ("id", "email", "gender", "ip_address")

Source = Union[str, "os.PathLike[str]", IO[str]]


@contextmanager
def _open_source(source: Source, encoding: str) -> Iterator[IO[str]]:
    if hasattr(source, "read"):
        yield source  # type: ignore[misc]  # caller owns the file object
    else:
        # utf-8-sig transparently drops a BOM written by Excel.
        if encoding.lower().replace("_", "-") == "utf-8":
            encoding = "utf-8-sig"
        with open(source, newline="", encoding=encoding) as f:
            yield f


def _clean(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    value = value.strip()
    return value or None


def _row_to_member(row: Dict[str, str], line_number: int) -> Member:
    first = _clean(row.get("first_name"))
    last = _clean(row.get("last_name"))
    if first is None and last is None:
        raise InvalidRowError(line_number, "first_name and last_name are both empty")

    raw_id = _clean(row.get("id"))
    member_id: Optional[int] = None
    if raw_id is not None:
        try:
            member_id = int(raw_id)
        except ValueError:
            raise InvalidRowError(line_number, f"id {raw_id!r} is not an integer") from None

    known = set(REQUIRED_COLUMNS) | set(KNOWN_COLUMNS)
    extra = {k: v for k, v in row.items() if k is not None and k not in known}

    return Member(
        first_name=first or "",
        last_name=last or "",
        id=member_id,
        email=_clean(row.get("email")),
        gender=_clean(row.get("gender")),
        ip_address=_clean(row.get("ip_address")),
        extra=extra,
    )


def iter_members(
    source: Source,
    *,
    encoding: str = "utf-8",
    skip_invalid: bool = False,
) -> Iterator[Member]:
    """Yield members from a CSV file one at a time.

    Rows are parsed lazily, so this is suitable for very large files.

    Args:
        source: A path to a CSV file, or an already-open text file object
            (for example ``io.StringIO`` or ``sys.stdin``). File objects are
            not closed by this function.
        encoding: Text encoding used when ``source`` is a path. A UTF-8 byte
            order mark is ignored automatically.
        skip_invalid: If ``True``, rows that cannot be parsed are skipped
            silently instead of raising :class:`InvalidRowError`.

    Yields:
        One :class:`Member` per data row. Completely blank lines are ignored.

    Raises:
        FileNotFoundError: ``source`` is a path that does not exist.
        MissingColumnsError: The header lacks ``first_name`` or ``last_name``.
        InvalidRowError: A row is malformed and ``skip_invalid`` is ``False``.

    Example:
        >>> import io
        >>> data = io.StringIO("first_name,last_name\\nAda,Lovelace\\n")
        >>> [m.full_name for m in iter_members(data)]
        ['Ada Lovelace']
    """
    with _open_source(source, encoding) as f:
        reader = csv.DictReader(f)
        header = [h.strip() for h in (reader.fieldnames or [])]
        reader.fieldnames = header
        missing = [c for c in REQUIRED_COLUMNS if c not in header]
        if missing:
            raise MissingColumnsError(missing, header)

        for row in reader:
            try:
                yield _row_to_member(row, reader.line_num)
            except InvalidRowError:
                if not skip_invalid:
                    raise


def read_members(
    source: Source,
    *,
    encoding: str = "utf-8",
    skip_invalid: bool = False,
) -> List[Member]:
    """Read every member from a CSV file into a list.

    This takes the same arguments as :func:`iter_members` and raises the
    same exceptions. Use :func:`iter_members` instead for very large files.

    Example:
        >>> members = read_members("examples/members.csv")  # doctest: +SKIP
        >>> members[0].full_name                              # doctest: +SKIP
        'Burk Manvelle'
    """
    return list(iter_members(source, encoding=encoding, skip_invalid=skip_invalid))


def read_names(source: Source, **kwargs: object) -> List[str]:
    """Return each member's full name (``"First Last"``) in file order.

    A shortcut for ``[m.full_name for m in read_members(source)]``. Takes the
    same keyword arguments as :func:`read_members`.
    """
    return [m.full_name for m in iter_members(source, **kwargs)]  # type: ignore[arg-type]
