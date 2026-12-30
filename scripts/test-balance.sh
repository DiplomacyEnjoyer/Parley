#!/usr/bin/env bash
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
#
# Plays many bot games on a set of maps and writes how each power does (docs/map-balance.md).
# Run scripts/fetch-reference-maps.sh first.
#
# Usage: ./scripts/test-balance.sh                    all the maps in the report
#        ./scripts/test-balance.sh my.pmap ...        only these maps
#        GAMES=1000 SEED=2 ./scripts/test-balance.sh  more games, or a different run of luck
# Results: out/balance/report.md (the comparison), results.txt (tables per power), games.jsonl (every game)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=out/balance; mkdir -p "$OUT/maps"
GAMES=${GAMES:-400}; SEED=${SEED:-1}; YEARS=${YEARS:-30}
dotnet build -c Release tools/Parley.Tools -v q --nologo >/dev/null
parley() { dotnet tools/Parley.Tools/bin/Release/net8.0/parley.dll "$@"; }

maps=("$@")
if [ ${#maps[@]} -eq 0 ]; then
  D=third_party/maps/dpjudge
  for m in colonial empire world; do parley import-dpjudge "$D/$m.map" "$OUT/maps/$m.pmap" >/dev/null; done
  # the file does not say it, but Fall of the American Empire IV is won with 34 centres
  sed -i 's/^start 1999$/start 1999\nvictory 34/' "$OUT/maps/empire.pmap"
  # the same map with the small changes to the start that docs/map-balance.md suggests
  sed -e 's/^name .*/name Empire, changed start/' -e 's/^id .*/id empire2/' \
      -e 's/^prov cal c peru /prov cal c * /' -e '/^unit peru F cal/d' \
      -e 's/^prov lou c \* /prov lou c texas /' -e 's/^prov dom c \* /prov dom c cuba /' -e 's/^prov mis c \* /prov mis c heartland /' \
      "$OUT/maps/empire.pmap" > "$OUT/maps/empire-changed.pmap"
  printf 'unit texas A lou\nunit cuba F dom\nunit heartland A mis\n' >> "$OUT/maps/empire-changed.pmap"
  maps=(maps/ring7.pmap maps-local/{hundred,sailho,ancmed,standard}.pmap "$OUT/maps/colonial.pmap"
        maps-local/{modern,youngstown}.pmap "$OUT/maps/empire.pmap" "$OUT/maps/empire-changed.pmap" "$OUT/maps/world.pmap")
fi
rm -f "$OUT/games.jsonl" "$OUT/results.txt"
for m in "${maps[@]}"; do
  parley balance "$m" "$GAMES" "$SEED" all "$YEARS" "$OUT/games.jsonl" | tee -a "$OUT/results.txt"
done
python3 scripts/balance_report.py "$OUT/games.jsonl" | tee "$OUT/report.md"
