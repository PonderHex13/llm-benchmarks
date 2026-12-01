import csv

from .dates import parse_date


def import_rows(path):
    """Read a CSV with columns date,amount; return list of (date, float)."""
    with open(path, newline="") as f:
        return [(parse_date(r["date"]), float(r["amount"])) for r in csv.DictReader(f)]
