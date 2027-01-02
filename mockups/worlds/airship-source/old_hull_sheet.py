# Real airships from before 1902 next to today's airship under three older hulls. After old_hull.py and ship_today.py (VIEW=wide,near); photos in /tmp/ph.
import os
from PIL import Image,ImageDraw,ImageFont
INK,PAPER=(38,44,42),(236,229,212);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s);D='/mnt/project-files/airship/old-hulls/';os.makedirs(D,exist_ok=True)
w,h=1120,630
def fit(f,box=None):
    a=Image.open(f).convert('RGB');a=a.crop(box) if box else a;k=max(w/a.width,h/a.height);a=a.resize((round(a.width*k)+1,round(a.height*k)+1),1);x,y=(a.width-w)//2,(a.height-h)//2;return a.crop((x,y,x+w,y+h))
O='/tmp/bld/out/';P='/tmp/ph/';R=[(None,'Today\'s ship','For comparison: smooth and white, with tail fins and polished engine pods, so it looks later than 1901.','now'),
 (P+'lz1a.jpg','1  Zeppelin of 1900','Cotton over a frame with flat sides, blunt at both ends, small propellers on the sides, little box rudders.','hull_zep'),
 (P+'sd2.jpg','2  Santos-Dumont of 1901','Varnished silk, pointed at both ends, patched. Propeller and rudder sit on an open beam behind the cabin.','hull_santos'),
 (P+'fr2.jpg','3  La France of 1884','Fat in front, thin at the back, cloth sewn in bands, a big canvas rudder at the tail.','hull_france')]
m=Image.new('RGB',(3*w+80,130+4*(h+120)),PAPER);d=ImageDraw.Draw(m);d.text((20,26),'The same cabin under older balloons',font=F(64),fill=INK)
for i,(p,t,s,n) in enumerate(R):
    y=126+i*(h+120);d.text((20,y),t,font=F(50),fill=INK);d.text((20,y+56),s,font=F(33,'light'),fill=INK)
    if p:m.paste(fit(p,(50,50,1250,725) if 'fr2' in p else None),(20,y+102))
    else:
        for k,q in enumerate(('Left: the real airship, photographed or painted.','Middle and right: your ship under a balloon like it.','','The cabin with its curved open walls','is exactly the one in the game.')):d.text((40,y+200+k*58),q,font=F(42,'light'),fill=INK)
    for j,v in enumerate(('wide','near')):m.paste(fit(O+n+'_%s.png'%v),(40+w+j*(w+20),y+102))
m.save(D+'1-older-balloons.jpg',quality=88)
