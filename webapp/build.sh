#!/usr/bin/env bash
# Builds the public site into ./site from webapp/ and the latest data/feed.json.
set -euo pipefail
rm -rf site && mkdir site
{
  echo '<!doctype html><html lang="en"><head><meta charset="utf-8">'
  echo '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
  echo '<meta name="theme-color" content="#0a2540"><link rel="manifest" href="manifest.json">'
  echo '<link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icon.svg">'
  echo '<style>body{margin:0}</style></head><body>'
  cat webapp/index.html
  echo '</body></html>'
} > site/index.html
cp webapp/manifest.json webapp/icon.svg webapp/privacy.html site/
cp data/feed.json site/feed.json
