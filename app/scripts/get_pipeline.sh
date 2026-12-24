#!/usr/bin/env bash
# Puts the pipeline the app runs on at app/pipeline/, at exactly the commit in app/PIPELINE_COMMIT, and
# installs the app into the pipeline's own environment (app/README.md, "The pipeline").
#
#   app/scripts/get_pipeline.sh [--from <local clone of book-to-tree>]
#
# Run from the repo root. Never edits a file of the pipeline: a checkout with local changes is refused.
set -euo pipefail

cd "$(dirname "$0")/../.."
PIPE=app/pipeline
FROM=""
if [ "${1:-}" = "--from" ]; then
  FROM="${2:?--from needs the path of a local clone}"
elif [ -n "${1:-}" ]; then
  echo "usage: app/scripts/get_pipeline.sh [--from <local clone>]" >&2
  exit 2
fi

COMMIT="$(tr -d '[:space:]' < app/PIPELINE_COMMIT)"
if ! [[ "$COMMIT" =~ ^[0-9a-f]{40}$ ]]; then
  echo "app/PIPELINE_COMMIT must hold one full commit id, not '$COMMIT'." >&2
  exit 1
fi

fresh=0
if [ ! -e "$PIPE/.git" ]; then
  if [ -n "$FROM" ]; then
    git clone --quiet --no-checkout --shared "$FROM" "$PIPE"
  else
    git clone --quiet --no-checkout "${PIPELINE_REPO:-git@github.com:PioneerAIContractors/book-to-tree.git}" "$PIPE"
  fi
  fresh=1
fi

if ! git -C "$PIPE" cat-file -e "$COMMIT^{commit}" 2>/dev/null; then
  git -C "$PIPE" fetch --quiet origin
fi
if ! git -C "$PIPE" cat-file -e "$COMMIT^{commit}" 2>/dev/null; then
  echo "The pipeline's origin does not hold $COMMIT." >&2
  exit 1
fi

# A clone made with --no-checkout has an empty index, so its status lists every file; only an existing
# checkout can hold local changes.
if [ "$fresh" = 0 ]; then
  dirty="$(git -C "$PIPE" status --porcelain)"
  if [ -n "$dirty" ]; then
    echo "app/pipeline/ has local changes; it is never edited. Put them back first:" >&2
    echo "$dirty" >&2
    exit 1
  fi
fi
git -C "$PIPE" -c advice.detachedHead=false checkout --quiet --detach "$COMMIT"

(cd "$PIPE/backend" && uv sync --quiet --extra dev --frozen)
uv pip install --quiet --python "$PIPE/backend/.venv/bin/python" --no-deps -e app/backend

echo "pipeline at $COMMIT"
app/py -c "import book2tree_app, book_to_tree"
