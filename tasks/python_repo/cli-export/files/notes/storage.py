import json
from datetime import datetime, timezone
from pathlib import Path


def load(db):
    p = Path(db)
    return json.loads(p.read_text()) if p.exists() else []


def save(db, notes):
    Path(db).write_text(json.dumps(notes, indent=2, ensure_ascii=False))


def add_note(db, title, tags=()):
    notes = load(db)
    note = {
        "id": max((n["id"] for n in notes), default=0) + 1,
        "title": title,
        "tags": sorted(set(tags)),
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    notes.append(note)
    save(db, notes)
    return note


def list_notes(db, tag=None):
    notes = load(db)
    if tag:
        notes = [n for n in notes if tag in n["tags"]]
    return sorted(notes, key=lambda n: n["id"])
