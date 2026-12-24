#!/usr/bin/env bash
# Deploys the workbench on the app box, from the checkout's root (app/README.md, "Ops"):
#
#   app/deploy/deploy.sh
#
# 1. pulls main; 2. puts the pipeline at the pinned commit (the pin may have moved); 3. applies the workbench's
# database schema (a second run changes nothing); 4. builds the page into dist.new and stops unless it holds
# index.html; 5. restarts the API and waits for its health check; 6. only then publishes the page, keeping the
# previous one as dist.prev. It never touches the coming-soon page or GitHub Pages.
set -euo pipefail

cd "$(dirname "$0")/../.."
SERVICE=book2tree-app.service
HEALTH_URL=http://127.0.0.1:8100/api/health

say() { printf '\n==> %s\n' "$*"; }
die() { printf '\nDEPLOY FAILED: %s\n' "$*" >&2; exit 1; }

for c in git uv npm curl sudo systemctl; do command -v "$c" >/dev/null || die "missing required command: $c"; done
[ -f app/backend/.env ] || die "app/backend/.env is missing; write it from app/backend/.env.example first."

say "Pulling main"
git pull --ff-only

say "Putting the pipeline at app/PIPELINE_COMMIT"
app/scripts/get_pipeline.sh

say "Applying the workbench's database schema"
app/py -m book2tree_app.db_init || die "the schema could not be applied; the API was not restarted."

say "Building the page into app/frontend/dist.new"
rm -rf app/frontend/dist.new
(cd app/frontend && npm ci && npm run build -- --outDir dist.new)
[ -f app/frontend/dist.new/index.html ] || die "the build made no dist.new/index.html; the live page is untouched."

say "Restarting $SERVICE"
sudo systemctl restart "$SERVICE"
for _ in $(seq 1 60); do
  if curl -fsS "$HEALTH_URL" >/dev/null 2>&1; then
    healthy=1
    break
  fi
  sleep 1
done
if [ "${healthy:-0}" != 1 ]; then
  sudo journalctl -u "$SERVICE" -n 50 --no-pager || true
  die "$SERVICE did not answer $HEALTH_URL within 60 s; the new page was not published."
fi

say "Publishing the page"
rm -rf app/frontend/dist.prev
if [ -d app/frontend/dist ]; then mv app/frontend/dist app/frontend/dist.prev; fi
mv app/frontend/dist.new app/frontend/dist

say "Deployed $(git rev-parse --short HEAD)"
echo "  Roll back the page:  mv app/frontend/dist app/frontend/dist.bad && mv app/frontend/dist.prev app/frontend/dist"
