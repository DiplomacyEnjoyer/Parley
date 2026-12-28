# The labelled floor plan. First: VIEW=plan0,plan1,plan2 SPP=16 SIZE=1800 python ship.py view   Then: python plan.py out.jpg
import sys
from PIL import Image,ImageDraw,ImageFont
BG,INK,LOCK,SOFT=(238,231,216),(38,52,62),(186,66,34),(110,112,108)
F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
K=1800/42;fl=[Image.open('/tmp/bld/out/a_plan%d.png'%i) for i in range(3)];im=Image.new('RGB',(1800,1975),BG);d=ImageDraw.Draw(im)
OFF=[(0,150),(0,1040),(760,930)]  # where each floor's picture goes
im.paste(fl[0],OFF[0],fl[0]);c=fl[1];im.paste(c,OFF[1],c);c=fl[2];im.paste(c,OFF[2],c)
def at(f,x,y):return OFF[f][0]+900+(y+7.6)*K,OFF[f][1]+514+(x-.3)*K
def label(f,to,box,t,sub='',lock=False,anchor='l'):  # box: where the words start, in picture pixels
    x,y=box;col=LOCK if lock else INK;w=max(d.textlength(t,F(31)),*(d.textlength(s,F(23,'light')) for s in sub.split('\n')));x0=x-w if anchor=='r' else x
    h=36+27*(sub.count('\n')+1 if sub else 0);p=at(f,*to);ex=min(max(p[0],x0),x0+w);ey=y-4 if p[1]<y else y+h+2;d.line([(ex,ey),p],fill=col,width=2);d.ellipse([p[0]-6,p[1]-6,p[0]+6,p[1]+6],fill=col)
    d.text((x0,y),t,font=F(31),fill=col);d.multiline_text((x0,y+36),sub,font=F(23,'light'),fill=INK,spacing=3)
d.text((50,34),'The airship',font=F(60),fill=INK);d.text((400,42),'Orange = a room you can lock (three, like the villa).',font=F(26),fill=LOCK);d.text((400,76),'The nose of the ship is on the right.',font=F(26),fill=SOFT)
for t,p in(('MAIN DECK',(50,132)),('UPSTAIRS, INSIDE THE BALLOON',(50,1190)),('ON THE ROOF',(1240,1190))):d.text(p,t,font=F(25),fill=SOFT)
label(0,(-.2,.0),(1330,150),'War table','bell above, everyone comes back')
label(0,(4.6,2.0),(960,985),'Window walk','one step down, so nobody blocks\nthe view; telescopes, ship\'s controls')
label(0,(11.2,8.4),(1560,805),'1  The basket','everyone can see\nwho is in it',True)
label(0,(-10.4,-18.6),(640,150),'2  The engine car','the engine drowns out your voices',True)
label(0,(1.2,-11.8),(470,905),'The well','sofas round an open floor,\nthe war right below',anchor='l')
label(0,(3.3,-9.4),(790,900),'Piano')
label(0,(-3.5,-15.6),(560,268),'Bar')
label(0,(2.0,-19.6),(130,905),'Open deck','deck chairs, signal lamp,\nballast levers')
label(1,(1.2,-24.6),(60,1790),'3  The ballast bath','the ship\'s spare water, heated; the deaf old men',True)
label(1,(-.4,-13.0),(400,1255),'The silk hall','a walkway under the gas bags')
label(1,(2.0,-13.6),(640,1830),'Lift to the roof','draw the curtain, open it,\nyou are there: no moving')
label(1,(-1.0,-4.6),(1115,1660),'Balcony','looks down on the table,\nbig hanging map, speaking tube')
label(2,(-.4,-15.0),(1240,1270),'Roof terrace','sofas, plants, telescopes, open sky')
im.save(sys.argv[1],quality=93)
