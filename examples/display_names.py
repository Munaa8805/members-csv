"""Example: print every member's first and last name using the library.

Run from the repository root after installing the package:

    python examples/display_names.py
"""

from pathlib import Path

from members_csv import read_members

CSV_PATH = Path(__file__).parent / "members.csv"

for member in read_members(CSV_PATH):
    print(member.first_name, member.last_name)
