"""Command-line interface: ``members-csv`` or ``python -m members_csv``."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import asdict
from typing import List, Optional, Sequence

from . import __version__
from .exceptions import MembersCSVError
from .models import Member
from .reader import iter_members


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="members-csv",
        description="Read a members CSV file and print first and last names.",
        epilog="Example: members-csv examples/members.csv --limit 5",
    )
    parser.add_argument("file", help="path to the CSV file, or '-' to read from stdin")
    parser.add_argument(
        "-f",
        "--format",
        choices=["text", "csv", "json"],
        default="text",
        help="output format (default: text, one 'First Last' per line)",
    )
    parser.add_argument("-n", "--limit", type=int, metavar="N", help="print at most N members")
    parser.add_argument(
        "--skip-invalid", action="store_true", help="skip malformed rows instead of failing"
    )
    parser.add_argument("--encoding", default="utf-8", help="file encoding (default: utf-8)")
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _write(members: List[Member], fmt: str) -> None:
    out = sys.stdout
    if fmt == "text":
        for m in members:
            out.write(m.full_name + "\n")
    elif fmt == "csv":
        writer = csv.writer(out)
        writer.writerow(["first_name", "last_name"])
        writer.writerows([m.first_name, m.last_name] for m in members)
    else:
        rows = [{k: v for k, v in asdict(m).items() if k != "extra"} for m in members]
        json.dump(rows, out, indent=2)
        out.write("\n")


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run the CLI and return a process exit code (0 on success, 1 on error)."""
    args = _build_parser().parse_args(argv)
    if args.limit is not None and args.limit < 0:
        print("members-csv: error: --limit must be 0 or greater", file=sys.stderr)
        return 2

    source = sys.stdin if args.file == "-" else args.file
    try:
        members: List[Member] = []
        for m in iter_members(source, encoding=args.encoding, skip_invalid=args.skip_invalid):
            if args.limit is not None and len(members) >= args.limit:
                break
            members.append(m)
    except FileNotFoundError:
        print(f"members-csv: error: file not found: {args.file}", file=sys.stderr)
        return 1
    except MembersCSVError as e:
        print(f"members-csv: error: {e}", file=sys.stderr)
        return 1

    _write(members, args.format)
    return 0


if __name__ == "__main__":
    sys.exit(main())
