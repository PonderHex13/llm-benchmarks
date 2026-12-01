import csv
from datetime import datetime


def parse_day(s):
    s = s.strip()
    if "-" in s:
        y, m, d = s.split("-")
    else:
        d, m, y = s.replace("/", ".").split(".")
    return datetime(int(y), int(m), int(d)).date()


def import_rows(path):
    """Read a CSV with columns date,amount; return list of (date, float)."""
    with open(path, newline="") as f:
        return [(parse_day(r["date"]), float(r["amount"])) for r in csv.DictReader(f)]
