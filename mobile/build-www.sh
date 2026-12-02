#!/usr/bin/env bash
# Wraps the shared web app for the Android shell. The app reads the live feed from GitHub Pages.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf www && mkdir www
{
  echo '<!doctype html><html lang="en"><head><meta charset="utf-8">'
  echo '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
  echo '<meta name="theme-color" content="#0a2540"><style>body{margin:0}</style>'
  echo '<script>window.TAXBITE_FEED="https://accavikash-cyber.github.io/taxbite/feed.json"</script>'
  echo '</head><body>'
  cat ../webapp/index.html
  echo '</body></html>'
} > www/index.html
cp ../webapp/icon.svg www/
