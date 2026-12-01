#!/bin/bash
# Usage: backup.sh SOURCE_DIR DEST_DIR
set -euo pipefail
if [ $# -lt 2 ]; then
  echo "usage: backup.sh SOURCE_DIR DEST_DIR" >&2
  exit 2
fi
SRC=$1
DEST=$2
KEEP=${KEEP:-5}
if [ ! -d "$SRC" ]; then
  echo "error: source directory '$SRC' does not exist" >&2
  exit 1
fi
mkdir -p "$DEST"
DEST=$(cd "$DEST" && pwd)
STAMP=$(date +%Y%m%d-%H%M%S)
tar czf "$DEST/backup-$STAMP.tar.gz" -C "$SRC" .
find "$DEST" -maxdepth 1 -name 'backup-*.tar.gz' -printf '%T@ %p\n' | sort -rn | tail -n +"$((KEEP + 1))" | cut -d' ' -f2- | while IFS= read -r f; do
  rm -f -- "$f"
done
echo "Backup written to $DEST/backup-$STAMP.tar.gz"
