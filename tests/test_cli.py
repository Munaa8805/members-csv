import io
import json
from pathlib import Path

from members_csv.cli import main

SAMPLE = str(Path(__file__).parent / "data" / "sample.csv")


def test_text_output(capsys):
    assert main([SAMPLE]) == 0
    assert capsys.readouterr().out == "Burk Manvelle\nIngram Mulryan\nLancelot Shelly\n"


def test_limit(capsys):
    assert main([SAMPLE, "--limit", "1"]) == 0
    assert capsys.readouterr().out == "Burk Manvelle\n"


def test_json_output(capsys):
    assert main([SAMPLE, "-f", "json", "-n", "1"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data[0]["first_name"] == "Burk"
    assert data[0]["id"] == 1


def test_csv_output(capsys):
    assert main([SAMPLE, "-f", "csv", "-n", "1"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines == ["first_name,last_name", "Burk,Manvelle"]


def test_stdin(capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("first_name,last_name\nAda,Lovelace\n"))
    assert main(["-"]) == 0
    assert capsys.readouterr().out == "Ada Lovelace\n"


def test_missing_file(capsys):
    assert main(["nope.csv"]) == 1
    assert "file not found" in capsys.readouterr().err


def test_bad_header(capsys, tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("name\nAda\n")
    assert main([str(p)]) == 1
    assert "missing required column" in capsys.readouterr().err
