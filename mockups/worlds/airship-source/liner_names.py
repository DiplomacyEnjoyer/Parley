# Puts names on the plan that liner.py draws (VIEW=plan). python liner_names.py <out.jpg>
import sys
from PIL import Image,ImageDraw,ImageFont
INK,LOCK,PAPER=(38,44,42),(150,40,30),(236,229,212);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
A,B=(Image.open('/tmp/bld/out/l_plan%d.png'%i).convert('RGBA') for i in(0,1));W,H=A.size;U=W/86;OX,OY=0,350
bg=Image.new('RGBA',(W,1990),PAPER+(255,));bg.alpha_composite(A,(OX,OY));d=ImageDraw.Draw(bg);X=lambda y:W/2+(y+11.5)*U;Y=lambda x:OY+H/2+x*U   # ship: y towards the bow, x to starboard
d.text((60,40),'THE LINER AIRSHIP',font=F(68),fill=INK);d.text((60,122),'The Iron Wheel’s rooms in a row under the hull, cut open and seen from above. The bow is on the right.',font=F(36,'light'),fill=INK)
def lab(px,py,n,t,to,lock=False,a='l',down=True):
    c=LOCK if lock else INK;x1,y1=X(to[0]),Y(to[1]);lx=px+(14 if a=='l' else -14);above=py<y1;h=54+34*(t.count('\n')+1)
    d.line([(lx,py+h+4 if above else py-4),(x1,y1)],fill=c,width=3);d.ellipse((x1-8,y1-8,x1+8,y1+8),fill=c,outline=PAPER,width=2)
    d.text((px,py),n,font=F(40),fill=c,anchor=a+'a');d.multiline_text((px,py+50),t,font=F(29,'light'),fill=c,anchor=a+'a',align='left' if a=='l' else 'right',spacing=5)
T=212;D_=1240
lab(70,T,'Bathhouse','the old men; can be locked',(-45.5,-2.3),True)
lab(520,T,'Bathing ball','hangs over the side, seen by all',(-36.6,-8.4))
lab(985,T,'Fire circle','velvet sofa, gramophone',(-22.4,-2.4))
lab(1345,T,'Treaty vault','can be locked',(-13.6,-4.6),True)
lab(1660,T,'Great hall','war table, checkered floor,\nglass on every side',(3.5,-3.4))
lab(2180,T,'Lookout','great telescope,\non the very bow',(21.5,-1.6))
lab(330,D_,'Winter garden','path, stream, pond, palms',(-33.2,-.6))
lab(700,D_,'Docked shell','can be locked',(-29,9.9),True)
lab(985,D_,'The long table','seven places facing the view',(-22,2.65))
lab(1425,D_,'Way up','spiral stair to the gallery',(-5.2,5.4))
lab(1810,D_,'Foredeck','open air, five steps down',(13.4,5.0))
lab(70,D_-120,'Promenade','deck chairs, both sides',(-39.5,6.4))
s=.62;b=B.crop((int(X(-17)),0,int(X(11)),H));b=b.crop(b.getbbox());b=b.resize((int(b.width*s),int(b.height*s)),Image.LANCZOS);bx,by=1000,1440;bg.alpha_composite(b,(bx,by))
d.text((60,1470),'One deck up',font=F(48),fill=INK);d.multiline_text((60,1540),'The gallery looks down on the war table.\nBehind it is an open deck round the first funnel.\nThe two funnels are the trunks up to the hull:\nthey carry the ship, and could hold a lift.',font=F(32,'light'),fill=INK,spacing=9)
y=1930;d.line([(60,y),(60+10*U,y)],fill=INK,width=5);[d.line([(60+k*U,y-12),(60+k*U,y+12)],fill=INK,width=5) for k in(0,5,10)];d.text((60+10*U+22,y),'10 metres',font=F(32,'light'),fill=INK,anchor='lm');d.text((W-60,y),'Red: can be locked from inside',font=F(32),fill=LOCK,anchor='rm')
bg.convert('RGB').save(sys.argv[1],quality=90)
