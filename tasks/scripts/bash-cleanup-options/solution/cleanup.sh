#!/bin/bash
set -euo pipefail
usage() { echo "usage: cleanup.sh [-d DAYS] [-n] [-h] DIR"; }
DAYS=7
DRY=0
while getopts ":d:nh" opt; do
  case $opt in
    d) DAYS=$OPTARG ;;
    n) DRY=1 ;;
    h) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
if [ $# -lt 1 ]; then usage >&2; exit 2; fi
DIR=$1
find "$DIR" -type f -name '*.log' -mtime +"$DAYS" -print0 | while IFS= read -r -d '' f; do
  if [ "$DRY" -eq 1 ]; then
    echo "would delete: $f"
  else
    rm -f -- "$f"
    echo "deleted: $f"
  fi
done
