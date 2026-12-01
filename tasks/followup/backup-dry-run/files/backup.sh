#!/usr/bin/env bash
# Copy every *.conf file from SRC to DEST.
# usage: backup.sh SRC DEST
set -euo pipefail

src=$1
dest=$2
mkdir -p "$dest"
for f in "$src"/*.conf; do
  [ -e "$f" ] || continue
  cp "$f" "$dest/"
  echo "copied $(basename "$f")"
done
