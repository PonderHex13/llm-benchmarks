"""Small text helpers used across the project."""


def slugify(text: str) -> str:
    """'Hello World!' -> 'hello-world'"""
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
        elif out and out[-1] != "-":
            out.append("-")
    return "".join(out).strip("-")


def truncate(text: str, width: int) -> str:
    """Cut text to width characters, ending with '...' if it was cut."""
    return text if len(text) <= width else text[: max(width - 3, 0)] + "..."


def parse_duration(s: str) -> int:
    """'1d2h30m15s' -> seconds. Raises ValueError for invalid input."""
    import re
    if not isinstance(s, str) or not re.fullmatch(r"(\d+d)?(\d+h)?(\d+m)?(\d+s)?", s) or not s:
        raise ValueError(f"invalid duration: {s!r}")
    mult = {"d": 86400, "h": 3600, "m": 60, "s": 1}
    return sum(int(n) * mult[u] for n, u in re.findall(r"(\d+)([dhms])", s))
