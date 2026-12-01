Users report several problems with `backup.sh`. Fix the script so that:

1. It works when SOURCE_DIR or DEST_DIR contain spaces.
2. If SOURCE_DIR does not exist, it prints an error to stderr and exits with code 1 — without creating DEST_DIR or any backup. (Today it silently backs up the wrong folder.)
3. A relative DEST_DIR is resolved relative to the directory the script was started from (today it ends up inside SOURCE_DIR).
4. The number of backups kept is configurable with the environment variable `KEEP` (default 5). Older backups beyond that are deleted.
5. If arguments are missing, it prints a usage line to stderr and exits with code 2.

The script must pass `shellcheck` with no warnings.
