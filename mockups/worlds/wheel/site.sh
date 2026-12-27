#!/bin/sh
# Gathers the page: site.sh <folder with the packed files> <characters folder> <three.js> <out folder>
set -e; mkdir -p "$4"; here=$(dirname "$0"); cp "$1"/* "$here/index.html" "$here/wheel.js" "$3" "$4/"
for n in england france germany italy austria russia turkey; do printf '{"glb":"%s"}' "$(base64 -w0 "$2/$n.glb")" > "$4/cast_$n.json"; done
{ echo 'const Rig=(()=>{'; sed 's/^export //' "$2/tryout.js"; echo 'return{makeAvatar,readAloud}})();'; } > "$4/rig.js"
