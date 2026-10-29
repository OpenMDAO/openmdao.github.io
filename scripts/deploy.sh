#!/usr/bin/env bash
# Commit dist/ as the only content of the local gh-pages branch (a single fresh commit each time).
# Inside GitHub Actions the branch is also pushed.
set -euo pipefail

cd "$(dirname "$0")/.."

[ -f dist/index.html ] || { echo "dist/ is empty; run 'pixi run build' first" >&2; exit 1; }

repo=$(pwd)
commit=$(git rev-parse --short HEAD)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

cp -R dist/. "$tmp"
touch "$tmp/.nojekyll"

cd "$tmp"
git init -q -b gh-pages
git add -A
git commit -q -m "Deploy site from $commit"

cd "$repo"
git fetch -q "$tmp" +gh-pages:gh-pages

if [ "${GITHUB_ACTIONS:-}" = "true" ]; then
  git push --force origin gh-pages
  echo "Website built and pushed to gh-pages."
else
  echo "Website built and committed to gh-pages. Run 'git push --force origin gh-pages' to deploy."
fi
