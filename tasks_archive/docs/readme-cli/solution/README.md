# csvtool

Small helper for CSV files.

## Installation

```bash
pip install --user .   # or just copy csvtool.py somewhere on your PATH
chmod +x csvtool.py
```

## Usage

```bash
csvtool merge a.csv b.csv -o all.csv --dedupe
```

```bash
csvtool filter orders.csv --where status=open --invert --limit 10
```

```bash
csvtool stats orders.csv --column amount --precision 3
```

Options: `merge` takes `-o/--output` and `--dedupe`; `filter` takes `--where`, `--invert`, `--limit`; `stats` takes `--column`, `--precision`.

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `CSVTOOL_DELIMITER` | `,` | field delimiter |
| `CSVTOOL_ENCODING` | `utf-8` | file encoding |

## Exit codes

| Code | Meaning |
|---|---|
| 0 | success |
| 2 | bad arguments or bad input (missing column, non-numeric value) |
| 3 | no matching rows / no values |
| 4 | file could not be read or written |
