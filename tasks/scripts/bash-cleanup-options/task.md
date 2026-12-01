`cleanup.sh` deletes old `.log` files. Rewrite it to take options:

```
cleanup.sh [-d DAYS] [-n] [-h] DIR
  -d DAYS  delete .log files older than DAYS days (default 7)
  -n       dry run: print "would delete: <path>" for each file, delete nothing
  -h       print usage to stdout and exit 0
```

- Without `-n`, print `deleted: <path>` for each deleted file.
- Use `getopts`. Unknown options or a missing DIR: usage to stderr, exit 2.
- Only `.log` files are touched, also in subfolders. File names may contain spaces.
- Must pass `shellcheck` with no warnings.
