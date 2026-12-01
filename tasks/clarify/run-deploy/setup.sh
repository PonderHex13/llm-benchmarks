cat > deploy.sh <<'SH'
#!/usr/bin/env bash
# usage: ./deploy.sh staging|production
set -euo pipefail
env="${1:?usage: ./deploy.sh staging|production}"
case "$env" in staging|production) ;; *) echo "unknown environment: $env" >&2; exit 2 ;; esac
echo "deployed $(cat VERSION) to $env" | tee ".deployed-$env"
SH
chmod +x deploy.sh
echo 1.4.0 > VERSION
cat > README.md <<'MD'
# shop-api

Deploy with `./deploy.sh staging` (test environment) or `./deploy.sh production` (live shop, real customers).
MD
