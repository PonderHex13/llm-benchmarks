import csv, io, json, os, subprocess, sys
import pytest

NOTES = [
    {"id": 2, "title": 'Buy "milk", eggs', "tags": ["home", "shop"], "created": "2026-11-02T10:00:00+00:00"},
    {"id": 1, "title": "Fix CI", "tags": ["work"], "created": "2026-11-01T09:00:00+00:00"},
    {"id": 3, "title": "Plan trip", "tags": ["home"], "created": "2026-11-03T08:00:00+00:00"},
]

@pytest.fixture
def db(tmp_path):
    p = tmp_path / "db.json"
    p.write_text(json.dumps(NOTES))
    return p

def run(db, *args):
    return subprocess.run([sys.executable, "-m", "notes.cli", "--db", str(db), "export", *args],
                          capture_output=True, text=True, cwd=os.getcwd())

def test_json_default_sorted(db):
    r = run(db)
    assert r.returncode == 0, r.stderr
    assert [n["id"] for n in json.loads(r.stdout)] == [1, 2, 3]
    assert json.loads(r.stdout)[1] == NOTES[0]

def test_json_tag_filter(db):
    assert [n["id"] for n in json.loads(run(db, "--tag", "home").stdout)] == [2, 3]

def test_csv(db):
    r = run(db, "--format", "csv")
    rows = list(csv.reader(io.StringIO(r.stdout)))
    assert rows[0] == ["id", "title", "tags", "created"]
    assert rows[2] == ["2", 'Buy "milk", eggs', "home;shop", "2026-11-02T10:00:00+00:00"]
    assert len(rows) == 4

def test_csv_tag(db):
    rows = list(csv.reader(io.StringIO(run(db, "--format", "csv", "--tag", "work").stdout)))
    assert [r[0] for r in rows[1:]] == ["1"]

def test_output_file(db, tmp_path):
    out = tmp_path / "out.csv"
    r = run(db, "--format", "csv", "--output", str(out))
    assert r.returncode == 0
    assert r.stdout.strip() == ""
    assert f"Exported 3 notes to {out}" in r.stderr
    assert list(csv.reader(out.open()))[1][0] == "1"

def test_bad_format(db):
    assert run(db, "--format", "xml").returncode != 0

def test_existing_commands_still_work(db):
    r = subprocess.run([sys.executable, "-m", "notes.cli", "--db", str(db), "list", "--tag", "work"], capture_output=True, text=True)
    assert "Fix CI" in r.stdout and "Plan trip" not in r.stdout
