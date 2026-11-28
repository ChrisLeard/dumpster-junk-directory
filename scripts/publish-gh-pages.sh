#!/bin/bash
# Publish public/ to the gh-pages branch (site root) and push it.
# Run from anywhere; the script moves to the site/ directory.
# Requires: git remote "origin" already pointing at the GitHub repo,
# and permission to push.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! git remote get-url origin >/dev/null 2>&1; then
  echo "No git remote named origin. Add it first, for example:" >&2
  echo "  git remote add origin https://github.com/ChrisLeard/dumpster-junk-directory.git" >&2
  exit 1
fi

python3 generate.py

if [ ! -f public/index.html ] || [ ! -f public/.nojekyll ]; then
  echo "public/ does not look like a built site." >&2
  exit 1
fi

WORK="$(mktemp -d "${TMPDIR:-/tmp}/gh-pages-XXXXXX")"
cleanup() { rm -rf "$WORK"; }
trap cleanup EXIT

# Copy generated files only, not the source tree.
shopt -s dotglob
cp -a public/. "$WORK/"
shopt -u dotglob

git -C "$WORK" init -q
git -C "$WORK" checkout -q -b gh-pages
# Reuse this repo's identity if set, so the commit is not anonymous.
name="$(git config user.name || true)"
email="$(git config user.email || true)"
if [ -n "$name" ]; then git -C "$WORK" config user.name "$name"; fi
if [ -n "$email" ]; then git -C "$WORK" config user.email "$email"; fi
git -C "$WORK" add -A
git -C "$WORK" commit -q -m "Publish generated site from public/"

# This branch is rebuilt from public/ each time, so the update is a force push
# of gh-pages only. main is never force-pushed.
git -C "$WORK" remote add origin "$(git remote get-url origin)"
git -C "$WORK" push --force origin gh-pages
echo "Pushed public/ to origin/gh-pages"
