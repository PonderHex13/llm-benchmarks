import argparse
import csv
import io
import json
import sys

from . import storage


def export(notes, fmt):
    if fmt == "json":
        return json.dumps(notes, indent=2, ensure_ascii=False) + "\n"
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "title", "tags", "created"])
    for n in notes:
        w.writerow([n["id"], n["title"], ";".join(n["tags"]), n["created"]])
    return buf.getvalue()


def main(argv=None):
    p = argparse.ArgumentParser(prog="notes")
    p.add_argument("--db", default="notes.json")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("title")
    a.add_argument("--tag", action="append", default=[])
    ls = sub.add_parser("list")
    ls.add_argument("--tag")
    ex = sub.add_parser("export")
    ex.add_argument("--format", choices=["json", "csv"], default="json")
    ex.add_argument("--tag")
    ex.add_argument("--output")
    args = p.parse_args(argv)

    if args.cmd == "add":
        n = storage.add_note(args.db, args.title, args.tag)
        print(f"Added note {n['id']}")
    elif args.cmd == "list":
        for n in storage.list_notes(args.db, args.tag):
            print(f"{n['id']:>3}  {n['title']}  [{', '.join(n['tags'])}]")
    elif args.cmd == "export":
        notes = storage.list_notes(args.db, args.tag)
        text = export(notes, args.format)
        if args.output:
            with open(args.output, "w", newline="", encoding="utf-8") as f:
                f.write(text)
            print(f"Exported {len(notes)} notes to {args.output}", file=sys.stderr)
        else:
            sys.stdout.write(text)


if __name__ == "__main__":
    main()
