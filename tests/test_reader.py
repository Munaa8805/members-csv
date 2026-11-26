import io
from pathlib import Path

import pytest

from members_csv import (
    InvalidRowError,
    Member,
    MembersCSVError,
    MissingColumnsError,
    iter_members,
    read_members,
    read_names,
)

SAMPLE = Path(__file__).parent / "data" / "sample.csv"


def test_read_members_from_path():
    members = read_members(SAMPLE)
    assert len(members) == 3
    first = members[0]
    assert first == Member(
        first_name="Burk",
        last_name="Manvelle",
        id=1,
        email="bmanvelle0@google.it",
        gender="Male",
        ip_address="213.50.69.21",
    )
    assert first.full_name == "Burk Manvelle"


def test_read_names():
    assert read_names(SAMPLE) == ["Burk Manvelle", "Ingram Mulryan", "Lancelot Shelly"]


def test_accepts_file_object_and_only_required_columns():
    data = io.StringIO("first_name,last_name\nAda,Lovelace\n")
    (m,) = read_members(data)
    assert m.full_name == "Ada Lovelace"
    assert m.id is None and m.email is None


def test_unknown_columns_go_to_extra():
    data = io.StringIO("first_name,last_name,team\nAda,Lovelace,Engines\n")
    (m,) = read_members(data)
    assert m.extra == {"team": "Engines"}


def test_strips_whitespace_and_bom(tmp_path):
    p = tmp_path / "bom.csv"
    p.write_text("﻿ first_name , last_name \n  Ada , Lovelace \n", encoding="utf-8")
    (m,) = read_members(p)
    assert (m.first_name, m.last_name) == ("Ada", "Lovelace")


def test_blank_lines_are_ignored():
    data = io.StringIO("first_name,last_name\nAda,Lovelace\n\nAlan,Turing\n")
    assert read_names(data) == ["Ada Lovelace", "Alan Turing"]


def test_missing_required_column():
    data = io.StringIO("id,first_name\n1,Ada\n")
    with pytest.raises(MissingColumnsError) as exc:
        read_members(data)
    assert exc.value.missing == ["last_name"]
    assert isinstance(exc.value, MembersCSVError)


def test_empty_file_reports_missing_columns():
    with pytest.raises(MissingColumnsError):
        read_members(io.StringIO(""))


def test_invalid_id_raises_with_line_number():
    data = io.StringIO("id,first_name,last_name\n1,Ada,Lovelace\nabc,Alan,Turing\n")
    with pytest.raises(InvalidRowError) as exc:
        read_members(data)
    assert exc.value.line_number == 3


def test_skip_invalid():
    data = io.StringIO("id,first_name,last_name\nabc,Alan,Turing\n2,Ada,Lovelace\n,,\n")
    assert read_names(data, skip_invalid=True) == ["Ada Lovelace"]


def test_iter_members_is_lazy():
    data = io.StringIO("first_name,last_name\nAda,Lovelace\nAlan,Turing\n")
    it = iter_members(data)
    assert next(it).first_name == "Ada"


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        read_members("does-not-exist.csv")
