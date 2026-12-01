Add an `export` subcommand to the notes CLI (`python -m notes.cli`):

```
python -m notes.cli --db FILE export [--format json|csv] [--tag TAG] [--output PATH]
```

- `--format` defaults to `json`. JSON output: a list of notes (same fields as stored), sorted by `id`.
- CSV output: header `id,title,tags,created`; tags joined with `;`. Use the `csv` module (titles may contain commas and quotes).
- `--tag` keeps only notes that have that tag.
- `--output` writes to that file instead of stdout; then print `Exported N notes to PATH` to stderr.
- Use the existing storage functions; don't read the JSON file directly in the CLI.
