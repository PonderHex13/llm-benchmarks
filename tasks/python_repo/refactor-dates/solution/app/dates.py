import re
from datetime import date, datetime

_FORMATS = ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%b %d, %Y")


def parse_date(value: str) -> date:
    s = re.sub(r"\.\s+", ".", str(value).strip())
    for fmt in _FORMATS:
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"unrecognised date: {value!r}")
