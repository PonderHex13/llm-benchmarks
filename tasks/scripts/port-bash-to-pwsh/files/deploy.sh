#!/bin/bash
# usage: deploy.sh [staging|production] [--confirm]
set -euo pipefail
ENVIRONMENT=${1:-staging}
CONFIRM=${2:-}

case "$ENVIRONMENT" in
  staging|production) ;;
  *) echo "error: unknown environment '$ENVIRONMENT'" >&2; exit 2 ;;
esac
if [ "$ENVIRONMENT" = production ] && [ "$CONFIRM" != "--confirm" ]; then
  echo "error: production deploy needs --confirm" >&2
  exit 3
fi

APP_NAME=""
VERSION=""
EXTRA_ARGS=""
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in ''|'#'*) continue ;; esac
  key=${line%%=*}
  value=${line#*=}
  case "$key" in
    APP_NAME) APP_NAME=$value ;;
    VERSION) VERSION=$value ;;
    EXTRA_ARGS) EXTRA_ARGS=$value ;;
  esac
done < deploy.env

if [ -z "$APP_NAME" ] || [ -z "$VERSION" ]; then
  echo "error: APP_NAME and VERSION must be set in deploy.env" >&2
  exit 4
fi

echo "Deploying $APP_NAME v$VERSION to $ENVIRONMENT"
cat > manifest.json <<JSON
{"app": "$APP_NAME", "version": "$VERSION", "environment": "$ENVIRONMENT", "extraArgs": "$EXTRA_ARGS"}
JSON
