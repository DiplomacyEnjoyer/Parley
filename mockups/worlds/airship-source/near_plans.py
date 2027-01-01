# Three ways to keep every talking place close to the map table. Plans only, bow on the left, metres. Seconds = way in metres / 2 (the villa's walking pace), stairs counted by their sloping length.
import math,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
Q=2;INK,PAPER=(38,44,42),(236,229,212);ROOM,LOCK,HID,PASS,AIR,WALL,FURN,WATER,MAPC=(250,246,236),(238,196,180),(243,214,130),(226,218,200),(196,220,234),(70,62,54),(190,146,100),(140,196,206),(66,112,122);RED,GOLD,BLUE=(156,44,32),(150,104,10),(38,92,128)
F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,int(s*Q));W,H=2620,2210;S=29.5
im=Image.new('RGB',(W*Q,H*Q),PAPER);d=ImageDraw.Draw(im);T=lambda x,y,t,s,f='sign',c=INK,a='la':d.text((x*Q,y*Q),t,font=F(s,f),fill=c,anchor=a)
class V:
    def __init__(s,ox,oy):s.ox,s.oy=ox,oy
    def p(s,x,y):return ((s.ox+(7.2-y)*S)*Q,(s.oy-x*S)*Q)
    def poly(s,P,f=None,o=WALL,w=4):q=[s.p(*a) for a in P];f and d.polygon(q,fill=f);o and d.line(q+q[:1],fill=o,width=int(w*Q),joint='curve')
    def box(s,x0,x1,y0,y1,f,o=WALL,w=4):s.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],f,o,w)
    def line(s,P,c=WALL,w=4):d.line([s.p(*a) for a in P],fill=c,width=int(w*Q),joint='curve')
    def disc(s,x,y,r,f,o=WALL,w=3):a,b=s.p(x,y);k=r*S*Q;d.ellipse((a-k,b-k,a+k,b+k),fill=f,outline=o,width=int(w*Q))
    def gap(s,x0,x1,y0,y1,f=(255,255,255)):s.box(x0,x1,y0,y1,f,None)
    def name(s,x,y,t,sec=None,c=INK,lock=False,sz=25):
        a,b=s.p(x,y);L=t.split('\n');h=sz*1.12*Q;n=len(L)+(1.15 if sec else 0);b-=h*(n-1)/2
        for q in L:d.text((a,b),q,font=F(sz),fill=c,anchor='mm');b+=h
        if sec:
            t='%d s'%round(sec);f=F(25);w=d.textlength(t,font=f);k=15*Q if lock else 0;b+=3*Q;d.rounded_rectangle((a-w/2-13*Q-k,b-16*Q,a+w/2+13*Q+k*.6,b+16*Q),16*Q,fill=c);d.text((a+k*.45,b),t,font=f,fill=PAPER,anchor='mm')
            if lock:x=a-w/2-13*Q;d.rounded_rectangle((x-6*Q,b-3*Q,x+10*Q,b+10*Q),3*Q,fill=PAPER);d.arc((x-3*Q,b-11*Q,x+7*Q,b+3*Q),180,360,fill=PAPER,width=3*Q)
    def stairs(s,x0,x1,y0,y1):s.box(x0,x1,y0,y1,PASS,WALL,2);[s.line([(x0,y),(x1,y)],WALL,2) for y in np.arange(min(y0,y1),max(y0,y1),.42)]
SEC=lambda *P:sum(math.dist(a,b) for a,b in zip(P,P[1:]))/2
nose=lambda w=6.5,yc=.4,b=6.2:[(-w*math.cos(t),yc+b*math.sin(t)) for t in np.linspace(0,math.pi,41)]
def hull(v,ye,w2=5.7,f=ROOM):  # the globe, then the long cabin with a round stern
    P=nose()+[(6.5,-5.0),(w2,-6.2)]+[(w2*math.cos(t),ye+2.6-2.6*math.sin(t)) for t in np.linspace(0,math.pi,31)]+[(-w2,-6.2),(-6.5,-5.0)];v.poly(P,f,BLUE,7);return P
def table(v):v.poly([(1.9,1.9),(-1.9,1.9),(-1.9,-1.9),(1.9,-1.9)],FURN,WALL,3);v.box(-1.5,1.5,-1.5,1.5,MAPC,None);v.name(0,0,'War table',None,(255,255,255),sz=23)
def well(v,x,y,r=1.35):v.disc(x,y,r,AIR,FURN,7)
def dine(v,y0,y1):
    for s in(-1,1):
        v.box(s*4.3,s*5.0,y0,y1,FURN,WALL,2);[v.disc(s*3.85,y,.26,FURN,WALL,2) for y in np.arange(y0+.8,y1-.3,1.35)]
def upper(v,walk1,rooms=False):  # the hull's outline, dashed, and its gas bags
    for s in(-1,1):v.box(s*1.75,s*5.4,walk1,-10.2,(232,216,178),(190,160,104),2) if not rooms else 0
    v.box(-1.75,1.75,walk1,-9.0,PASS,WALL,3)
def head(y,k,t,L):
    d.ellipse((60*Q,y*Q,124*Q,(y+64)*Q),fill=INK);T(92,y+32,k,40,a='mm',c=PAPER);T(142,y+32,t,44,a='lm');[T(60,y+74+i*37,q,29,'light') for i,q in enumerate(L)]
T(60,30,'Three ways to keep everything close',60);T(60,106,'The bow is on the left. The number is the walk from the war table in seconds, at the walking pace of the villa. Blue outline: curved glass wall.',29,'light')
oxA,oxB=60,1380;out={}
def foot(y):T(oxA,y,'Main deck',27,'light');T(oxB,y,'Above it',27,'light')
# ------------------------------------------------ 1: all on one floor
y=170;head(y,'1','Balcony in the middle',('Map room and saloon are one tall open room. The balcony crosses it and divides it without a wall: you walk under it. Bar, bath and sidecar are off the far end of the saloon.',));oy=y+345;A=V(oxA,oy);B=V(oxB,oy);foot(y+118)
hull(A,-29.4);table(A);A.box(-1.9,1.9,-5.75,-5.4,MAPC,WALL,2);A.line([(-5.7,-9.4),(5.7,-9.4)],(170,160,140),2);A.line([(-6.1,-5.6),(6.1,-5.6)],(170,160,140),2)
for s in(-1,1):A.stairs(s*5.0,s*6.0,-5.5,-1.0)
A.name(3.2,-7.5,'under the\nbalcony',None,(120,112,98),sz=21);well(A,0,-13.2);dine(A,-17.6,-10.0);t=SEC((2.3,-1),(2.6,-5),(2,-13));A.name(2.6,-14.0,'Saloon, dining\non both sides',t,sz=23)
A.box(1.2,5.7,-25.2,-18.4,LOCK);A.box(-5.7,-1.2,-25.2,-18.4,LOCK);A.gap(1.05,1.35,-20.6,-19.4);A.gap(-1.35,-1.05,-20.6,-19.4);a=SEC((2.3,-1),(2.6,-5),(1.8,-13),(0,-19),(1.2,-20));A.name(3.5,-21.8,'Bar',a,RED,True);A.name(-3.5,-21.8,'Bath',a,RED,True)
A.poly([(1.9*math.cos(q),-27.2+1.9*math.sin(q)*.95) for q in np.linspace(0,2*math.pi,41)],LOCK,WALL,4);c=SEC((2.3,-1),(2.6,-5),(1.8,-13),(0,-19),(0,-25.4));A.name(0,-27.2,'Sidecar',c,RED,True,23)
B.poly(nose()+[(6.5,-5.5),(-6.5,-5.5)],(228,234,232),BLUE,4);B.name(0,2.4,'open down to the map',None,(110,120,120),sz=23);B.box(-5.9,5.9,-9.4,-5.5,ROOM);B.box(-5.6,5.6,-18.4,-10.6,(228,234,232),None) if 0 else None
upper(B,-25.5);B.gap(-1.5,1.5,-9.55,-9.0,PASS);B.poly([(-1.7,-5.5),(-1.7,-3.2),(-1.0,-2.1),(1.0,-2.1),(1.7,-3.2),(1.7,-5.5)],LOCK,BLUE,5);s0=((2.3,-1),(5.5,-1),(5.5,-6.9))
b=SEC(*s0);B.name(3.9,-7.45,'Balcony',b,sz=23);g=SEC(*s0,(0,-6.4),(0,-5));B.name(0,-3.95,'Glass\nbox',g,RED,True,20);w_=SEC(*s0,(0,-7.5),(0,-12));B.name(0,-13.2,'Walkway in the hull',w_)
B.stairs(-1.6,1.6,-20.6,-17.8);r=SEC(*s0,(0,-7.5),(0,-17.8))+5.5;B.name(0,-22.9,'up to the\nroof terrace',r);B.box(1.75,4.6,-17.4,-10.6,HID);h=SEC(*s0,(0,-7.5),(0,-10.9),(1.8,-10.9));B.name(3.15,-14,'Loft, hidden',h,GOLD,True);B.name(-3.5,-17.5,'gas bag',None,(130,104,60),sz=22);out['1']=dict(saloon=t,bar=a,sidecar=c,box=g,walk=w_,roof=r)
# ------------------------------------------------ 2: rooms in the middle
y=850;head(y,'2','Bar and bath in the middle',('Both are right behind the map table. Their roof is the balcony, and it looks down on the map room in front and the saloon behind. The saloon gets the whole stern, with an open deck.',));oy=y+345;A=V(oxA,oy);B=V(oxB,oy);foot(y+118)
hull(A,-26.0);table(A);A.box(-5.9,-1.5,-12.6,-6.0,LOCK);A.box(1.5,5.9,-12.6,-6.0,LOCK);A.line([(1.5,-6.0),(5.9,-6.0)],BLUE,7);A.box(-5.3,-1.9,-5.9,-5.6,MAPC,WALL,2)
for s in(1,):A.stairs(5.0,6.1,-5.3,-1.0)
A.stairs(-6.1,-5.0,-4.9,-.6)
A.gap(1.35,1.65,-8.4,-7.2);A.gap(-1.65,-1.35,-8.4,-7.2);a=SEC((2.3,-1),(2.1,-2.5),(.6,-6.5),(1.5,-7.8));A.name(3.7,-9.3,'Bar, with a glass\nfront to the map',a,RED,True,22);A.name(-3.7,-9.3,'Bath',a,RED,True);A.name(3.5,-3.9,'bar sees the map',None,BLUE,sz=20) if 0 else None
well(A,0,-16.6);dine(A,-22.4,-13.6);t=SEC((2.3,-1),(2.1,-2.5),(0,-6.5),(0,-14));A.name(2.65,-18.2,'Saloon, dining\non both sides',t,sz=23)
A.box(-3.2,3.2,-31.5,-26.0,AIR,WALL,4);A.gap(-1.0,1.0,-26.3,-25.7);k=SEC((2.3,-1),(2.1,-2.5),(0,-6.5),(0,-13),(1.8,-17),(0,-20),(0,-27));A.name(1.9,-28.7,'Open deck',k);A.poly([(-3.2-1.5+1.5*math.cos(q),-28.8+2.0*math.sin(q)) for q in np.linspace(0,2*math.pi,41)],LOCK,WALL,4);c=k+SEC((0,-27),(-3.1,-28.8));A.name(-4.7,-28.8,'Sidecar',c,RED,True,21)
B.poly(nose()+[(6.5,-6.0),(-6.5,-6.0)],(228,234,232),BLUE,4);B.name(0,1.0,'open down to the map',None,(110,120,120),sz=23);B.box(-5.9,5.9,-12.6,-6.0,ROOM);B.box(-5.7,5.7,-25.5,-12.6,(228,234,232),BLUE,4);b=SEC((2.3,-1),(5.5,-1),(5.5,-6.9));B.name(3.7,-9.3,'Balcony',b)
B.box(-1.75,1.75,-25.5,-12.6,PASS,WALL,3);B.gap(-1.5,1.5,-12.8,-12.4,PASS);w_=SEC((2.3,-1),(5.5,-1),(5.5,-6.9),(0,-11),(0,-14));B.name(0,-16.2,'Walkway',w_);B.stairs(-1.6,1.6,-20.9,-18.4);r=SEC((2.3,-1),(5.5,-1),(5.5,-6.9),(0,-11),(0,-18.4))+5.5;B.name(0,-23.3,'up to the\nroof terrace',r);B.box(1.75,4.9,-25.3,-20.6,HID);h=SEC((2.3,-1),(5.5,-1),(5.5,-6.9),(0,-11),(.5,-18),(1.7,-21));B.name(3.3,-22.95,'Loft, hidden',h,GOLD,True);B.name(-3.9,-19,'open down to the saloon',None,(110,120,120),sz=20);out['2']=dict(bar=a,saloon=t,deck=k,sidecar=c,balcony=b,walk=w_,roof=r)
# ------------------------------------------------ 3: rooms upstairs
y=1530;head(y,'3','Rooms upstairs, in the hull',('The whole main deck is one long hall with glass on both sides. You talk upstairs, off the walkway inside the hull, and the sidecar goes down through the hull floor at its end.',));oy=y+345;A=V(oxA,oy);B=V(oxB,oy);foot(y+118)
hull(A,-25.0);table(A);A.box(-1.9,1.9,-5.75,-5.4,MAPC,WALL,2)
for s in(-1,1):A.stairs(s*4.6,s*5.6,-11.4,-6.8)
well(A,0,-10.6);well(A,0,-20.6);dine(A,-22.6,-12.6);t=SEC((2.3,-1),(2.6,-5),(2.2,-12));A.name(0,-15.6,'Saloon, dining\non both sides',t,sz=23);A.box(-3.2,3.2,-31.0,-25.0,AIR,WALL,4);A.gap(-1.0,1.0,-25.3,-24.7);k=SEC((2.3,-1),(2.6,-5),(2.2,-20),(0,-25.5));A.name(0,-28,'Open deck',k)
B.poly(nose()+[(6.5,-5.0),(5.9,-6.2),(5.9,-12.4),(-5.9,-12.4),(-5.9,-6.2),(-6.5,-5.0)],(228,234,232),BLUE,4);B.name(0,-1,'open down to the map',None,(110,120,120),sz=23);B.box(-5.9,5.9,-15.4,-12.4,ROOM,WALL,4);B.gap(4.5,5.7,-12.6,-12.2,PASS);B.gap(-5.7,-4.5,-12.6,-12.2,PASS);s0=((2.3,-1),(2.6,-5),(5.1,-6.8),(5.1,-13));b=SEC(*s0)+.7;B.name(3.6,-13.9,'Balcony',b)
B.poly([(-1.7,-12.4),(-1.7,-10.1),(-1.0,-9.0),(1.0,-9.0),(1.7,-10.1),(1.7,-12.4)],LOCK,BLUE,5);g=b+SEC((5.1,-13),(0,-13.2),(0,-12));B.name(0,-10.85,'Glass\nbox',g,RED,True,20)
B.box(-1.5,1.5,-26.6,-15.4,PASS,WALL,3);B.gap(-1.2,1.2,-15.6,-15.2,PASS);B.box(1.5,5.8,-21.7,-15.4,LOCK);B.box(-5.8,-1.5,-21.7,-15.4,LOCK);B.gap(1.35,1.65,-17.6,-16.4);B.gap(-1.65,-1.35,-17.6,-16.4);a=b+SEC((5.1,-13),(0,-14.5),(0,-16.5),(1.5,-17));B.name(3.5,-19,'Bar',a,RED,True);B.name(-3.5,-19,'Bath',a,RED,True)
B.stairs(-1.4,1.4,-25.0,-22.2);r=b+SEC((5.1,-13),(0,-14.5),(0,-22.2))+5.5;B.name(3.3,-24.4,'up to the\nroof terrace',r);B.box(-4.9,-1.5,-26.4,-21.7,HID);h=b+SEC((5.1,-13),(0,-14.5),(-.5,-22),(-1.5,-22.6));B.name(-3.2,-24.1,'Loft, hidden',h,GOLD,True);B.poly([(1.6*math.cos(q),-28.4+1.8*math.sin(q)) for q in np.linspace(0,2*math.pi,41)],LOCK,WALL,4);c=b+SEC((5.1,-13),(0,-14.5),(0,-26.8));B.name(0,-28.4,'Sidecar',c,RED,True,21);w_=b+SEC((5.1,-13),(0,-14.5),(0,-16));B.name(0,-18.9,'Walkway',w_,sz=22);out['3']=dict(saloon=t,bar=a,sidecar=c,box=g,deck=k,roof=r)
y=2150;x=60
for f,t,c,w in((LOCK,'Can be locked; one sees who is inside and can knock',RED,780),(HID,'Hidden room; one can still knock',GOLD,560),(AIR,'Open air, or an opening in the floor',BLUE,590),(MAPC,'Live map',INK,220)):d.rectangle((x*Q,y*Q,(x+44)*Q,(y+32)*Q),fill=f,outline=WALL,width=2*Q);T(x+56,y+16,t,27,'sign',c,'lm');x+=w
d.line([(2290*Q,(y+16)*Q),((2290+5*S)*Q,(y+16)*Q)],fill=INK,width=5*Q);T(2290+5*S+14,y+16,'5 metres',27,'light',INK,'lm')
im=im.resize((W,H),1);os.makedirs('/mnt/project-files/airship/close-together',exist_ok=True);im.save('/mnt/project-files/airship/close-together/1-three-floor-plans.jpg',quality=92);im.save('/tmp/x/p.png');print({k:{a:round(b) for a,b in v.items()} for k,v in out.items()})
