#!/usr/bin/env bash
# Stage the deployable site into dist-site/.
#
# Only this folder is uploaded to Cloudflare Pages. It is the repository minus
# everything that is source, tooling, or never meant to be served: the 560x560
# portrait masters, the tests, CI, git metadata and node_modules.
#
# Usage:  scripts/stage-deploy.sh  &&  npx wrangler pages deploy dist-site --project-name <name>
set -euo pipefail

cd "$(dirname "$0")/.."
OUT="dist-site"

rm -rf "$OUT"
mkdir -p "$OUT"

tar -cf - \
  --exclude='./.git' \
  --exclude='./.github' \
  --exclude='./tests' \
  --exclude='./scripts' \
  --exclude='./node_modules' \
  --exclude='./dist-site' \
  --exclude='./assets/masters' \
  --exclude='./package.json' \
  --exclude='./package-lock.json' \
  --exclude='./.htmlvalidate.json' \
  --exclude='./.editorconfig' \
  --exclude='./.gitignore' \
  --exclude='./LICENSE' \
  --exclude='./CHANGELOG.md' \
  --exclude='./README.md' \
  . | tar -xf - -C "$OUT"

# Hard guarantee, not just an exclude list: fail loudly if anything leaked.
if [ -e "$OUT/assets/masters" ] || [ -e "$OUT/tests" ] || [ -e "$OUT/.git" ]; then
  echo "stage-deploy: forbidden path leaked into $OUT" >&2
  exit 1
fi

echo "staged $(find "$OUT" -type f | wc -l) files into $OUT/"
