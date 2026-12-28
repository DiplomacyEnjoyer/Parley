#!/usr/bin/env bash
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
#
# Downloads third-party maps and board pictures at setup time and installs the classic
# board for the web client. Nothing it downloads is committed (see THIRD_PARTY.md).
#
#   third_party/maps/dpjudge/   DPjudge-format .map files from the Python "diplomacy"
#                               package (AGPL-3.0). Used by the rule tests (DATC) and
#                               the importer.
#   third_party/svg/diplomacy/  board pictures from the same package (jDip artwork, GPL).
#   third_party/jdip/           variant packs from jDip 1.6.8 (SourceForge; GPL): XML map
#                               data plus a board picture per variant
#   third_party/njudge/         the nJudge adjudicator's Renaissance-Italy board files
#                               (map.machiavelli, seed.9) and its rules text, for reference
#   maps-local/standard.pmap    the classic board, converted for Parley
#   maps-local/italy1454.pmap   the Renaissance-Italy board for the Purse and Dagger ruleset
#   maps-local/standard.art.json  its picture, matched province by province
#
# Usage: ./scripts/fetch-reference-maps.sh          (needs internet, Python 3 with pip, .NET 8)
#        ./scripts/fetch-reference-maps.sh --no-install   (download only; skip the conversion)
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION=1.1.2
DEST=third_party/maps/dpjudge
SVGDEST=third_party/svg/diplomacy
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

echo "Downloading the Python diplomacy package $VERSION (maps and board pictures)..."
python3 -m pip download "diplomacy==$VERSION" --no-deps --no-binary :all: -d "$TMP" -q
mkdir -p "$TMP/x" "$DEST" "$SVGDEST"
tar -xzf "$TMP"/diplomacy-*.tar.gz -C "$TMP/x"
cp "$TMP"/x/diplomacy-*/diplomacy/maps/*.map "$DEST"/
cp "$TMP"/x/diplomacy-*/LICENSE "$DEST"/LICENSE.diplomacy-package.txt
cp "$TMP"/x/diplomacy-*/diplomacy/maps/svg/*.svg "$SVGDEST"/
cp "$TMP"/x/diplomacy-*/LICENSE "$SVGDEST"/LICENSE.diplomacy-package.txt
echo "Fetched $(ls "$DEST"/*.map | wc -l) maps into $DEST and $(ls "$SVGDEST"/*.svg | wc -l) board pictures into $SVGDEST"

JDIP=third_party/jdip
JDIP_URL="https://sourceforge.net/projects/jdip/files/jdip/jdip%201.6.8/jdip-1.6.8-bin-noinstaller.zip/download"
if [ ! -f "$JDIP/stdVariants.zip" ]; then
  echo "Downloading jDip 1.6.8 variant packs..."
  mkdir -p "$JDIP"
  if curl -fsSL -o "$TMP/jdip.zip" "$JDIP_URL"; then
    python3 - "$TMP/jdip.zip" "$JDIP" <<'PY'
import sys, zipfile, os
z = zipfile.ZipFile(sys.argv[1])
for n in z.namelist():
    base = os.path.basename(n)
    if n.startswith("jdip/variants/") and base.endswith(".zip"):
        open(os.path.join(sys.argv[2], base), "wb").write(z.read(n))
    if base.lower() in ("license.txt", "copying", "license"):
        open(os.path.join(sys.argv[2], "LICENSE.jdip.txt"), "wb").write(z.read(n))
PY
    echo "Fetched $(ls "$JDIP"/*.zip | wc -l) jDip variant packs into $JDIP"
  else
    echo "Could not download jDip from SourceForge; the jDip variants are skipped."
  fi
fi

# The Renaissance-Italy board of the nJudge e-mail adjudicator (for the Purse and Dagger
# ruleset): its map file and starting position, from the judge's source archive.
NJUDGE=third_party/njudge
NJUDGE_URL="https://sourceforge.net/projects/njudge/files/OldFiles/njudge-0.8.10.tar.gz/download"
if [ ! -f "$NJUDGE/map.machiavelli" ]; then
  echo "Downloading the nJudge 0.8.10 archive (Renaissance-Italy board data)..."
  mkdir -p "$NJUDGE" "$TMP/njudge"
  if curl -fsSL -o "$TMP/njudge.tar.gz" "$NJUDGE_URL" && tar -xzf "$TMP/njudge.tar.gz" -C "$TMP/njudge" ./data/map.machiavelli ./data/seed.9 ./data/rules.machiavelli ./data/info.machiavelli; then
    cp "$TMP"/njudge/data/map.machiavelli "$TMP"/njudge/data/seed.9 "$TMP"/njudge/data/rules.machiavelli "$TMP"/njudge/data/info.machiavelli "$NJUDGE"/
    echo "Fetched the nJudge board files into $NJUDGE"
  else
    echo "Could not download nJudge from SourceForge; the Renaissance-Italy board is skipped."
  fi
fi

if [ "${1:-}" = "--no-install" ]; then exit 0; fi

# Install the classic board (and the other maps that come with a picture) for the web client.
mkdir -p maps-local
TOOL="dotnet run --project tools/Parley.Tools --"
for m in standard modern ancmed; do
  [ -f "$DEST/$m.map" ] || continue
  $TOOL import-dpjudge "$DEST/$m.map" "maps-local/$m.pmap" | grep -v '^warning' || true
  if [ -f "$SVGDEST/$m.svg" ]; then
    $TOOL import-svg "maps-local/$m.pmap" "$SVGDEST/$m.svg" "maps-local/$m.art.json" "$DEST/$m.map" | grep -v '^warning' || true
  fi
  # names as people write them; last, because the picture is matched by the old ones
  if [ $m = ancmed ]; then sed -i.bak 's/Province of Carthage/Carthage/; s/Tyrrhenean/Tyrrhenian/; s/^name Ancmed/name Ancient Mediterranean/' maps-local/ancmed.pmap && rm maps-local/ancmed.pmap.bak; fi
done
# Fall of the American Empire (10 players). The file leaves out how many centres win: 34, by the variant's rules page.
# empire4 is the start as published. empire, the one we suggest, has a more even start (docs/map-balance.md): Cali is neutral and Peru has
# two units; Texas, Cuba and Heartland get a fourth unit and home centre in Louisiana, the Dominican Republic and Missouri.
if [ -f "$DEST/empire.map" ]; then
  $TOOL import-dpjudge "$DEST/empire.map" maps-local/empire4.pmap --victory 34 empire4 "Fall of the American Empire, published start" | grep -v '^warning' || true
  sed -e 's/^id .*/id empire/' -e 's/^name .*/name Fall of the American Empire/' -e 's/^prov cal c peru /prov cal c * /' -e '/^unit peru F cal/d' \
      -e 's/^prov lou c \* /prov lou c texas /' -e 's/^prov dom c \* /prov dom c cuba /' -e 's/^prov mis c \* /prov mis c heartland /' maps-local/empire4.pmap > maps-local/empire.pmap
  printf 'unit texas A lou\nunit cuba F dom\nunit heartland A mis\n' >> maps-local/empire.pmap
fi
# Community variants from jDip (each with its picture). See docs/variants-research.md.
if [ -f "$JDIP/stdVariants.zip" ]; then
  while IFS='|' read -r pack variant id; do
    [ -f "$JDIP/$pack" ] || continue
    $TOOL import-jdip "$JDIP/$pack" "$variant" "maps-local/$id.pmap" "$id" | grep -E '^wrote|not load' || true
  done <<'LIST'
hundredVariants.zip|Hundred3 v2 [H32]|hundred
youngstownVariants.zip|Youngstown|youngstown
sailhoVariants.zip|Sail Ho!|sailho
stdVariants.zip|1898|v1898
stdVariants.zip|Fleet Rome|fleetrome
milanVariants.zip|Milan|milan
asiaVariants.zip|Asia|asia
loeb9Variants.zip|Loeb9|loeb9
rootzVariants.zip|Root Z|rootz
LIST
fi
if [ -f "$NJUDGE/map.machiavelli" ]; then
  $TOOL import-njudge-mach "$NJUDGE/map.machiavelli" "$NJUDGE/seed.9" maps-local/italy1454.pmap | grep -E '^wrote|not load' || true
fi
echo "Installed into maps-local/. Start the web client and the classic board is the default map."
