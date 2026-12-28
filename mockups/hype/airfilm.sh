#!/bin/sh
# airfilm.sh <avatars folder> <out folder> <shot>: films a shot of the airship at 1920x1080 in four runs at once and makes the video (no sound, 24 pictures a second).
D=$(dirname "$0"); T=$(mktemp -d); for i in 0 1 2 3; do DPR=${DPR:-1.4} node "$D/airfilm.js" "$D/../worlds" "$1" "$T" "$3" 1920 1080 - $i/4 & done; wait
ffmpeg -y -loglevel error -framerate 24 -i "$T/$3_f%04d.jpg" -vf "scale=1920:1080:flags=lanczos:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:v libx264 -crf 14 -preset slow -movflags +faststart "$2/$3.mp4"; rm -r "$T"
