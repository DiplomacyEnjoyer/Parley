#!/bin/sh
# Builds what the demo (/villa/?demo) needs: the game server as files a browser runs by itself, and the
# boards it plays on (demo/worker.js lists the same ones). Without these the site works as before and simply does not offer the demo.
#   scripts/build-demo.sh [folder]     default: web/Parley.Web/wwwroot/demo
set -e
cd "$(dirname "$0")/.."
to=${1:-web/Parley.Web/wwwroot/demo}
tmp=$(mktemp -d)
dotnet publish web/Parley.Demo -c Release -o "$tmp"
mkdir -p "$to/maps"
rm -rf "$to/_framework"
cp -r "$tmp/wwwroot/_framework" "$to/_framework"
rm -rf "$tmp"
cp maps-local/standard.pmap "$to/maps/standard.txt"
for m in italy1454 ancmed empire empire4; do cp "maps-local/$m.pmap" "$to/maps/$m.txt"; done
[ ! -f maps-local/standard.art.json ] || cp maps-local/standard.art.json "$to/maps/standard_art.json"
