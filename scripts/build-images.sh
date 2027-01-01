#!/usr/bin/env bash
# Rebuild the served portrait derivatives from the 560x560 masters in assets/masters/.
#
# Served: assets/portrait-<name>-176.webp and -320.webp. These are the two widths
# the layout uses (see the srcset and sizes on the landing page). Requires
# ImageMagick's `convert`.
#
# Run from anywhere; it always works in the repository root.
set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v convert >/dev/null 2>&1; then
  echo "build-images: ImageMagick 'convert' is required" >&2
  exit 1
fi

for name in marcus elena eli luna; do
  master="assets/masters/portrait-${name}.png"
  [ -f "$master" ] || { echo "build-images: missing $master" >&2; exit 1; }
  convert "$master" -resize 320x320 -strip -quality 84 "assets/portrait-${name}-320.webp"
  convert "$master" -resize 176x176 -strip -quality 84 "assets/portrait-${name}-176.webp"
  echo "built portrait-${name} (176, 320)"
done
