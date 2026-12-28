#!/bin/sh
# Builds what the demo (/villa/?demo) needs: the game server as files a browser runs by itself, and the
# two boards it plays on. Without these the site works as before and simply does not offer the demo.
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
cp maps-local/italy1454.pmap "$to/maps/italy1454.txt"
[ ! -f maps-local/standard.art.json ] || cp maps-local/standard.art.json "$to/maps/standard_art.json"
