# The four boards with the inventions of the 1900s airship and the Iron Wheel: pictures with captions, and numbered plans with a list.
# Needs the pictures of inventions1900.py (a_*.png) and hotel-source/wheel_inventions.py (w_*.png) in IN.   IN=/tmp/bld/out OUT=folder python inv_boards.py
import os
from PIL import Image,ImageDraw,ImageFont
I=os.environ.get('IN','/tmp/bld/out');O=os.environ['OUT'];F='/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'
f=lambda s,b=0:ImageFont.truetype(F%('-Bold' if b else ''),s)
BG,INK,BLUE,BROWN,RED='#faf9f3','#1f1e1a','#1f5f96','#97530f','#8c2a14'
REAL,TOLD=(BLUE,'really built'),(BROWN,'drawn or told, not built')
A=[(1,'wireless','Wireless desk',REAL,'on an airship in 1910','ticks like Morse code when a player hands in orders','War room, under the balcony'),
(2,'cat','Kiddo, the stowaway cat',(BLUE,'really happened'),'on that same airship, 1910','swings in his sack and looks at whoever is talking','Lounge, over the floor opening'),
(3,'pigeons','Pigeon photographers',REAL,'Germany, patent 1908','bring you photos of the front to hang on the string','Open deck'),
(4,'topophone','Great ears for fog',REAL,'the topophone, America, 1880','put them on and you hear the guns below','Open deck'),
(5,'mutoscope','Crank picture show',REAL,'the Mutoscope, patent 1895','turn the crank to see last turn\'s battles again','Lounge'),
(6,'theatro','Opera by telephone',REAL,'the theatrophone, Paris, 1890','lift a receiver: music only you can hear','Silk walkway'),
(7,'barber','Machine barber',(BROWN,'drawn, never built'),'French picture card, about 1900','shaves one of the old men in the bath, slowly','Ballast bath'),
(8,'glider','Lilienthal\'s glider',REAL,'Germany, 1893 to 1896','hangs under the silk and sways as the ship drifts','Silk walkway, over your head'),
(9,'highdinner','Dinner in the air',(BROWN,'told of him, thin proof'),'pilot Santos-Dumont, Paris','two private seats on a table two metres high','Roof terrace'),
(10,'equilibrator','The dragging tail',REAL,'the equilibrator, 1906 to 1910','trails under the ship and holds it at one height','Outside, under the open deck')]
W=[(1,'telescope','Great Paris Telescope',REAL,'World\'s Fair, Paris, 1900','look in and see the war below close up','Lookout; the tube is outside'),
(1,'telescope_out','The telescope from outside',REAL,'60 metres long; ours is shorter','the round mirror at its far end turns',''),
(2,'organ','Electric organ',REAL,'the Telharmonium, 1906','the ship\'s music; you can play it by hand','Gallery'),
(3,'tesla','Tesla coil',REAL,'Colorado Springs, 1899','throws sparks when orders collide','Great hall'),
(4,'radium','Radium fireplace',(BROWN,'drawn, never built'),'French picture card, about 1900','glows in the fire circle, and nobody worries','Fire circle'),
(5,'brickmoon','The Brick Moon',(BROWN,'from a story'),'a space station in a tale of 1869','its 37 people jump when all orders are in','Outside, seen from the hall'),
(6,'lightbath','Electric light bath',REAL,'Dr Kellogg, about 1890','one of the old men cooks in it and stares at you','Bathhouse'),
(7,'school','Learning machine',(BROWN,'drawn, never built'),'French picture card, about 1900','put on a helmet and it tells you the rules','Gallery'),
(8,'boat','Tesla\'s radio boat',REAL,'New York, 1898','steer it round the pond with the lever','Winter garden'),
(9,'dog','Verne\'s dead dog',(BROWN,'from a story'),'"Around the Moon", 1870','thrown out in space, he follows the ship for ever','Outside the shell\'s window'),
(10,'telegraphone','Voice recorder',REAL,'the Telegraphone, Paris, 1900','leave a spoken message for one player','Treaty vault'),
(11,'scrubber','Scrubbing machine',(BROWN,'drawn, never built'),'French picture card, about 1900','rolls about and scrubs the hall floor','Great hall')]
def pic(im,p,x,y,w):
    q=Image.open(f'{I}/{p}.png').convert('RGB');h=w*9//16;im.paste(q.resize((w,h),Image.LANCZOS),(x,y));return h
def cell(im,d,p,e,x,y,w=620):
    n,k,name,(c,_),_s,do,_p=e;h=pic(im,p+k,x,y,w);d.rectangle((x,y+h,x+8,y+h+68),fill=c);d.text((x+18,y+h+6),f'{n}  {name}',font=f(24,1),fill=INK);d.text((x+18,y+h+39),do,font=f(19),fill=INK);assert d.textlength(do,font=f(19))<w-18,do
def key(d,x,y,title,L):
    d.text((x,y),title,font=f(26,1),fill=INK);y+=48
    for c,t in((BLUE,'really built, or really happened'),(BROWN,'drawn on cards or told, not built')):d.rectangle((x,y+3,x+22,y+23),fill=c);d.text((x+34,y),t,font=f(21),fill=INK);y+=36
    y+=8
    for t in L:d.text((x,y),t,font=f(20),fill=INK);y+=30
def board(out,title,lead,ktitle,L,E,p,side):
    G=E[1:] if side else E;R=(len(G)+2)//3;im=Image.new('RGB',(1940,76+709+24+R*445-10),BG);d=ImageDraw.Draw(im);d.text((20,18),title,font=f(34,1),fill=INK);pic(im,lead,20,76,1260);key(d,1300,82,ktitle,L)
    if side:cell(im,d,p,E[0],1300,76+709-349-68)
    for i,e in enumerate(G):cell(im,d,p,e,20+(i%3)*640,809+i//3*445)
    im.save(out,quality=90)
board(f'{O}/1900s-airship/1-pictures.jpg','1900s airship: the inventions (rough pictures)','a_lounge2','The lounge, looking forward',['What each one does in the game is our','idea. The piano was there already.'],A,'a_',1)
board(f'{O}/iron-wheel/1-pictures.jpg','Iron Wheel: the inventions (rough pictures)','w_hall','The great hall, looking out',['What each one does in the game is our','idea. In this one picture you can see','four of them: the telescope on the left,','the Tesla coil and the Brick Moon on','the right, and a bit of the scrubbing','machine at the lower left.'],W,'w_',0)
# ---- plans
def dot(d,x,y,n,to=None):
    if to:d.line((x,y,*to),fill=RED,width=4)
    d.ellipse((x-22,y-22,x+22,y+22),fill='white',outline=RED,width=5);d.text((x,y),str(n),font=f(22,1),fill=RED,anchor='mm')
def lab(d,x,y,t):d.text((x,y),t,font=f(22),fill=INK,anchor='mm',stroke_width=4,stroke_fill='white')
def entry(d,x,y,e):
    n,_,name,(c,s),src,do,where=e;d.ellipse((x,y+4,x+46,y+50),fill='white',outline=c,width=4);d.text((x+23,y+27),str(n),font=f(22,1),fill=c,anchor='mm')
    d.text((x+62,y),name,font=f(25,1),fill=INK);assert d.textlength(f'{s}: {src}',font=f(19,1))<565,src;d.text((x+62,y+34),f'{s}: {src}',font=f(19,1),fill=c);d.text((x+62,y+61),do,font=f(19),fill=INK);d.text((x+62,y+86),where,font=f(19),fill='#6b675c')
note='Rough places. The room left for walking has not been measured yet.'
im=Image.new('RGB',(2160,1420),BG);d=ImageDraw.Draw(im);d.text((20,18),'1900s airship: where each invention stands',font=f(34,1),fill=INK);d.rectangle((0,76,1430,1420),fill='white')
def part(p,box,at):
    q=Image.open(f'{I}/{p}.png').convert('RGBA').crop(box);im.paste(q,at,q)
part('a_plan0',(0,0,1600,914),(-90,90));part('a_plan1',(0,180,1000,710),(10,970-20));part('a_plan2',(312,364,658,560),(1042,1114))
P=lambda x,y:(x-90,y+90)
d.text((470,94),'Main deck',font=f(26,1),fill=INK);d.text((30,960),'Up inside the hull',font=f(26,1),fill=INK);d.text((1030,1040),'Roof terrace',font=f(26,1),fill=INK)
for t,x,y in(('War table',1086,440),('Lounge',640,365),('Open deck',345,480),('Basket',1410,770),('Engine car',330,175)):lab(d,*P(x,y),t)
lab(d,150,1290,'Ballast bath');lab(d,500,1160,'Silk walkway');lab(d,925,1290,'Balcony')
for n,x,y in((1,858,292),(2,640,443),(3,430,345),(4,292,354),(5,824,340)):dot(d,*P(x,y),n)
dot(d,*P(180,440),10,P(262,440));dot(d,10+654,950+372-180,6);dot(d,10+163,950+367-180,7);dot(d,10+560,950+445-180,8);dot(d,1030+178,1090+114,9)
for i,e in enumerate(A):entry(d,1470,92+i*124,e)
d.text((1470,1350),'8 hangs over your head, 10 hangs outside.',font=f(19),fill=INK);d.text((1470,1378),note,font=f(17),fill=INK)
im.save(f'{O}/1900s-airship/2-floor-plan.jpg',quality=90)
E2=[e for e in W if e[1]!='telescope_out'];q=Image.open(f'{I}/w_plan.png').convert('RGBA');q=q.resize((1600,q.height*1600//q.width),Image.LANCZOS);q.paste((0,0,0,0),(0,285,160,907));q.paste((0,0,0,0),(1490,0,1600,907))
im=Image.new('RGB',(1940,76+930+4*124+70),BG);d=ImageDraw.Draw(im);d.text((20,18),'Iron Wheel: where each invention stands',font=f(34,1),fill=INK);d.rectangle((0,76,1940,996),fill='white');X0,Y0=150,80;im.paste(q,(X0,Y0),q);P=lambda x,y:(x+X0,y+Y0)
for t,x,y in(('Lookout',836,135),('Bathing ball',530,205),('Bathhouse',255,585),('Winter garden',455,640),('Great hall',836,300),('War table',836,545),('Fire circle',1168,635),('Shell',1395,545),('Gallery (upstairs)',830,690),('Treaty vault',900,850)):lab(d,*P(x,y),t)
for n,x,y in((1,480,77),(2,908,716),(3,974,396),(4,1168,536),(6,297,524),(7,718,722),(8,562,566),(10,752,802),(11,735,530)):dot(d,*P(x,y),n)
dot(d,*P(1383,300),9,P(1383,345));dot(d,*P(1250,170),5);x,y=P(1280,155);d.line((x,y,x+110,y-55),fill=RED,width=4);d.polygon([(x+130,y-65),(x+100,y-64),(x+112,y-38)],fill=RED);lab(d,x+100,y+62,'far outside, that way')
for i,e in enumerate(E2):entry(d,20+(i//4)*640,1016+i%4*124,e)
d.text((20,1016+4*124+12),note,font=f(19),fill=INK);im.save(f'{O}/iron-wheel/2-floor-plan.jpg',quality=90)
