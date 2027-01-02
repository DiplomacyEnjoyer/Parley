# The sheets for the open airship: three shapes, the dining room and the floors. After open_ship.py and open_floors.py.
import os,math
from PIL import Image,ImageDraw,ImageFont
INK,PAPER,RED,GLASS,WOOD=(38,44,42),(236,229,212),(160,40,34),(206,222,222),(214,184,138);F=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
D='/mnt/project-files/airship/open-airship/';os.makedirs(D,exist_ok=True);O='/tmp/bld/out/'
I=lambda n,w,h:Image.open(O+n+'.png').convert('RGB').resize((w,h),1)
w,h=1060,596;R=[('The whole ship','whole'),('Closer, from the front','near'),('In the map room, looking back','back'),('The gallery, now in the open air','gallery')]
T=[('A','Cage under the nose',['Closest to today\'s ship. The gallery is a walk','round the outside of the cage.']),('B','Hanging birdcage',['Everything hangs on ropes, as in 1901. The gallery','is a deck on the roof, with sky on all sides.']),('C','Two cages and a bridge',['Like the first Zeppelin of 1900, with two cars. The','gallery is the open bridge between them.'])]
def cap(yA,yB,W,La,Lb,s=1.):
    P=[(W*s*math.cos(t),yB+Lb*s*math.sin(t)) for t in [math.pi*i/40 for i in range(41)]]+[(W*s*math.cos(t),yA+La*s*math.sin(t)) for t in [math.pi+math.pi*i/40 for i in range(41)]];return P
ph=440;m=Image.new('RGB',(3*w+80,190+4*(h+62)+ph+40),PAPER);d=ImageDraw.Draw(m)
for j,(k,t,S) in enumerate(T):
    x=20+j*(w+20);d.ellipse((x,22,x+70,92),fill=INK);d.text((x+35,57),k,font=F(46),fill=PAPER,anchor='mm');d.text((x+90,57),t,font=F(50),fill=INK,anchor='lm')
    for i,q in enumerate(S):d.text((x,104+i*36),q,font=F(31,'light'),fill=INK)
    for i,(a,v) in enumerate(R):
        y=184+i*(h+62);d.text((x,y+4),a,font=F(30,'light'),fill=INK);m.paste(I('open%s_%s'%(k,v),w,h),(x,y+48))
    # the plan, bow to the left
    U=19;oy=184+4*(h+62)+205;X=lambda p:(x+218-p[1]*U,oy-p[0]*U);pol=lambda P,f,wd=4,o=INK:(d.polygon([X(p) for p in P],fill=f),d.line([X(p) for p in P+P[:1]],fill=o,width=wd,joint='curve'))
    lab=lambda p,n,c=INK:(d.ellipse((X(p)[0]-19,X(p)[1]-19,X(p)[0]+19,X(p)[1]+19),fill=c),d.text(X(p),str(n),font=F(24),fill=PAPER,anchor='mm'))
    q=cap(-2.5,1.6,7.2,4.6,7.0)
    if k=='A':pol(cap(-2.5,1.6,7.2,4.6,7.0,1.36)[:41]+[(-9.79,-3.6),(9.79,-3.6)],WOOD,3);pol(cap(-33,-9.5,5.9,5,3.6),GLASS)
    if k=='B':pol(cap(-24,-9.5,5.6,4.6,3.4),WOOD)
    if k=='C':pol([(.85,-6.9),(.85,-12.2),(2.7,-13.4),(2.7,-20.2),(.85,-21.4),(.85,-26.6),(-.85,-26.6),(-.85,-21.4),(-2.7,-20.2),(-2.7,-13.4),(-.85,-12.2),(-.85,-6.9)],WOOD,3);pol(cap(-37,-32,6.4,6.4,6.4),GLASS)
    pol(q,GLASS);pol([(-2,-1.9),(2,-1.9),(2,1.9),(-2,1.9)],(150,110,70),2);d.line([X((-2.5,-5.9)),X((2.5,-5.9))],fill=(64,112,122),width=9)
    yd=dict(A=-16,B=-16,C=-34.5)[k];d.ellipse((*X((1.4,yd+1.4)),*X((-1.4,yd-1.4))),fill=(120,170,190),outline=INK,width=3);lab((4.2,1),1);lab(dict(A=(8.8,-1),B=(4.0,-21),C=(0,-16.8))[k],3,RED);lab(dict(A=(3.6,-16),B=(3.6,-14),C=(4.0,-34.5))[k],2)
d.text((20,m.height-52),'Plans, bow on the left:  1  map room    2  dining room, with the opening in its floor'+'    3  gallery in the open air (in B it lies on top of the dining room)',font=F(30,'light'),fill=INK)
m.save(D+'2-three-shapes.jpg',quality=88)
Image.open(O+'openB_inside.png').convert('RGB').save(D+'3-in-the-map-room.jpg',quality=91)
# the dining room
w,h=1500,844;m=Image.new('RGB',(w+40+1060+20,h+130),PAPER);d=ImageDraw.Draw(m);d.text((20,24),'Dining over the war, on both sides',font=F(52),fill=INK);m.paste(I('openC_dine',w,h),(20,105));m.paste(I('openC_well',1060,596),(w+40,105))
for i,q in enumerate(('The tables run along the glass on both sides.','In the middle, today\'s opening in the floor comes back:','you look straight down on the war.','This is shape C; it works the same way in A and B.')):d.text((w+40,105+596+24+i*48),q,font=F(36,'light'),fill=INK)
m.save(D+'4-dining-on-both-sides.jpg',quality=90)
# the floors
w,h=1240,698;L=[('bw','Black and white','Mauretania, 1907, grand entrance','India rubber tiles'),('beige','Light brown and beige','Titanic, 1912, Verandah Café','checkered tiles'),('dots','Cream with black medallions','Titanic, 1912, by the Grand Staircase','linoleum tiles'),('blue','Blue and white','Titanic, 1912, swimming pool','linoleum; the pattern is our guess'),('green','Green and cream','Olympic, 1911, mostly second-class areas','linoleum tiles')]
m=Image.new('RGB',(2*w+60,3*(h+122)+20),PAPER);d=ImageDraw.Draw(m)
for i,(f,t,s,q) in enumerate(L):
    x,y=20+i%2*(w+20),16+i//2*(h+122);d.text((x,y),'%d  %s'%(i+1,t),font=F(44),fill=INK);d.text((x,y+56),s+'; '+q,font=F(31,'light'),fill=INK);m.paste(I('fl_%s_inside'%f,w,h),(x,y+104))
for i,q in enumerate(('Floors real ships had','Four of the five were rubber or linoleum: soft,','quiet and much lighter than marble.','','The colors come from written sources.','Tile sizes and the marbling are ours.')):d.text((w+70,2*(h+122)+130+i*58),q,font=F(46 if not i else 37,'sign' if not i else 'light'),fill=INK)
m.save(D+'5-floors-from-real-ships.jpg',quality=89)
