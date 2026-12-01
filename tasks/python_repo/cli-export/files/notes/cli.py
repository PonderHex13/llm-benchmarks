import argparse

from . import storage


def main(argv=None):
    p = argparse.ArgumentParser(prog="notes")
    p.add_argument("--db", default="notes.json")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("title")
    a.add_argument("--tag", action="append", default=[])
    ls = sub.add_parser("list")
    ls.add_argument("--tag")
    args = p.parse_args(argv)

    if args.cmd == "add":
        n = storage.add_note(args.db, args.title, args.tag)
        print(f"Added note {n['id']}")
    elif args.cmd == "list":
        for n in storage.list_notes(args.db, args.tag):
            print(f"{n['id']:>3}  {n['title']}  [{', '.join(n['tags'])}]")


if __name__ == "__main__":
    main()
