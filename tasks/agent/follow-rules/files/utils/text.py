import logging

log = logging.getLogger(__name__)


def title_case(s: str) -> str:
    """Capitalize every word."""
    return " ".join(w.capitalize() for w in s.split())
