#!/usr/bin/env bash
set -euo pipefail
# Deploy the app using the settings in config/
source config/deploy.env
echo "Deploying to ${DEPLOY_HOST}"
