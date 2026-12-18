#!/usr/bin/env bash
# Rebuilds the static site into ./site (the folder Cloudflare Pages publishes).
# Map data: run `node tools/gen_map.mjs` after editing content/universities.json.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf site && mkdir site
python3 src/build.py
cp -R static/. site/
npx tailwindcss -c tailwind.config.js -i src/input.css -o site/styles.css --minify
python3 tools/stamp_assets.py site
