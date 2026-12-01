from datetime import datetime, timedelta


def _parse(s):
    return datetime.strptime(s, "%Y-%m-%d").date()


def due_date(issued: str, days: int = 30):
    """Return the due date for an invoice issued on `issued`."""
    return _parse(issued) + timedelta(days=days)
