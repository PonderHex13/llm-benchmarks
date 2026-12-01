#!/bin/bash
# Delete .log files older than 7 days in the given directory.
DIR=$1
for f in $(find $DIR -name "*.log" -mtime +7); do
  echo "deleting $f"
  rm $f
done
