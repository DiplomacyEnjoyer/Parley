# The sheets for plan 1, from the pictures plan_one.py made: plan (drawn here), cut (big_cut, big_cutb), flex and way (fin_*). python3 plan_one_sheets.py plan|cut|flex|way
import sys,os,math
_d=os.path.dirname(os.path.abspath(__file__));OUT='/mnt/project-files/airship/plan-one/';os.makedirs(OUT,exist_ok=True);R='/tmp/bld/out/'
t_=open(os.path.join(_d,'near_plans.py')).read();i=t_.index("T(60,30,'Three ways");KIT=t_[:i].replace('W,H=2620,2210;S=29.5','W,H=WH_;S=SC_')
def save(im,n):im.save(OUT+n,quality=92);im.save('/tmp/x/%s.png'%n.split('.')[0]);print(n,im.size)
K=sys.argv[1]
P0=(2.3,-1.);UP=[P0,(5.55,1.5)];CL=math.hypot(5.4,3.1)/2   # to the foot of the stair, and its climb
def up(*P):
    L=[(5.55,-4.1),*P];return sum(math.dist(a,b) for a,b in zip(UP,UP[1:]))/2+CL+sum(math.dist(a,b) for a,b in zip(L,L[1:]))/2
def flat(*P):L=[P0,*P];return sum(math.dist(a,b) for a,b in zip(L,L[1:]))/2
DR=(0,-6.6);LF=(0.6,-14.2);RIDE=(20.55-3.1)/1.7+2.7+2
TM=dict(under=flat((2.6,-5.2)),saloon=flat((2.6,-5),(2,-12)),bar=flat((2.6,-5),(1.7,-13),(.2,-19),(1.2,-20.3)),bath=flat((2.6,-5),(1.7,-13),(.2,-19),(-1.2,-20.3)),pig=flat((2.6,-5),(1.7,-13),(.2,-19),(.6,-25),(2.6,-26.6)),side=flat((2.6,-5),(1.7,-13),(.2,-19),(0,-26.3)),
 balc=up(),opera=up((2.4,-5.5),(0,-5.4),(0,-4.9)),walk=up(DR,(0,-8)),loft=up(DR,(-.4,-21.7)),top=up(DR,LF)+RIDE)
TM={k:round(v) for k,v in TM.items()}
if K=='plan':
    exec(KIT.replace('WH_','(2500,2410)').replace('SC_','53.'));print(TM)
    T(60,28,'Plan 1, balcony in the middle: the whole ship',58);T(60,100,'The bow is on the left. The number is the walk from the war table in seconds, at the walking pace of the villa.',28,'light')
    ox=90
    def title(y,t,s):T(60,y,t,38);T(60,y+46,s,27,'light')
    # ---- main deck
    title(165,'Main deck','Map room in the glass globe, then the saloon, with glass on both sides. Bar, bath, pigeon post and sidecar are right behind it.');A=V(ox,645);v=A
    OUTL=[(-6.5*math.cos(t),.4+6.2*math.sin(t)) for t in np.linspace(0,math.pi,41)]+[(6.5,-6.5),(5.6,-6.5)]+[(5.6*math.cos(t),-26.4-4.6*math.sin(t)) for t in np.linspace(0,math.pi,31)]+[(-5.6,-6.5),(-6.5,-6.5)];v.poly(OUTL,ROOM,BLUE,7)
    v.poly([(1.9,1.9),(-1.9,1.9),(-1.9,-1.9),(1.9,-1.9)],FURN,WALL,3);v.box(-1.5,1.5,-1.5,1.5,MAPC,None);v.name(0,0,'War table',None,(255,255,255),sz=27)
    for x,y in((-3.9,2.3),(0,4.6)):pass
    v.box(-6.3,6.3,-6.5,-4.15,(240,232,212),None)
    for y in(-4.15,-6.45):v.line([(-6.4,y),(6.4,y)],FURN,3);[v.disc(x,y,.09,WALL,None) for x in(-6.05,-2.15,2.15,6.05)]
    v.box(-1.2,1.2,-5.55,-5.25,MAPC,WALL,2)
    for s in(-1,1):v.stairs(s*5.05,s*6.35,-4.1,1.3);v.name(s*4.65,-1.4,'stair up',None,sz=22)
    v.name(3.9,-5.3,'under the\nbalcony',TM['under'],sz=22);v.name(-1.75,-5.3,'live map',None,sz=20);v.disc(0,-13.0,1.3,AIR,FURN,7);v.name(0,-13,'opening\nin the floor',None,BLUE,sz=18)
    for s in(-1,1):
        v.box(s*4.25,s*4.95,-17.4,-9.6,FURN,WALL,2);[v.disc(s*3.85,y,.24,FURN,WALL,2) for y in np.arange(-17.0,-9.8,1.2)];v.name(s*5.27,-13.5,'dining with a view',None,sz=18) if 0 else None
    v.name(0,-8.9,'Saloon, dining\non both sides',TM['saloon'],sz=24)
    v.box(1.2,5.6,-25.2,-18.4,LOCK);v.box(-5.6,-1.2,-23.8,-18.4,LOCK);v.gap(1.1,1.3,-20.9,-19.7);v.gap(-1.3,-1.1,-20.9,-19.7)
    v.box(2.95,3.5,-24.4,-20.9,FURN,WALL,2);v.name(4.6,-21.9,'Bar',TM['bar'],RED,True,26);v.disc(-3.95,-20.5,1.3,WATER,FURN,6)
    v.box(-4.75,-3.95,-23.2,-22.4,FURN,WALL,2);v.box(-2.9,-2.0,-23.55,-22.7,FURN,WALL,2);v.disc(-2.05,-18.95,.38,WATER,WALL,2)
    v.name(-1.95,-21.55,'Bath',TM['bath'],RED,True,23)
    v.disc(0,-28.1,1.72,LOCK,WALL,4);v.name(0,-28.1,'Sidecar',TM['side'],RED,True,23);v.box(2.5,4.6,-25.75,-25.3,FURN,WALL,2);v.name(3.5,-27.0,'Pigeon\npost',TM['pig'],sz=23)
    # ---- above
    title(1010,'One floor up','Up either stair to the balcony, through the door into the hull, along the walkway. The lift to the roof stands beside it.');v=V(ox,1480)
    v.poly(OUTL[:41]+[(6.5,-4.0),(-6.5,-4.0)],(228,234,232),BLUE,4);v.name(0,2.2,'open down to the map',None,(110,120,120),sz=24)
    BF=[(x,-3.95+1.15*math.sqrt(max(0,1-(x/4.6)**2))) for x in np.linspace(4.6,-4.6,31)];v.poly([(6.4,-6.5),(6.4,-4.1)]+BF+[(-6.4,-4.1),(-6.4,-6.5)],ROOM,WALL,4)
    for s in(-1,1):v.stairs(s*5.05,s*6.35,-4.1,1.3)
    g=[p for p in BF if abs(p[0])<=1.95];v.poly([(1.9,-4.95)]+g+[(-1.9,-4.95)],LOCK,BLUE,5);v.gap(-.5,.5,-5.05,-4.85,ROOM);v.name(0,-3.95,'Opera\nbox',TM['opera'],RED,True,22);v.name(4.0,-5.35,'Balcony',TM['balc'],sz=25);v.name(-4.0,-5.35,'Balcony',None,sz=25)
    v.box(-2.9,2.9,-26.0,-6.5,(232,216,178),(190,160,104),2);v.box(-2.3,1.2,-21.75,-6.5,PASS,WALL,3);v.gap(-.9,.7,-6.62,-6.38,PASS);v.name(-.5,-10.4,'Walkway in the hull',TM['walk'],sz=25);v.box(1.0,2.2,-14.9,-13.5,AIR,WALL,4);v.name(1.6,-14.2,'lift',None,sz=24)
    v.box(-2.4,2.4,-25.9,-21.75,HID);v.gap(-1.35,-.15,-21.85,-21.65,MAPC);v.name(.1,-24.0,'Loft, hidden\nbehind a painting',TM['loft'],GOLD,True,22)
    # ---- roof
    title(1850,'On top of the balloon','The lift comes up under a canvas hood.');v=V(ox+10*S,2160);v.ox=ox-2*S;OV=[(2.75*np.sign(math.cos(t))*abs(math.cos(t))**(2/2.3),-11.6+4.5*np.sign(math.sin(t))*abs(math.sin(t))**(2/2.3)) for t in np.linspace(0,2*math.pi,81)]
    d.rectangle((60*Q,1955*Q,(60+2380)*Q,2320*Q),fill=(222,208,176));v.poly(OV,(214,186,142),(120,72,40),9);v.line([p for p in OV if p[1]>-8.6],GOLD,16);v.name(0,-7.95,'wind\nharp',None,GOLD,sz=21);v.box(-.8,.5,-11.0,-9.9,MAPC,WALL,2);v.box(.9,2.2,-14.95,-13.45,AIR,WALL,4);v.name(1.55,-14.2,'lift',None,sz=24);v.name(-.75,-12.6,'Roof terrace',TM['top'],sz=25);v.box(-1.4,-.5,-15.1,-14.4,FURN,WALL,2)
    v.line([(-.95,-14.75),(-.3,-26)],FURN,3);v.poly([(1.3*math.cos(t)-.3,-27.7+1.75*math.sin(t)) for t in np.linspace(0,2*math.pi,41)],LOCK,WALL,4);v.name(-.3,-27.7,'Kite\nbasket',None,RED,False,23);v.name(1.0,-20.6,'flies out behind the terrace on its line',None,sz=22)
    y=2346;x=60
    for f,t,c,w in((LOCK,'Can be locked; one sees who is inside and can knock',RED,800),(HID,'Hidden room; one can still knock',GOLD,560),(AIR,'Lift, or an opening',BLUE,390),(MAPC,'Live map',INK,220)):d.rectangle((x*Q,y*Q,(x+44)*Q,(y+32)*Q),fill=f,outline=WALL,width=2*Q);T(x+56,y+16,t,26,'sign',c,'lm');x+=w
    d.line([(2110*Q,(y+16)*Q),((2110+5*S)*Q,(y+16)*Q)],fill=INK,width=5*Q);T(2110+5*S+12,y+16,'5 metres',26,'light',INK,'lm')
    save(im.resize((W,H),1),'2-plan-1-redrawn.jpg')
if K=='cut':
    exec(KIT.replace('WH_','(10,10)').replace('SC_','1'))
    a=Image.open(R+'big_cut.png').convert('RGBA');b=Image.open(R+'big_cutb.png').convert('RGBA');X=a.width;M=X/52
    bg=Image.new('RGBA',a.size,PAPER+(255,));A=bg.copy();A.alpha_composite(a);B=bg.copy();B.alpha_composite(b)
    cx0=int(.055*X);cy1=int(.68*X);HEAD=250;FOOT=520;W,H=X-cx0,HEAD+cy1+FOOT;im=Image.new('RGB',(W,H),PAPER);im.paste(A.crop((cx0,0,X,cy1)).convert('RGB'),(0,HEAD));d=ImageDraw.Draw(im)
    FF=lambda s,f='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%f,s);P=lambda y,z:(X/2+(-11-y)*M-cx0,a.height/2-(z-13.6)*M+HEAD)
    def dots(L,c,r=7,g=27):
        L=[P(*p) for p in L];s=0
        for p,q in zip(L,L[1:]):
            n=math.dist(p,q)
            while s<n:k=s/n;x,y=p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k;d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),fill=PAPER);d.ellipse((x-r,y-r,x+r,y+r),fill=c);s+=g
            s-=n
    def head(p,dx,dy,c):x,y=P(*p);k=26;d.polygon([(x+dx*k,y+dy*k),(x-dx*k*.5-dy*k*.8,y-dy*k*.5-dx*k*.8),(x-dx*k*.5+dy*k*.8,y-dy*k*.5+dx*k*.8)],fill=c,outline=PAPER)
    def num(y,z,t,c=RED,r=31):x,q=P(y,z);d.ellipse((x-r-4,q-r-4,x+r+4,q+r+4),fill=PAPER);d.ellipse((x-r,q-r,x+r,q+r),fill=c);d.text((x,q),t,font=FF(42),fill=PAPER,anchor='mm')
    def lab(y,z,t,c=INK,an='mm',s=40,lock=False):
        x,q=P(y,z);f=FF(s);bb=d.multiline_textbbox((x,q),t,font=f,anchor=an,align='center',spacing=2);d.rounded_rectangle((bb[0]-13,bb[1]-9,bb[2]+13,bb[3]+11),12,fill=PAPER);d.multiline_text((x,q),t,font=f,fill=c,anchor=an,align='center',spacing=2)
    d.text((50,34),'How you get around',font=FF(92),fill=INK);d.text((50,146),'The ship sawn open along its length, seen from the side. The bow is on the left. Follow the dots; the numbers are explained below.',font=FF(42,'light'),fill=INK)
    dots([(-.2,.45),(1.55,.45),(1.3,.6),(-4.1,3.55),(-13.3,3.55)],RED);dots([(-14.55,4.4),(-14.55,20.4)],RED);head((-14.55,19.9),0,-1,RED);dots([(-15.3,3.55),(-21.1,3.55)],GOLD);head((-21.3,3.55),1,0,GOLD)
    dots([(-3.0,.45),(-25.6,.45)],BLUE);head((-25.9,.45),1,0,BLUE);dots([(-28.1,-.5),(-28.1,-1.7)],BLUE);head((-28.1,-1.75),0,1,BLUE)
    num(1.0,2.35,'1');num(-5.6,6.1,'2');num(-10.3,6.1,'3');num(-15.6,9.3,'4');num(-22.9,6.3,'5',GOLD);num(-12.9,2.35,'6',BLUE);num(-28.1,3.55,'7',BLUE)
    lab(1.9,-1.75,'Map room');lab(-2.9,7.5,'Opera box on the balcony',RED);lab(-10.6,7.4,'Walkway in the hull');lab(-15.9,10.3,'Lift to the roof',RED);lab(-23.4,7.6,'Hidden loft',GOLD);lab(-12.6,-.75,'Saloon',BLUE);lab(-21.6,-.75,'Bar',BLUE);lab(-28.1,-2.55,'Sidecar, goes down on a cable',BLUE);lab(-12.3,24.3,'Roof terrace');lab(-5.9,24.3,'Wind harp');lab(-27.5,22.4,'Kite basket');lab(-26.2,-.75,'Pigeon post',BLUE,s=34)
    # the bath, on the other side of the passage
    bx0,by0=P(-18.1,3.3);c=B.crop((int(bx0+cx0),int(by0-HEAD),int(bx0+cx0+6.0*M),int(by0-HEAD+4.75*M))).convert('RGB');k=1.28;c=c.resize((int(c.width*k),int(c.height*k)),1);yy=HEAD+cy1+60;im.paste(c,(W-c.width-50,yy));d.rectangle((W-c.width-50,yy,W-50,yy+c.height),outline=INK,width=4);d.text((W-c.width-66,yy+8),'Opposite the bar,\nnearer to you:\nthe bath. Its tub\nhangs out below,\nso the water can\nbe let out.',font=FF(38),fill=INK,anchor='ra',align='right')
    L=[('1',RED,'A stair on each side of the map room, 17 steps.'),('2',RED,'The balcony, %d seconds from the war table. The opera box is its middle.'%TM['balc']),('3',RED,'The door behind it leads into the hull, on the same level: no more climbing.'),('4',RED,'The little lift with the curtain: a real ride of 10 seconds, or arrive at once.'),('5',GOLD,'At the end of the walkway a painting opens: the loft, %d seconds.'%TM['loft']),('6',BLUE,'Everything else is on one floor: under the balcony, saloon, bar and bath, %d seconds.'%TM['bar']),('7',BLUE,'The sidecar, %d seconds. Kite basket: step in at the terrace.'%TM['side'])]
    y=HEAD+cy1+45
    for n,c_,t in L:d.ellipse((50,y,102,y+52),fill=c_);d.text((76,y+26),n,font=FF(34),fill=PAPER,anchor='mm');d.text((124,y+26),t,font=FF(42),fill=INK,anchor='lm');y+=64
    save(im,'1-how-you-get-around.jpg')
def sheet(n,head,sub,L,rows):
    G=24;w2=(2400-G)//2;f=lambda s,k='sign':ImageFont.truetype('/tmp/bld/%s.ttf'%k,s);y=190;it=iter(L);OUTP=[]
    for r in rows:
        w=2400 if r==1 else w2;h=int(w*9/16)
        for i in range(r):t,q=next(it);OUTP.append((60+i*(w2+G),y,w,h,t,q))
        y+=h+92
    im=Image.new('RGB',(2520,y+10),PAPER);d=ImageDraw.Draw(im);d.text((60,28),head,font=f(66),fill=INK);d.text((60,112),sub,font=f(32,'light'),fill=INK)
    for x,y,w,h,t,q in OUTP:d.text((x,y+8),t,font=f(36),fill=INK);im.paste(Image.open(R+'fin_%s.png'%q).convert('RGB').resize((w,h),1),(x,y+60))
    save(im,n)
if K=='flex':exec(KIT.replace('WH_','(10,10)').replace('SC_','1'));sheet('3-a-place-to-be-seen-talking.jpg','A place to talk where everyone sees you','All three seen from the war table, and the first one also from inside.',[('1  Opera box: the middle of the balcony itself, with a curved glass front','opera'),('Inside the opera box, looking down on the map room','box'),('2  Glazed booth under the balcony, beside the passage','booth'),('3  A low step in the bow, behind a light glass screen','bow')],[1,2,1] if 0 else [2,2])
if K=='way':exec(KIT.replace('WH_','(10,10)').replace('SC_','1'));sheet('4-along-the-way.jpg','Along the way','Concept pictures of plan 1.',[('Walking under the balcony, from the map room','under'),('The saloon, dining on both sides','saloon'),('The walkway in the hull, with the lift to the roof','walk'),('The loft behind the painting at its end','loft'),('The roof terrace, laced into the balloon like a sail','topout')],[2,2,1])
