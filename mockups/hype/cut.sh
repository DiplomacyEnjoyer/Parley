set -e; cd /tmp/film; H=/home/user/Parley/mockups/hype
[ -f cas.ttf ] || python3 - <<'P'
import re,base64,io
s=open('/home/user/Parley/mockups/hype/fonts.css').read()
for b in re.findall(r'@font-face\{.*?\}',s,re.S):
    if "Libre Caslon Text" in b and 'italic' not in b and '700' not in b:
        d=base64.b64decode(re.search(r'base64,([^)"\']+)',b).group(1))
        from fontTools.ttLib import TTFont
        f=TTFont(io.BytesIO(d));f.flavor=None;f.save('cas.ttf');print('font',f.getBestCmap().keys().__len__());break
P
L="hall board faces shackwalk knock bar grotto sky fire lookout balcony"; : > list.txt; for s in $L; do echo "file 'out/$s.mp4'" >> list.txt; done
D=$(for s in $L; do ffprobe -v error -show_entries format=duration -of csv=p=0 out/$s.mp4; done | awk '{a+=$1}END{print a}'); echo total $D
F="drawtext=fontfile=cas.ttf:text='Diplomacy VR':fontsize=46:fontcolor=0xfbf1e2:x=84:y=h-128:shadowcolor=0x1d1216@0.55:shadowx=0:shadowy=2:alpha='if(lt(t,0.25),t/0.25,if(lt(t,1.5),1,if(lt(t,1.9),(1.9-t)/0.4,0)))',fade=t=out:st=$(echo "$D-0.5"|bc):d=0.5"
ffmpeg -v error -y -f concat -safe 0 -i list.txt -vf "$F" -c:v libx264 -pix_fmt yuv420p -crf 20 -preset fast -movflags +faststart diplomacy-vr.mp4
