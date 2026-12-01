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
