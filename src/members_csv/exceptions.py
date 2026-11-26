"""Exceptions raised by members_csv.

All exceptions inherit from :class:`MembersCSVError`, so callers can catch
everything this library raises with a single ``except`` clause.
"""

from __future__ import annotations

from typing import Sequence


class MembersCSVError(Exception):
    """Base class for all errors raised by this library."""


class MissingColumnsError(MembersCSVError):
    """The CSV header is missing one or more required columns.

    Attributes:
        missing: The required column names that were not found.
        found: The column names that were present in the header.
    """

    def __init__(self, missing: Sequence[str], found: Sequence[str]) -> None:
        self.missing = list(missing)
        self.found = list(found)
        super().__init__(
            f"CSV is missing required column(s): {', '.join(self.missing)}. "
            f"Found columns: {', '.join(self.found) or '(none)'}"
        )


class InvalidRowError(MembersCSVError):
    """A data row could not be converted into a :class:`~members_csv.Member`.

    Attributes:
        line_number: 1-based line number in the file (the header is line 1).
        reason: Human-readable description of the problem.
    """

    def __init__(self, line_number: int, reason: str) -> None:
        self.line_number = line_number
        self.reason = reason
        super().__init__(f"Line {line_number}: {reason}")
