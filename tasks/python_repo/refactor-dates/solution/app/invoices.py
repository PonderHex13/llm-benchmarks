from datetime import timedelta

from .dates import parse_date


def due_date(issued: str, days: int = 30):
    """Return the due date for an invoice issued on `issued`."""
    return parse_date(issued) + timedelta(days=days)
