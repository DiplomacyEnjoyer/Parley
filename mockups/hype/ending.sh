# The ending: a short line, then the other two worlds. ending.sh <out.mp4> <file:start:seconds> ... (needs out/ filled and cas.ttf, see cut.sh)
set -e; cd /tmp/film; O=$1; shift; X="-an -r 24 -c:v libx264 -pix_fmt yuv420p -crf 14 -preset fast -video_track_timescale 12288"
T="drawtext=fontfile=cas.ttf:fontcolor=0xfbf1e2:x=84:y=h-128:shadowcolor=0x1d1216@0.55:shadowx=0:shadowy=2"
L="hall board faces shackwalk knock bar grotto sky fire lookout balcony"; : > l1.txt; for s in $L; do echo "file 'out/$s.mp4'" >> l1.txt; done
ffmpeg -v error -y -f concat -safe 0 -i l1.txt -vf "$T:text='Diplomacy VR':fontsize=46:alpha='if(lt(t,0.25),t/0.25,if(lt(t,1.5),1,if(lt(t,1.9),(1.9-t)/0.4,0)))'" $X e_villa.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 e_villa.mp4)
ffmpeg -v error -y -i e_villa.mp4 -vf "fade=t=out:st=$(echo "$D-0.35"|bc):d=0.35" $X e_0.mp4
ffmpeg -v error -y -f lavfi -i "color=0x17110f:s=1920x1080:r=24:d=1.5" -vf "drawtext=fontfile=cas.ttf:fontcolor=0xfbf1e2:text='More levels':fontsize=56:x=(w-tw)/2:y=(h-th)/2:alpha='if(lt(t,0.25),t/0.25,if(lt(t,1.2),1,(1.5-t)/0.3))'" $X e_1.mp4
printf "file 'e_0.mp4'\nfile 'e_1.mp4'\n" > l2.txt; i=2; N=$#
for a in "$@"; do IFS=: read f s d <<< "$a"; V=null; [ $((i-1)) = $N ] && V="fade=t=out:st=$(echo "$d-0.5"|bc):d=0.5"; ffmpeg -v error -y -ss $s -i "$f" -t $d -vf "$V" $X e_$i.mp4; echo "file 'e_$i.mp4'" >> l2.txt; i=$((i+1)); done
ffmpeg -v error -y -f concat -safe 0 -i l2.txt -an -c:v libx264 -pix_fmt yuv420p -crf 20 -preset fast -movflags +faststart $O
ffprobe -v error -show_entries format=duration,size -of csv=p=0 $O
