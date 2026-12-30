#!/usr/bin/env bash
# Fetches the records of the gramophone (web/Parley.Web/wwwroot/villa/music/library.json) into music/files/.
# They are real recordings under CC0 or the like (music/README.md), too big for git: about 1.1 GB, 130 records.
#   scripts/fetch-music.sh            all records
#   scripts/fetch-music.sh --demo     only the few marked "demo": true (small enough for the demo page)
#   scripts/fetch-music.sh DIR        into another folder (default: next to the library file)
# A record that cannot be fetched is skipped, with a note: the game then simply leaves it out. Exit status 0 either way.
set -u
cd "$(dirname "$0")/.."
LIB=web/Parley.Web/wwwroot/villa/music/library.json; OUT=web/Parley.Web/wwwroot/villa/music/files; ONLY=all
for a in "$@"; do case "$a" in --demo) ONLY=demo ;; *) OUT="$a" ;; esac; done
mkdir -p "$OUT"
python3 -I - "$LIB" "$ONLY" <<'PY' > /tmp/music-list.$$
import json, sys
for t in json.load(open(sys.argv[1]))['tracks']:
    if sys.argv[2] == 'all' or t.get('demo'): print(t['file'] + '\t' + t['url'])
PY
fetch() { f="${1%%$'\t'*}"; u="${1#*$'\t'}"; dst="$OUT/$f"; [ -s "$dst" ] && return 0; mkdir -p "$(dirname "$dst")"
  for try in 1 2 3; do curl -sfL --retry 2 -m 600 -o "$dst.part" "$u" && [ -s "$dst.part" ] && mv "$dst.part" "$dst" && return 0; sleep 3; done; rm -f "$dst.part"; echo "could not fetch $f" >&2; }
export -f fetch; export OUT
tr '\n' '\0' < /tmp/music-list.$$ | xargs -0 -P 4 -I{} bash -c 'fetch "$1"' _ {}
rm -f /tmp/music-list.$$
echo "records in $OUT: $(find "$OUT" -name '*.mp3' | wc -l)"
