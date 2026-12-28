# Puts names on the plan that wheelworld.py draws (TAKE=plan). python wheelplan.py <out.jpg>
import sys
from PIL import Image,ImageDraw,ImageFont
im=Image.open('/tmp/bld/out/p_plan.png');W,H=im.size;U=W/60;X=lambda x:W/2+x*U;Y=lambda y:H/2-(y-1.5)*U
bg=Image.new('RGBA',(W,H+300),(236,229,212,255));bg.alpha_composite(im,(0,150));d=ImageDraw.Draw(bg);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s);INK=(38,44,42);LOCK=(150,40,30)
d.text((60,40),'THE IRON WHEEL',font=F(64),fill=INK);d.text((60,118),'The part you can walk in, seen from above with the roofs off',font=F(34,'light'),fill=INK)
d.text((W/2,60),'Earth, Europe and the war',font=F(38),fill=INK,anchor='mm');d.line([(W/2,132),(W/2,92)],fill=INK,width=4);d.polygon([(W/2-13,102),(W/2+13,102),(W/2,82)],fill=INK)
def lab(x,y,n,t,a='la',lock=False,to=None,fr=None):
    c=LOCK if lock else INK;px,py=X(x),Y(y)+150
    if to:d.line([(X(fr[0]),Y(fr[1])+150) if fr else (px-10,py+20),(X(to[0]),Y(to[1])+150)],fill=c,width=3);d.ellipse((X(to[0])-7,Y(to[1])+143,X(to[0])+7,Y(to[1])+157),fill=c)
    d.text((px,py),n,font=F(38),fill=c,anchor=a);d.multiline_text((px,py+46),t,font=F(28,'light'),fill=c,anchor=a,align={'l':'left','r':'right','m':'center'}[a[0]],spacing=6)
lab(4.6,19.6,'Lookout','great telescope,\naimed at the fighting',to=(2.9,17.2))
lab(-16.6,16.6,'Bathing ball','open to everyone’s eyes,\nlike the sky jacuzzi','la',to=(-13.4,10.4),fr=(-14.0,13.6))
lab(-29,10.6,'Hammam','the old men; can be locked','la',True,to=(-25.6,3.2),fr=(-26.6,8.6))
lab(-20.2,-5.4,'Winter garden','path, stream, pond, orange trees,\nhanging bench','la',to=(-14.5,-2.6))
lab(9.4,11.6,'Great hall','war table, and a big copy\nof the map on an easel','la',to=(3.2,5.4))
lab(17,8.2,'The long table','seven places facing the war','la',to=(15.5,3.3))
lab(12.0,-6.6,'Fire circle','velvet sofa, gramophone','la',to=(13.4,-3.9))
lab(22.6,-4.4,'Docked shell','can be locked','la',True,to=(23.6,-.3),fr=(23.9,-4.3))
lab(9.4,-10.6,'Gallery','up the spiral stair, over the table;\nthe pneumatic post is underneath','la',to=(4.0,-8.6))
lab(1.0,-14.0,'Treaty vault','round safe door; can be locked','la',True,to=(-1.6,-13.0))
y=H+240;d.line([(60,y),(60+10*U,y)],fill=INK,width=5);[d.line([(60+k*U,y-12),(60+k*U,y+12)],fill=INK,width=4) for k in(0,5,10)];d.text((60+10*U+20,y),'10 metres',font=F(30,'light'),fill=INK,anchor='lm');d.text((W-60,y),'Red: can be locked from inside',font=F(30),fill=LOCK,anchor='rm')
bg.convert('RGB').save(sys.argv[1],quality=92)
