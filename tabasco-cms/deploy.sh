#!/bin/bash
set -e

echo "=== Deploying tabasco-cms ==="
cd "$(dirname "$0")"

npm install

wrangler deploy --config wrangler.toml

echo "--- Deploying Admin UI to Pages ---"
wrangler pages deploy public/admin --project-name=tabasco-cms-admin --branch=main --commit-dirty=true

echo "=== tabasco-cms deployed ==="
echo "Worker API: https://tabasco-cms.tabascomx.workers.dev"
echo "Admin UI:   https://tabasco-cms-admin.pages.dev"
