from datetime import date
import pytest
from app.dates import parse_date
from app.invoices import due_date
from app.reports import month_key
from app.importer import import_rows

@pytest.mark.parametrize("s", ["2026-11-30", "30.11.2026", "30. 11. 2026", "30/11/2026", "Nov 30, 2026", "  30.11.2026 "])
def test_formats(s):
    assert parse_date(s) == date(2026, 11, 30)

@pytest.mark.parametrize("s", ["31.02.2026", "2026/11/30", "11/30/2026x", "yesterday", "", "30.11.26"])
def test_invalid(s):
    with pytest.raises(ValueError):
        parse_date(s)

def test_returns_date_not_datetime():
    assert type(parse_date("1.2.2026")) is date

def test_invoices():
    assert due_date("30.11.2026", 10) == date(2026, 12, 10)
    assert due_date("2026-01-01") == date(2026, 1, 31)

def test_reports():
    assert month_key("2026-03-05") == "2026-03"
    assert month_key("Dec 1, 2026") == "2026-12"
    with pytest.raises(ValueError):
        month_key("nope")

def test_importer(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("date,amount\n30. 11. 2026,1.5\n\"Nov 1, 2026\",2\n")
    assert import_rows(p) == [(date(2026, 11, 30), 1.5), (date(2026, 11, 1), 2.0)]
