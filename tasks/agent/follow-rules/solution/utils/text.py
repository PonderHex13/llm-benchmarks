import logging
import re

log = logging.getLogger(__name__)


def title_case(s: str) -> str:
    """Capitalize every word."""
    return " ".join(w.capitalize() for w in s.split())


def safe_filename(name: str) -> str:
    """Turn any string into a safe, lowercase file name (max 64 chars)."""
    s = re.sub(r"[^a-z0-9_.\-]", "", name.lower().replace(" ", "_"))[:64]
    if not s:
        log.debug("empty file name after cleaning: %r", name)
        return "untitled"
    return s
