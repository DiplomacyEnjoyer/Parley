#!/bin/sh
# gather.sh <folder>: links everything the trial needs into one folder
D=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; ln -sf "$D"/../worlds/* "$1"/; ln -sf "$D"/../battles/battle* "$1"/; ln -sf "$D"/index.html "$D"/*.js "$1"/
U=origin/claude/project-thread-uuqn2e   # the newest battles, from the thread that makes them
for f in worlds/battles.js battles/battle.mp3 battles/battle_cuts.json battles/battle_smoke.webp battles/battle_places.json; do rm -f "$1/$(basename $f)"; git -C "$D" show $U:mockups/$f > "$1/$(basename $f)"; done
