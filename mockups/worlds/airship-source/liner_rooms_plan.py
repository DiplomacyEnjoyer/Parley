# Floor plan of the liner airship with every room, passage, lock and hidden place. Bow on the left, starboard at the top, like the side view (v3_oside.png). python liner_rooms_plan.py out.jpg
import sys,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
Q=2;INK,PAPER=(38,44,42),(236,229,212);ROOM,LOCK,HID,PASS,SERV,WALL,FURN,WATER,MAPC=(250,246,236),(238,196,180),(243,214,130),(222,214,196),(208,216,212),(70,62,54),(176,128,84),(150,200,206),(66,112,122);RED,GOLD=(156,44,32),(150,104,10)
F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,int(s*Q));W,H=2600,2080
im=Image.new('RGB',(W*Q,H*Q),PAPER);d=ImageDraw.Draw(im);S=24.6;SB,FB=-39.3,19.6
def hw(y):
    if y>7:return 7.45*max(0,1-((y-7)/(FB-7))**2.3)**.62
    if y<-26:return 7.45*max(0,1-((-26-y)/(-26-SB))**2.5)**.55
    return 7.45
kw=lambda y:float(np.interp(-y,[34,40,47,56,70,100],[4.7,3.9,3.1,2.6,2.4,1.8]))
class V:
    def __init__(s,oy):s.oy=oy
    def p(s,x,y):return ((60+(FB+.6-y)*S)*Q,(s.oy-x*S)*Q)
    def poly(s,P,f,o=WALL,w=4):q=[s.p(*a) for a in P];d.polygon(q,fill=f);o and d.line(q+q[:1],fill=o,width=int(w*Q),joint='curve')
    def box(s,x0,x1,y0,y1,f,o=WALL,w=4):s.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],f,o,w)
    def line(s,P,c=WALL,w=4):d.line([s.p(*a) for a in P],fill=c,width=int(w*Q),joint='curve')
    def disc(s,x,y,r,f,o=WALL,w=3,ry=None):a,b=s.p(x,y);ry=ry or r;d.ellipse((a-ry*S*Q,b-r*S*Q,a+ry*S*Q,b+r*S*Q),fill=f,outline=o,width=int(w*Q))
    def gap(s,x0,x1,y0,y1,f=PASS):s.box(x0,x1,y0,y1,f,None)
    def num(s,x,y,n,c=INK):a,b=s.p(x,y);R=21*Q;d.ellipse((a-R,b-R,a+R,b+R),fill=c,outline=PAPER,width=3*Q);d.text((a,b),str(n),font=F(25),fill=PAPER,anchor='mm')
    def lock(s,x,y,c=RED):a,b=s.p(x,y);k=Q*1.0;d.rounded_rectangle((a-11*k,b-6*k,a+11*k,b+12*k),3*k,fill=c);d.arc((a-7.5*k,b-18*k,a+7.5*k,b+2*k),180,360,fill=c,width=int(4*k))
T=lambda x,y,t,s,f='sign',c=INK,a='la':d.text((x*Q,y*Q),t,font=F(s,f),fill=c,anchor=a)
T(60,34,'The new airship, every place aboard',58);T(60,108,'Seen from the side, then cut open and seen from above. The bow is on the left.',29,'light')
# from the side
sv=Image.open('/tmp/bld/out/v3_oside.png');k=1.24;sv=sv.resize((int(1900*k*Q),int(620*k*Q)),1);ox,oy=130,62;im.paste(sv,(ox*Q,oy*Q),sv);PX=lambda y:(ox+k*(950-(y+44)*8.407));PZ=lambda z:oy+k*(310-(z-12.2)*8.407)
def side(n,y,z,c=INK,to=None):
    a,b=PX(y)*Q,PZ(z)*Q;R=19*Q
    if to:e=(PX(to[0])*Q,PZ(to[1])*Q);d.line([(a,b),e],fill=c,width=3*Q);d.ellipse((e[0]-6*Q,e[1]-6*Q,e[0]+6*Q,e[1]+6*Q),fill=c)
    d.ellipse((a-R,b-R,a+R,b+R),fill=c,outline=PAPER,width=3*Q);d.text((a,b),str(n),font=F(23),fill=PAPER,anchor='mm')
for n,y,z,c,to in((1,22,-6,INK,(15,1.6)),(2,2,-6.5,INK,(1,1.6)),(4,-7,-6.5,INK,(-8,1.6)),(5,-13,13,GOLD,(-14.5,6.6)),(6,-13.5,-6.5,RED,(-13,1.6)),(8,-22,-6.5,INK,(-22,1.6)),(9,-29,-6.5,INK,(-29,1.6)),(10,-36,-6.5,RED,(-35,1.6)),(11,-43.5,-6.5,INK,(-47,1.2)),(12,-61,-11.4,RED,(-54,-11.4)),(14,-65,-6,INK,(-65,1.6)),(15,-73,-6,RED,(-72,2.0)),(14,-92,-5.2,INK,(-92,3.0))):side(n,y,z,c,to)
# the main deck
A=V(1105);T(60,812,'Main deck',40)
Y=np.linspace(FB,SB,160);A.poly([(hw(y),y) for y in Y]+[(-hw(y),y) for y in Y[::-1]],ROOM,WALL,7)
part=lambda y0,y1,f:A.poly([(hw(y),y) for y in np.linspace(y0,y1,40)]+[(-hw(y),y) for y in np.linspace(y1,y0,40)],f,WALL,4)
part(-6.3,-10.1,PASS);part(-27.6,-30.4,PASS);part(-30.4,SB+.02,LOCK);A.box(-7.45,7.45,-16.2,-10.1,PASS);A.box(-7.45,-.85,-15.7,-10.1,LOCK);A.box(1.55,7.45,-15.7,-10.1,SERV);A.line([(hw(9.5),9.5),(1.7,9.5)]);A.line([(-1.7,9.5),(-hw(9.5),9.5)])
# keel
YK=np.linspace(-34.6,-77,60);A.poly([(kw(y),y) for y in YK]+[(-kw(y),y) for y in YK[::-1]],PASS,WALL,6);part(-30.4,SB+.02,LOCK)
A.poly([(-hw(y)+.15,y) for y in np.linspace(-30.5,-37.6,20)]+[(-1.0,-39.6),(-1.0+1.5,-39.6)]+[(-max(hw(y)-1.5,.2),y) for y in np.linspace(-37.4,-30.5,20)],PASS,WALL,3)   # the way round the bath
A.box(-kw(-49.8),kw(-49.8),-55.9,-43.6,ROOM);A.poly([(1.75*math.cos(t),(-46.9 if math.sin(t)>0 else -53.6)+1.75*math.sin(t)) for t in np.linspace(0,2*math.pi,41)],WATER,WALL,3)
A.poly([(1.45*max(0,1-abs(t)**2.4)**.7,-50.2+4.4*t) for t in np.linspace(-1,1,31)]+[(-1.45*max(0,1-abs(t)**2.4)**.7,-50.2+4.4*t) for t in np.linspace(1,-1,31)],LOCK,WALL,3);A.box(-.62,.62,-50.7,-49.4,MAPC,WALL,2);A.box(-.4,.4,-52.8,-52.0,(250,250,250),RED,3)
A.box(-.75,kw(-65),-68.2,-62.2,SERV);A.box(-.75,kw(-72),-75.0,-69.2,LOCK)
# furniture
A.poly([(1.5,2.4),(-1.5,2.4),(-1.9,2.0),(-1.9,-1.4),(-1.5,-1.8),(1.5,-1.8),(1.9,-1.4),(1.9,2.0)],FURN,WALL,3);A.box(-1.35,1.35,-1.25,1.85,MAPC,None);A.box(-2.35,2.35,-6.25,-5.95,MAPC,WALL,2)
for s in(-1,1):
    for y in(-5.45,-2.35,.75,3.85,6.95):A.disc(s*5.75,y,.14,WALL,None)
    for y in(-3.9,3.4,4.9):A.disc(s*6.75,y,.40,FURN,WALL,2)
    for i in range(9):A.line([(s*(1.8+.45*i),-9.9),(s*(1.8+.45*i),-8.9)],WALL,2)
    A.line([(s*1.8,-8.9),(s*5.4,-8.9)],WALL,2);A.gap(s*3.95-.5,s*3.95+.5,-6.45,-6.15)
A.box(4.6,5.5,-26.9,-17.4,FURN,WALL,3);[A.disc(3.9,y,.28,FURN,WALL,2) for y in np.linspace(-18.4,-26,7)];A.disc(-4.2,-12.9,.95,FURN,WALL,3);A.box(-7.4,-7.1,-14.3,-11.8,FURN,WALL,2);A.box(1.9,5.2,-13.2,-12.6,FURN,WALL,2)
A.disc(1.4,-34.4,1.75,WATER,FURN,6);A.disc(0,17.2,.45,FURN,WALL,2);A.box(2.3,3.9,11.6,13.4,MAPC,WALL,2);A.box(.1,1.0,-67,-63.6,FURN,WALL,2);A.box(1.5,2.2,-74.6,-72.4,FURN,WALL,2);A.box(1.5,2.2,-71.8,-69.6,FURN,WALL,2);A.box(-.1,.8,-73,-71.6,MAPC,WALL,2)
# doors
for x0,x1,y in((-1.7,1.7,9.5),(-.6,1.3,-10.1),(-.6,1.3,-16.2),(-.8,.8,-27.6),(-.1,1.1,-30.4),(-5.9,-4.9,-30.4),(-2.0,-1.0,-43.6),(-2.0,-1.0,-55.9)):A.gap(x0,x1,y-.16,y+.16,(255,255,255))
for x,y0,y1 in((-.85,-13.4,-12.4),(1.55,-12.2,-11.0),(-.75,-65.6,-64.6),(-.75,-72.6,-71.6),(7.45,-29.7,-28.4)):A.gap(x-.14,x+.14,y0,y1,(255,255,255))
A.line([(7.7,-28.4),(8.9,-28.4)],INK,3);A.line([(7.7,-29.7),(8.9,-29.7)],INK,3);a,b=A.p(9.75,-29.05);d.text((a,b),'way aboard',font=F(23,'light'),fill=INK,anchor='mm')
a,b=A.p(0,-77.4);T(a/Q+8,b/Q-32,'to the second',22,'light');T(a/Q+8,b/Q-6,'engine room',22,'light');T(a/Q+8,b/Q+20,'and the fins',22,'light')
for x,y,n,c in((0,13.2,1,INK),(-4.2,0,2,INK),(0,-7.9,4,INK),(-5.7,-11.2,6,RED),(3.6,-11.3,7,INK),(-1.6,-22,8,INK),(2.6,-29,9,INK),(1.4,-34.4,10,RED),(2.25,-44.9,11,INK),(-.0,-48.4,12,RED),(-1.55,-59.2,13,INK),(1.4,-66.9,14,INK),(1.4,-71.0,15,RED)):A.num(x,y,n,c)
for x,y in((-2.6,-12.9),(2.7,-32.0),(0,-54.05),(.35,-74.2)):A.lock(x,y)
# above
B=V(1530);T(60,1330,'Above it',40)
for s in(-1,1):B.box(min(s*5.75,s*7.45),max(s*5.75,s*7.45),-10.1,9.4,ROOM)
B.box(-5.75,5.75,-7.45,-6.3,PASS);B.box(-5.75,5.75,-10.1,-7.45,(226,219,202),WALL,2);B.box(-5.6,5.6,-6.2,9.3,(228,221,204),None);T(B.p(0,1.6)[0]/Q,B.p(0,1.6)[1]/Q,'open to the saloon below',25,'light',(120,112,98),'mm')
for s in(-1,1):
    for i in range(9):B.line([(s*(1.8+.45*i),-9.9),(s*(1.8+.45*i),-8.9)],WALL,2)
def bag(x0,x1):B.poly([(x0,-10.8),(x1,-10.8),(x1+.0,-20.5),(x0,-20.5)],(232,216,178),(190,160,104),3)
bag(-14.4+4.6,-7.9);bag(-5.2,1.5);B.box(-7.75,-5.35,-19.6,-10.1,HID);B.box(-7.0,-6.1,-17.4,-13.6,FURN,WALL,2);B.gap(-7.05,-6.05,-10.25,-9.95,(255,255,255));q=B.p(-1.9,-15.6);d.text(q,'gas bag',font=F(25,'light'),fill=(130,104,60),anchor='mm');q=B.p(-8.9,-15.6);d.text(q,'gas bag',font=F(25,'light'),fill=(130,104,60),anchor='mm')
B.num(6.6,1.5,3);B.num(-6.6,1.5,3);B.num(-6.55,-12.2,5,GOLD);B.lock(-6.55,-18.7,GOLD);a,b=B.p(-6.55,-19.8);d.multiline_text((a+14*Q,b),'reached through\na painting\non the landing',font=F(23,'light'),fill=GOLD,anchor='lm',spacing=3*Q)
# the list
L=[(1,'Bridge',''),(2,'Saloon','war table, clock, live map'),(3,'Gallery','both sides, over the saloon'),(4,'Stair hall','behind the map wall'),(5,'Sailmaker’s loft','hidden; only a suggestion'),(6,'Writing cabin','where the vault was; locks'),(7,'Pantry','drinks over the counter'),(8,'Dining room','table over the war'),(9,'Lobby','where one comes aboard'),(10,'Bathhouse','the deaf old men; locks'),(11,'Berth','walk round the open hatch'),(12,'Sidecar','goes down, elevator; locks'),(13,'Passage','in the keel, with water ballast'),(14,'Engine rooms','two, loud, always open'),(15,'Engineers’ cabin','next to the noise; locks')]
x0,y0=1268,1345
for i,(n,t,s) in enumerate(L):
    x=x0+(i//8)*650;y=y0+(i%8)*52;c=RED if n in(6,10,12,15) else GOLD if n==5 else INK;R=19;d.ellipse(((x-R)*Q,(y-R)*Q,(x+R)*Q,(y+R)*Q),fill=c);d.text((x*Q,y*Q),str(n),font=F(23),fill=PAPER,anchor='mm');T(x+32,y,t,29,'sign',c,'lm');d.text((x*Q+32*Q+d.textlength(t,font=F(29))+14*Q,y*Q),s,font=F(24,'light'),fill=INK,anchor='lm')
y=1840;d.line([(60*Q,(y-24)*Q),((W-60)*Q,(y-24)*Q)],fill=(190,180,160),width=2*Q)
def key(x,f,t,c=INK):d.rectangle((x*Q,y*Q,(x+46)*Q,(y+34)*Q),fill=f,outline=WALL,width=2*Q);T(x+60,y+17,t,27,'sign',c,'lm')
key(60,LOCK,'Can be locked: one sees who is inside, and can knock',RED);key(830,HID,'Hidden: nobody sees who is inside, but one can knock',GOLD);key(1610,PASS,'Hallways and stairs');key(1960,MAPC,'Live map');key(2170,SERV,'Work rooms')
y=1925;d.line([(60*Q,y*Q),((60+10*S)*Q,y*Q)],fill=INK,width=5*Q);[d.line([((60+k_*S)*Q,(y-10)*Q),((60+k_*S)*Q,(y+10)*Q)],fill=INK,width=4*Q) for k_ in(0,5,10)];T(60+10*S+20,y,'10 metres',27,'light',INK,'lm');T(720,y,'The side view is an older drawing of the same ship: outside nothing has changed, its sidecar is still the small one.',27,'light',INK,'lm')
im=im.crop((0,0,W*Q,1980*Q)).resize((W,1980),1);im.save(sys.argv[1],quality=91)
