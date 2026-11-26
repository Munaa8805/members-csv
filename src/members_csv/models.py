"""Data model for a single member record."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass(frozen=True)
class Member:
    """One row of a members CSV file.

    Only ``first_name`` and ``last_name`` are required. The other known
    columns are optional and are ``None`` when the column is missing or the
    cell is empty. Any columns this library does not know about are kept,
    unchanged, in :attr:`extra`.

    Attributes:
        first_name: The member's given name. Leading/trailing whitespace is stripped.
        last_name: The member's family name. Leading/trailing whitespace is stripped.
        id: Numeric identifier from the ``id`` column, if present.
        email: Value of the ``email`` column, if present.
        gender: Value of the ``gender`` column, if present.
        ip_address: Value of the ``ip_address`` column, if present.
        extra: Any other columns in the row, mapped column name -> raw string value.

    Example:
        >>> m = Member(first_name="Ada", last_name="Lovelace")
        >>> m.full_name
        'Ada Lovelace'
    """

    first_name: str
    last_name: str
    id: Optional[int] = None
    email: Optional[str] = None
    gender: Optional[str] = None
    ip_address: Optional[str] = None
    extra: Dict[str, str] = field(default_factory=dict, compare=False)

    @property
    def full_name(self) -> str:
        """First and last name joined by a single space."""
        return f"{self.first_name} {self.last_name}".strip()
