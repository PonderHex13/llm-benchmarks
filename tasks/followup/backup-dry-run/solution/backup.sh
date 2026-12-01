#!/usr/bin/env bash
# Copy every *.conf file from SRC to DEST.
# usage: backup.sh [-n|--dry-run] SRC DEST
set -euo pipefail

dry_run=0
if [ "${1:-}" = "-n" ] || [ "${1:-}" = "--dry-run" ]; then
  dry_run=1
  shift
fi
src=$1
dest=$2
[ "$dry_run" = 1 ] || mkdir -p "$dest"
for f in "$src"/*.conf; do
  [ -e "$f" ] || continue
  if [ "$dry_run" = 1 ]; then
    echo "would copy $(basename "$f")" >&2
  else
    cp "$f" "$dest/"
    echo "copied $(basename "$f")"
  fi
done
