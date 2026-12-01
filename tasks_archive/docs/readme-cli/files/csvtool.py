#!/usr/bin/env python3
"""csvtool - small helper for CSV files."""
import argparse, csv, os, statistics, sys

EXIT_OK = 0
EXIT_BAD_INPUT = 2
EXIT_NO_ROWS = 3
EXIT_IO_ERROR = 4

DELIM = os.environ.get("CSVTOOL_DELIMITER", ",")
ENCODING = os.environ.get("CSVTOOL_ENCODING", "utf-8")


def read(path):
    with open(path, newline="", encoding=ENCODING) as f:
        return list(csv.DictReader(f, delimiter=DELIM))


def cmd_merge(a):
    rows = [r for p in a.inputs for r in read(p)]
    if a.dedupe:
        rows = list({tuple(r.items()): r for r in rows}.values())
    out = open(a.output, "w", newline="", encoding=ENCODING) if a.output else sys.stdout
    w = csv.DictWriter(out, fieldnames=rows[0].keys(), delimiter=DELIM)
    w.writeheader(); w.writerows(rows)


def cmd_filter(a):
    col, _, val = a.where.partition("=")
    rows = [r for r in read(a.input) if (r.get(col) == val) != a.invert]
    if not rows:
        sys.exit(EXIT_NO_ROWS)
    w = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), delimiter=DELIM)
    w.writeheader(); w.writerows(rows[: a.limit] if a.limit else rows)


def cmd_stats(a):
    vals = [float(r[a.column]) for r in read(a.input) if r.get(a.column)]
    if not vals:
        sys.exit(EXIT_NO_ROWS)
    print(f"count={len(vals)} mean={statistics.mean(vals):.{a.precision}f} max={max(vals)}")


def main():
    p = argparse.ArgumentParser(prog="csvtool")
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("merge", help="concatenate CSV files with the same header")
    m.add_argument("inputs", nargs="+")
    m.add_argument("-o", "--output")
    m.add_argument("--dedupe", action="store_true")
    f = sub.add_parser("filter", help="keep rows where COLUMN=VALUE")
    f.add_argument("input")
    f.add_argument("--where", required=True)
    f.add_argument("--invert", action="store_true")
    f.add_argument("--limit", type=int)
    s = sub.add_parser("stats", help="basic statistics for a numeric column")
    s.add_argument("input")
    s.add_argument("--column", required=True)
    s.add_argument("--precision", type=int, default=2)
    a = p.parse_args()   # argparse exits with 2 on bad arguments
    try:
        {"merge": cmd_merge, "filter": cmd_filter, "stats": cmd_stats}[a.cmd](a)
    except OSError as e:
        print(e, file=sys.stderr)
        sys.exit(EXIT_IO_ERROR)
    except (KeyError, ValueError) as e:
        print(f"bad input: {e}", file=sys.stderr)
        sys.exit(EXIT_BAD_INPUT)


if __name__ == "__main__":
    main()
