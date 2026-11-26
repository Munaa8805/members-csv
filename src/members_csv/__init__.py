"""members_csv: read member records from CSV files.

Quick start::

    from members_csv import read_members

    for member in read_members("members.csv"):
        print(member.first_name, member.last_name)

Public API:
    Member               -- dataclass for one row
    read_members()       -- read all rows into a list
    iter_members()       -- read rows lazily (large files)
    read_names()         -- list of "First Last" strings
    MembersCSVError      -- base class of every exception raised here
    MissingColumnsError  -- header lacks first_name/last_name
    InvalidRowError      -- a data row is malformed
"""

from .exceptions import InvalidRowError, MembersCSVError, MissingColumnsError
from .models import Member
from .reader import REQUIRED_COLUMNS, iter_members, read_members, read_names

__version__ = "0.1.0"

__all__ = [
    "Member",
    "read_members",
    "iter_members",
    "read_names",
    "REQUIRED_COLUMNS",
    "MembersCSVError",
    "MissingColumnsError",
    "InvalidRowError",
    "__version__",
]
