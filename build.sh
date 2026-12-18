#!/usr/bin/env bash
# Rebuilds the static site into ./site (the folder Cloudflare Pages publishes).
set -euo pipefail
cd "$(dirname "$0")"
rm -rf site && mkdir site
python3 src/build.py
cp -R static/. site/
npx tailwindcss -c tailwind.config.js -i src/input.css -o site/styles.css --minify
