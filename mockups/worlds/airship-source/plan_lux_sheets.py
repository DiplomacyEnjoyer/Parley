# Sheets for plan_lux.py: plan (drawn here), floors, sidebyside (from the pictures it made). python3 plan_lux_sheets.py plan|floors|sidebyside
import sys,os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
_d=os.path.dirname(os.path.abspath(__file__));OUT='/mnt/project-files/airship/plan-one-luxury/';os.makedirs(OUT,exist_ok=True);R='/tmp/bld/out/'
def save(im,n):im.save(OUT+n,quality=92);im.save('/tmp/x/%s.png'%n.split('.')[0]);print(n,im.size)
K=sys.argv[1]
if K=='plan':
    t_=open(os.path.join(_d,'near_plans.py')).read();i=t_.index("T(60,30,'Three ways");exec(t_[:i].replace('W,H=2620,2210;S=29.5','W,H=(2330,1990);S=53.'))
    P0=(2.3,-1.);A_=(5.55,1.55);CL=math.hypot(5.6,3.95);ln=lambda *L:sum(math.dist(a,b) for a,b in zip(L,L[1:]))
    flat=lambda *P:round(ln(P0,*P)/2);up=lambda *P:round((ln(P0,A_)+CL+ln((5.55,-4.1),*P))/2)
    LD=((1.0,-5.6),(0,-7.3),(-4.5,-8.6),(-4.5,-19.0));DN=((2.6,-5),(1.9,-13),(.2,-19))
    TM=dict(saloon=flat((2.6,-5),(2,-9.5)),dine=flat((0,-5),(-3.4,-10)),bar=flat(*DN,(1.2,-20.3)),bath=flat(*DN,(-1.2,-20.3)),pig=flat(*DN,(.6,-25),(2.6,-26.6)),side=flat(*DN,(0,-26.3)),balc=up(),gal=up((1.0,-5.6),(0,-7.3)),land=up(*LD),loft=up(*LD,(-.8,-21.6)),lift=up(*LD,(.7,-20.2)));TM['top']=round(TM['lift']+(20.55-3.95)/1.7+4.7);print(TM)
    T(60,28,'The whole ship in two floors',58);T(60,100,'The bow is on the left. The number is the walk from the war table in seconds, at the walking pace of the villa.',28,'light')
    ox=90
    def title(y,t,s):T(60,y,t,38);T(60,y+46,s,27,'light')
    title(165,'Main deck','Map room in the glass globe, then the saloon, two storeys high. Bar, bath, pigeon post and sidecar are right behind it.');v=V(ox,645)
    OUTL=[(-6.5*math.cos(t),.4+6.2*math.sin(t)) for t in np.linspace(0,math.pi,41)]+[(6.5,-6.5),(5.6,-6.5)]+[(5.6*math.cos(t),-26.4-4.6*math.sin(t)) for t in np.linspace(0,math.pi,31)]+[(-5.6,-6.5),(-6.5,-6.5)];v.poly(OUTL,ROOM,BLUE,7)
    v.poly([(1.9,1.9),(-1.9,1.9),(-1.9,-1.9),(1.9,-1.9)],FURN,WALL,3);v.box(-1.5,1.5,-1.5,1.5,MAPC,None);v.name(0,0,'War table',None,(255,255,255),sz=27)
    v.box(-6.3,6.3,-6.5,-4.15,(240,232,212),None)
    for y in(-4.15,-6.45):v.line([(-6.4,y),(6.4,y)],FURN,3);[v.disc(x,y,.09,WALL,None) for x in(-6.05,-2.15,2.15,6.05)]
    for s in(-1,1):v.stairs(s*5.05,s*6.35,-4.1,1.5);v.name(s*4.65,-1.4,'stair up',None,sz=22)
    v.name(0,-5.3,'under the\nbalcony',None,sz=22)
    for s in(-1,1):v.box(s*3.45,s*5.6,-18.4,-6.5,(240,232,212),None);v.line([(s*3.45,-8.1),(s*3.45,-18.4)],FURN,3);[v.disc(s*3.61,y,.11,WALL,None) for y in(-9.05,-12.1,-15.15,-18.2)]
    v.disc(0,-12.6,2.5,(226,202,160),FURN,4);v.name(0,-12.6,'Saloon',TM['saloon'],sz=28);v.name(0,-8.35,'open up to\nthe painted sky',None,(110,120,120),sz=21)
    v.box(-5.12,-4.32,-17.5,-8.6,FURN,WALL,2);[v.disc(-3.95,-17.5+8.9*(i+.5)/8,.24,FURN,WALL,2) for i in range(8)];v.name(-2.55,-15.9,'Dining over\nthe war',TM['dine'],sz=22)
    v.poly([(2.75,-8.9),(3.2,-10.3),(4.6,-10.3),(5.1,-9.2),(4.4,-8.8)],FURN,WALL,2);v.name(3.95,-9.6,'piano',None,(255,255,255),sz=20);v.disc(4.65,-11.75,.38,(40,60,110),WALL,2);v.disc(3.2,-12.35,.38,(40,60,110),WALL,2);v.name(5.2,-12.6,'armchairs',None,sz=20);v.disc(4.55,-14.35,.17,GOLD,WALL,2);v.name(5.05,-14.9,'telescope',None,sz=20);v.box(3.6,4.9,-18.2,-17.5,FURN,WALL,2);v.name(5.2,-17.7,'wireless',None,sz=20)
    v.box(-2.0,2.0,-18.4,-18.1,MAPC,WALL,2);v.name(0,-16.9,'live map as\na tapestry',None,sz=20)
    v.box(1.2,5.6,-25.2,-18.4,LOCK);v.box(-5.6,-1.2,-25.2,-18.4,LOCK);v.gap(1.1,1.3,-20.9,-19.7);v.gap(-1.3,-1.1,-20.9,-19.7);v.box(2.95,3.5,-24.4,-20.9,FURN,WALL,2);v.name(4.6,-21.9,'Bar',TM['bar'],RED,True,26);v.name(-3.4,-21.9,'Bath, as large\nas the bar',TM['bath'],RED,True,24)
    v.disc(0,-28.1,1.72,LOCK,WALL,4);v.name(0,-28.1,'Sidecar',TM['side'],RED,True,23);v.box(2.5,4.6,-25.75,-25.3,FURN,WALL,2);v.name(3.5,-27.0,'Pigeon\npost',TM['pig'],sz=23)
    title(1010,'Upstairs','Up either stair to the balcony, and from there straight on to the balconies round the saloon.');v=V(ox,1480)
    v.poly(OUTL[:41]+[(6.5,-4.0),(-6.5,-4.0)],(228,234,232),BLUE,4);v.name(0,1.5,'open down to the map',None,(110,120,120),sz=24)
    BF=[(x,-3.95+1.15*math.sqrt(max(0,1-(x/4.6)**2))) for x in np.linspace(4.6,-4.6,31)];v.poly([(6.4,-6.5),(6.4,-4.1)]+BF+[(-6.4,-4.1),(-6.4,-6.5)],ROOM,WALL,4)
    for s in(-1,1):v.stairs(s*5.05,s*6.35,-4.1,1.5)
    v.name(0,-4.6,'Balcony',TM['balc'],sz=25);v.box(-5.6,5.6,-18.4,-6.5,ROOM,WALL,4);v.poly([(3.45,-18.4),(3.45,-9.0),(2.6,-8.2),(0,-8.45),(-2.6,-8.2),(-3.45,-9.0),(-3.45,-18.4)],(228,234,232),WALL,4);v.gap(-1.15,1.15,-6.65,-6.35);v.name(0,-13,'open down to the saloon',None,(110,120,120),sz=24)
    for s in(-1,1):v.name(s*4.55,-12.8,'Saloon balcony',TM['gal'] if s>0 else None,sz=23);[v.box(s*5.45,s*5.6,y-.5,y+.5,GOLD,None) for y in(-7.75,-10.55,-13.6,-16.7)[0 if s<0 else 1:]];v.name(s*4.55,-16.9,"rulers' portraits",None,sz=19)
    v.box(-2.0,2.0,-18.4,-18.1,MAPC,WALL,2);v.name(0,-17.0,'tapestry',None,sz=20)
    v.box(-5.6,5.6,-21.7,-18.4,PASS,WALL,3);[v.gap(s*4.1,s*5.1,-18.52,-18.28) for s in(-1,1)];v.box(.9,2.2,-20.95,-19.45,AIR,WALL,4);v.name(1.55,-20.2,'lift',None,sz=22);v.name(-2.3,-19.7,'Landing',TM['land'],sz=25)
    v.box(-2.4,2.4,-25.9,-21.7,HID);v.gap(-1.35,-.15,-21.8,-21.6,GOLD);v.name(.1,-24.0,'Loft, hidden\nbehind a painting',TM['loft'],GOLD,True,22)
    for s,t in((-1,"Rulers' cabins"),(1,'Kitchen')):v.box(s*2.4,s*5.6,-25.9,-21.7,(206,200,190),WALL,2);v.name(s*4.0,-23.8,t+'\nalways closed',None,(110,104,96),sz=21)
    v.name(0,-28.6,'The lift goes up to the\nroof terrace, %d seconds\nwith the ride'%TM['top'],None,sz=23)
    y=1925;x=60
    for f,t,c,w in((LOCK,'Can be locked; one sees who is inside and can knock',RED,800),(HID,'Hidden room; one can still knock',GOLD,560),(AIR,'Lift',BLUE,160),(MAPC,'Live map',INK,220)):d.rectangle((x*Q,y*Q,(x+44)*Q,(y+32)*Q),fill=f,outline=WALL,width=2*Q);T(x+56,y+16,t,26,'sign',c,'lm');x+=w
    save(im.resize((W,H),1),'6-plan-two-floors.jpg')
PAPER,INK=(236,229,212),(34,38,40);FF=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s)
if K=='floors':
    w,h=1400,round(1400*Image.open(R+'fin1_flr.png').height/1600);im=Image.new('RGB',(2*w+150,150+2*(h+130)),PAPER);d=ImageDraw.Draw(im);d.text((50,34),'Four floors for the saloon',font=FF(70),fill=INK)
    for i,(f,t) in enumerate(((1,'1  Inlaid wood with a compass star'),(2,'2  Wooden checkers, maple and mahogany'),(3,"3  The Iron Wheel's checkers in a mahogany frame"),(4,'4  Dark walnut with brass rays'))):x,y=50+i%2*(w+50),150+i//2*(h+130);d.text((x,y+4),t,font=FF(46),fill=INK);im.paste(Image.open(R+'fin%d_flr.png'%f).convert('RGB').resize((w,h),1),(x,y+74))
    save(im,'4-four-floors.jpg')
if K=='sidebyside':
    o=Image.open('/mnt/project-files/airship/liner-whole-ship/3-every-place-on-the-new-airship.jpg').convert('RGB');k=o.width/2000;C=[((508,100,995,373),'fin1_saloon','Saloon'),((1006,100,1491,373),'fin1_gal','Balcony'),((11,749,497,1021),'fin1_dine','Dining')]
    w,h=1300,731;im=Image.new('RGB',(2*w+150,170+3*(h+40)),PAPER);d=ImageDraw.Draw(im);d.text((50,30),'The one you found',font=FF(64),fill=INK);d.text((100+w,30),'Now, on the picked layout',font=FF(64),fill=INK)
    for i,(b,n,t) in enumerate(C):y=140+i*(h+40);im.paste(o.crop([int(q*k) for q in b]).resize((w,h),1),(50,y));im.paste(Image.open(R+n+'.png').convert('RGB').resize((w,h),1),(100+w,y))
    save(im,'5-next-to-the-one-you-found.jpg')
