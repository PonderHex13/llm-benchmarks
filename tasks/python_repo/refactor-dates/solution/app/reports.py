from .dates import parse_date


def month_key(text: str) -> str:
    """'30.11.2026' -> '2026-11'"""
    d = parse_date(text)
    return f"{d.year}-{d.month:02d}"
