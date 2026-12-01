#!/bin/bash
# Usage: backup.sh SOURCE_DIR DEST_DIR
# Creates DEST_DIR/backup-YYYYmmdd-HHMMSS.tar.gz of SOURCE_DIR and keeps the newest 5 backups.
SRC=$1
DEST=$2
STAMP=$(date +%Y%m%d-%H%M%S)

mkdir -p $DEST
cd $SRC
tar czf $DEST/backup-$STAMP.tar.gz .

# remove old backups, keep 5
for f in $(ls -t $DEST/backup-*.tar.gz | tail -n +6); do
  rm $f
done
echo "Backup written to $DEST/backup-$STAMP.tar.gz"
