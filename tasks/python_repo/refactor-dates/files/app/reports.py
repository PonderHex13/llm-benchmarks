from datetime import datetime


def _to_date(text):
    for fmt in ("%d.%m.%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    return None


def month_key(text: str) -> str:
    """'30.11.2026' -> '2026-11'"""
    d = _to_date(text)
    return f"{d.year}-{d.month:02d}"
