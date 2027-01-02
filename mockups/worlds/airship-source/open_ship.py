# The open airship: round cages of thin metal first, air all round, under a rough hull as in 1901. Three ways to do it. Concept pictures only.
#   SHAPE=A|B|C VIEW=whole,near,inside,gallery SPP=6 SIZE=800 python3 open_ship.py view -> /tmp/bld/out/open<shape>_<view>.png
# A: a cage under the nose and a cabin close to the hull (rigid, cotton over a polygon frame like LZ 1 of 1900). B: a cage hanging under a netted balloon, its roof an open deck (like Santos-Dumont's ships of 1901).
# C: two cages with an open bridge between them (LZ 1 had two gondolas and a walkway). Kit, board and land come from ship.py and liner.py.
import os,json,math
HERE=os.path.dirname(os.path.abspath(__file__));_A=HERE;SH=os.environ.get('SHAPE','A');FLOOR=os.environ.get('FLOOR','beige');os.environ.setdefault('PRE','open'+SH)
RD=lambda f:open(os.path.join(_A,f)).read();_S0=RD('ship.py');_L0=RD('liner.py');_LI=RD('liner_light.py');_M0=RD('liner_mood.py');__file__=os.path.join(_A,'ship.py')
def cut(t,a,b):i=t.index(a);return t[i:t.index(b,i+1)]
exec(compile(_S0[:_S0.index('# ================================================================ sizes')],'kit','exec'));HERE=_A
part('all');exec(cut(_L0,'def girder(','def normals('));_w=cut(_S0,'def wartable():','if IT:');exec(_w[:_w.index('    for x,y,a in((-1.0,-1.80,0)')]);exec(cut(_M0,'def recolor(','mat(\'mahog\''));exec(cut(_M0,"def glow(","def refit"));exec(cut(_M0,'def bigmap(','def plants_map'));exec(cut(_M0,'def picture(','CX=8.12'));exec(cut(_LI,'_txt=','recolor(\'alu\''))

mat('mahog',(.17,.066,.026),.30);mat('mahog2',(.26,.105,.040),.26);mat('card',(.88,.82,.68),.6);mat('navy',(.022,.045,.13),.5);mat('dimglow',(1,.62,.28),.5,5.);mat('silkp',(.80,.70,.50),.5);metal('gilt',(.80,.52,.18),.30);metal('brass2',(.72,.46,.17),.24);mat('canv',(.84,.78,.64),.9);mat('rope',(.42,.31,.17),.9);mat('bamb',(.62,.42,.18),.5)
recolor('wicker',(.50,.31,.13),.7);recolor('alu',(.66,.65,.62),.36,.8)
mat('seam',(.47,.36,.21),.9);two_sided('cott',(.60,.45,.26),(1,.78,.48),.10);two_sided('cott2',(.50,.365,.20),(1,.76,.45),.10)
# ---------------------------------------------------------------- hulls
def skin(R,L,yc,zc,prof,n,flat):
    global hr,HMX
    hs=spl([(r*R,z*L) for r,z in prof],5);HMX=Tr(0,yc,zc)@Rx(90);h=new('hull',[tuple(HMX@Vector((r*cos(2*pi*i/n),r*sin(2*pi*i/n),z))) for r,z in hs for i in range(n)],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(hs)-1) for i in range(n)]);reg(h,'cott',smooth=not flat)
    h.data.materials.append(MATS['cott2']);rr=np.random.default_rng(3)
    bad={(int(a),int(b)) for a,b in zip(rr.integers(0,n,60),rr.integers(0,12,60))}
    for k,f in enumerate(h.data.polygons):
        if (k%n if flat else (k%n)//2,int((k//n)/len(hs)*12)) in bad:f.material_index=1   # lengths from another bolt of cloth
    hr=lambda y:float(np.interp(yc-y,[q[1] for q in hs],[q[0] for q in hs]));return hs
def on(y,a,d=.03):r=hr(y)+d;return Vector((r*sin(a),y,ZH-r*cos(a)))   # a point on the skin; a=0 is the keel line
LZ=[(0,-.5),(.24,-.492),(.52,-.47),(.78,-.435),(.94,-.395),(1,-.35),(1,0),(1,.35),(.94,.395),(.78,.435),(.52,.47),(.24,.492),(0,.5)]
def rigid(R,L,yn,zb):  # cotton over a frame of 24 sides; yn: its nose, zb: height of its belly
    global ZH;ZH=zb+R;yc=yn-L/2;skin(R,L,yc,ZH,LZ,24,True)
    for i in range(24):a=2*pi*i/24;tube([on(y,a) for y in np.linspace(yn-1,yn-L+1,46)],.055,'seam',3)
    for y in np.arange(yn-6,yn-L+4,-8.):
        q=[2*pi*i/24 for i in range(25)];tube([on(y,a) for a in q],.085,'seam',4)
    # small canvas rudders in box frames, before and behind, and four little propellers on brackets
    for y,s in((yn-15,.8),(yn-L+11,1.5)):
        for sg in(-1,1):
            p=on(y,sg*.62 if y>yc else sg*1.35);M=Matrix.Translation(p+Vector((sg*.9,0,-1.3*s)))
            for k in(0,.55):B_(M,k*sg-.02,k*sg+.02,-1.2*s,1.2*s,-1.3*s,1.0*s,'canv',bev=0)
            for yy in(-1.2*s,1.2*s):
                for zz in(-1.3*s,1.0*s):put(tube([(0,yy,zz),(.55*sg,yy,zz)],.03,'bamb',5),M);tube([M@Vector((0,yy,zz)),on(y+yy,sg*(.55 if y>yc else 1.25))],.03,'alu',4)
    for y in(yn-52,yn-118):
        for sg in(-1,1):
            p=on(y,sg*1.28,2.0);prop_(Matrix.Translation(p)@Rx(90),1.9)
            for a in(1.0,1.5):
                for d in(-1.2,1.2):tube([p,on(y+d,sg*a)],.06,'alu',5)
            tube([p,(sg*2.2,y-.4,zb-2.2)],.05,'alu',5)
    # the keel: an open lattice beam under the belly, with the weight that slides along it
    K0,K1=yn-26,yn-L+34
    return K0,K1
exec(cut(RD('../hotel-source/airships.py'),'def prop(','def deck('));prop_=prop
def keelbeam(y0,y1,z,w=1.5,d=1.5,hang=True):
    n=max(1,round((y0-y1)/9));Y=np.linspace(y0,y1,n+1)
    for a,b in zip(Y,Y[1:]):girder((0,a,z),(0,b,z),(0,0,d),w,12,.035)
    if hang:
        for y in Y:
            for s in(-1,1):tube([(s*w/2,y,z),on(y,s*.30)],.03,'alu',4)
# ---------------------------------------------------------------- cages: a profile led round a stadium (a middle line from yA to yB, half breadth W, ends La and Lb long)
def stations(yA,yB,W,La,Lb,st=1.12):
    q=[];n=max(6,round(pi*(W+Lb)/2/st))
    for t in np.linspace(0,pi,n+1):q.append((cos(t),yB,Lb*sin(t)))                       # round the bow, starboard to port
    m=max(1,round((yB-yA)/st))
    for i in range(1,m):q.append((-1.,yB+(yA-yB)*i/m,0.))
    n=max(6,round(pi*(W+La)/2/st))
    for t in np.linspace(pi,2*pi,n+1):q.append((cos(t),yA,La*sin(t)))
    for i in range(1,m):q.append((1.,yA+(yB-yA)*i/m,0.))
    return [(a*W,y,l) for a,y,l in q]
SP=lambda p,s,z:Vector((p[0]*s,p[1]+p[2]*s,z))
BULB=[(.86,-.80),(.97,-.1),(1.07,1.1),(1.12,2.3),(1.10,3.6),(1.0,4.9),(.80,6.05),(.52,6.85),(.22,7.2)]
def cage(Q,prof,r=.036,gap=lambda p,z:False,hoops=None,top=True,m='alu'):
    pr=spl([(a,b+8) for a,b in prof],3);pr=[(a,b-8) for a,b in pr];n=len(Q)
    for p in Q:
        run=[]
        for s,z in pr+[None]*0:
            v=SP(p,s,z)
            if gap(v,z):
                if len(run)>1:tube(run,r,m,6)
                run=[];continue
            run.append(v)
        if len(run)>1:tube(run,r,m,6)
    for s,z in(hoops or prof):
        run=[]
        for p in Q+Q[:1]:
            v=SP(p,s,z)
            if gap(v,z):
                if len(run)>1:tube(run,r*.8,m,5)
                run=[];continue
            run.append(v)
        if len(run)>1:tube(run,r*.8 if z not in(prof[-1][1],) else r*1.7,m,5)
def ring_s(Q,s):return [tuple(SP(p,s,0))[:2] for p in Q]
def bowl_(Q,rows,m='canv'):  # a cloth skin from rows of (scale, height)
    n=len(Q);V=[tuple(SP(p,s,z)) for s,z in rows for p in Q];return reg(new('skin',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]),m)
def deckfloor(Q,s,img,z=0.,und=True,size=None):
    P=ring_s(Q,s)
    a=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)));P=P if a>0 else P[::-1];slab(P,z-.12,z-.005,'ash',0)
    o=new('floorpic',[(x,y,z) for x,y in P],[tuple(range(len(P)))]);u=o.data.uv_layers.new(name='u');k=size or 16.
    for l in o.data.loops:x,y=P[l.vertex_index];u.data[l.index].uv=(x/k+.5,(y+FY)/k+.5)
    o.data.materials.append(MATS[img]);OBJ.append(o);return o
def railq(Q,s,z,gap=lambda v:False,h=1.0,m='mahog2'):
    run=[]
    for p in Q+Q[:1]+[None]:
        v=SP(p,s,z) if p else None
        if v is None or gap(v):
            if len(run)>1:rail(run,h,m=m,post='gilt',cords=2,r=.03)
            run=[]
        else:run.append(v)
FY=0.
def saloon(Q,doorgap=True):
    deckfloor(Q,.95,'floor_');bowl_(Q,[(.965,-.02),(.95,-.35),(.80,-.85),(.45,-1.15),(.05,-1.25)],'canv');railq(Q,.955,0,lambda v:v.y<-6.2 and abs(v.x)<3.6)
    wartable()
    # the map stands free at the back, so the view goes past it on both sides
    y=-5.9;B_(I4,-2.55,2.55,y-.05,y+.0,0,4.45,'mahog2',bev=.02);B_(I4,-2.45,2.45,y-.0,y+.04,.1,4.35,'silkp',bev=0);bigmap(Tr(0,y+.08,.72)@Rz(180),3.75);tube([(-2.55,y,4.5),(2.55,y,4.5)],.05,'gilt',6);B_(I4,-2.45,2.45,y-.09,y-.05,.1,4.35,'silkp',bev=0);bigmap(Tr(0,y-.15,.72),3.75)
    for x in(-2.55,2.55):tube([(x,y-.02,0),(x,y-.02,4.5)],.05,'gilt',6)
    clock_(Tr(0,.1,4.55),k=.92);[tube([(x,.1,5.0),(x*.8,.1,7.15)],.012,'gilt',5) for x in(-.7,.7)]
    for p in Q[::4]:
        v=SP(p,.99,3.15)
        if v.y>-4.5:L_(Matrix.Translation(v),[(.05,-.08),(.10,-.02),(.115,.06),(.08,.17),(.05,.20)],'dimglow',16)
    for x,y,a in((5.6,-3.4,-70),(-5.6,-3.4,70),(5.9,2.2,-95),(-5.9,2.2,95)):armch(Tr(x,y,0)@Rz(a+180),'wicker') if 0 else None
    for s in(-1,1):tubw(s*5.3,-3.9,.34,.48);palm(s*5.3,-3.9,1.9,13,1.1,int(44+s),.35)
picture('floor_','/tmp/bld/of_%s.png'%FLOOR,.30)
def stairs(a,b,w=.9):  # light steps between two cords
    a,b=Vector(a),Vector(b);d=(b-a);n=max(3,round(abs(d.z)/.2));h=Vector((d.x,d.y,0)).normalized();s=Vector((-h.y,h.x,0))*w/2
    for k in(-1,1):girder(a+s*k,b+s*k,(0,0,-.14),.10,n,.013);rail([a+s*k,b+s*k],.95,m='mahog2',post='gilt')
    for i in range(1,n):p=a.lerp(b,i/n);B_(Matrix.Translation(p)@Rz(math.degrees(math.atan2(h.y,h.x))),-.14,.14,-w/2+.03,w/2-.03,-.03,0,'ash',bev=0)
def diner(Q,x,y0,y1,z=0):  # a long curved table along the glass on either side, chairs facing out
    for s in(-1,1):
        n=6
        B_(I4,min(s*x,s*(x+.72)),max(s*x,s*(x+.72)),y0,y1,z+.74,z+.79,'mahog2',bev=.02);[girder((s*(x+.36),y,z),(s*(x+.36),y,z+.74),(-s*.2,0,0),.3,4,.014) for y in(y0+.4,(y0+y1)/2,y1-.4)]
        for i in range(n):
            y=y0+(y1-y0)*(i+.5)/n;chairb(At(s*(x-.42),y,z,90 if s<0 else -90),'wicker','wicker');L_(Tr(s*(x+.25),y,z+.79),[(.12,0),(.13,.012),(0,.012)],'china',18)
        for i in range(1,n,2):
            y=y0+(y1-y0)*i/n;L_(Tr(s*(x+.45),y,z+.79),[(.05,0),(.02,.02),(.014,.22),(0,.22)],'brass2',10);L_(Tr(s*(x+.45),y,z+1.0),[(.13,0),(.07,.13)],'dimglow',14)
# ---------------------------------------------------------------- the three ships
BEL=[(.97,-.05),(.95,-.35),(.80,-.85),(.45,-1.15),(.05,-1.25)]
if SH=='A':
    K0,K1=rigid(11.5,176.,6.,4.5)
    Q=stations(-2.5,1.6,7.2,4.6,7.0);saloon(Q);cage(Q,BULB,gap=lambda v,z:v.y<-6.3 and abs(v.x)<4.3 and z<3.7)
    # behind it a long cabin with the same bulging sides, joined to the belly by cloth
    LOW=[(.86,-.80),(.97,-.1),(1.06,1.0),(1.09,1.9),(1.04,2.9),(.92,3.6)];Q2=stations(-33.,-9.5,5.9,5.0,3.6);cage(Q2,LOW,gap=lambda v,z:v.y>-8.2 and abs(v.x)<4.6)
    bowl_(Q2,BEL[:4]);deckfloor(Q2,.95,'floor_');n=len(Q2);V=[]
    for f in np.linspace(0,1,6):
        for p in Q2:a=SP(p,.92,3.6);b=SP(p,.62,0);b.z=ZH-sqrt_(max(1,hr(b.y)**2-b.x**2))+.1;V.append(tuple(a.lerp(b,f**1.2)))
    reg(new('fair',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(5) for i in range(n)]),'cott');railq(Q2,.955,0,lambda v:v.y>-8.4)
    keelbeam(K0-20,K1,2.6,1.6,1.3)
    diner(Q2,4.55,-20.5,-11.5)
    # the gallery: a promenade in the open air round the outside of the cage
    GA=[p for p in Q if p[2]>=-.1 or p[1]>-2.4];a=[SP(p,1.16,-.05) for p in Q];b=[SP(p,1.36,-.05) for p in Q];ok=[v.y>-3.6 for v in a];n=len(Q)
    F=[i for i in range(n) if ok[i] and ok[(i+1)%n]];V=[tuple(v) for v in a+b]
    reg(new('walk',V,[(i,n+i,n+(i+1)%n,(i+1)%n) for i in F]),'ash',smooth=False);reg(new('walk2',[(x,y,z-.06) for x,y,z in V],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in F]),'ash',smooth=False);railq(Q,1.355,-.05,lambda v:v.y<-3.7)
    for i in range(0,n,2):
        if ok[i] and not(b[i].x<-8 and b[i].y<2.5):tube([b[i],SP(Q[i],1.0,-.75)],.035,'alu',5);tube([b[i]+Vector((0,0,1)),SP(Q[i],1.10,3.6)],.014,'rope',4)
    for s in(-1,1):
        for y,z in((1.5,6.9),):tube([(s*2.0,y,z),on(y-3,s*.35)],.04,'alu',5)
if SH=='B':
    SD=[(0,-.5),(.20,-.485),(.50,-.43),(.78,-.33),(.95,-.19),(1,-.05),(.99,.08),(.90,.22),(.72,.34),(.46,.43),(.20,.485),(0,.5)]
    ZH=25.5;yc=-16.;LB=112.;skin(11.5,LB,yc,ZH,SD,40,False);y0,y1=yc+LB/2,yc-LB/2
    for i in range(20):a=2*pi*i/20;tube([on(y,a) for y in np.linspace(y0-.6,y1+.6,40)],.03,'seam',3)
    for k in range(-4,27):  # the net of rope over its back
        for sg in(-1,1):
            P_=[]
            for t in np.linspace(0,1,22):
                y=y0-8-k*4.0-sg*18*(t-.5);a=(1.75+2.78*t)
                if y1+6<y<y0-6:P_.append(on(y,a,.05))
            len(P_)>2 and tube(P_,.035,'rope',3)
    for s in(1.75,4.53):tube([on(y,s,.08) for y in np.linspace(y0-6,y1+6,40)],.07,'bamb',5)
    Q=stations(-2.5,1.6,7.2,4.6,7.0);saloon(Q);cage(Q,BULB,gap=lambda v,z:v.y<-6.3 and abs(v.x)<4.3 and z<3.55)
    LOW=[(.86,-.80),(.97,-.1),(1.06,1.0),(1.09,1.9),(1.05,2.8),(.97,3.45)];Q2=stations(-24.,-9.5,5.6,4.6,3.4);cage(Q2,LOW,gap=lambda v,z:v.y>-8.2 and abs(v.x)<4.6);bowl_(Q2,BEL[:4]);deckfloor(Q2,.95,'floor_');railq(Q2,.955,0,lambda v:v.y>-8.4);diner(Q2,4.25,-20.5,-11.5)
    # its roof is the gallery: an open deck under the sky, with the balloon high above
    P_=ring_s(Q2,.99);P_=P_ if sum(P_[i][0]*P_[(i+1)%len(P_)][1]-P_[(i+1)%len(P_)][0]*P_[i][1] for i in range(len(P_)))>0 else P_[::-1];slab(P_,3.40,3.56,'ash',0);railq(Q2,.985,3.56)
    [girder((-5.4,y,3.22),(5.4,y,3.22),(0,0,.18),.2) for y in np.arange(-25,-8,3.)]
    for x,y,a in((-3.9,-12,70),(-3.9,-14.2,80),(3.9,-17,-80),(3.9,-19.4,-70)):armch(x,y,a,'wicker',3.56)
    for x,y in((4.3,-11.0),(-4.3,-17.2),(4.3,-22.6),(-4.0,-23.0)):
        L_(Tr(x,y,3.56),[(.24,0),(.33,.3),(.35,.48),(.30,.48),(0,.44)],'wicker',20);palm(x,y,1.7,12,1.0,int(50+y),3.9)
    stairs((0,-25.2,0),(0,-20.4,3.5)) if 0 else None
    # a long light boom carries motor, screw and rudder, and spreads the ropes
    zb=9.6;Y0,Y1=17.,-50.
    for a in np.arange(Y0,Y1+.1,-6.7):b=a-6.7;girder((-.0,a,zb),(-.0,b,zb),(0,0,1.25),1.3,9,.034)
    for y in np.linspace(Y0,Y1,19):
        for s in(1.75,4.53):
            sg=1 if s<3 else -1;m=Vector((sg*4.2,y,16.5));tube([(sg*.65,y,zb),m],.022,'rope',4)
            for d in(-1.9,0,1.9):tube([m,on(max(y1+7,min(y0-7,yc+(y-(-16.5))*1.32+d)),s,.08)],.016,'rope',3)
    for y in(4.5,0,-4):
        for s in(-1,1):tube([SP((7.2*s*.5,y,0),.6,7.0) if 0 else (s*1.6,min(y,3),7.15),(s*.65,y+1,zb)],.022,'rope',4)
    for y in np.arange(-10,-27,-4.):
        for s in(-1,1):tube([(s*5.3,y,3.5),(s*.65,y,zb)],.022,'rope',4)
    prop_(Tr(0,Y1-1,zb+.5)@Rx(90),3.0);B_(Tr(0,-44,zb-.2),-.5,.5,-1.4,1.4,-.6,.2,'mahog',bev=.05);tube([(0,-45,zb+.5),(0,Y1-1,zb+.5)],.05,'brass2',6)
    M=Tr(0,y1+1.5,ZH-3.5);B_(M,-.03,.03,-5.5,0,-3.6,2.4,'canv',bev=0);[tube([M@Vector(p),M@Vector(q)],.06,'bamb',5) for p,q in(((0,0,-3.6),(0,0,2.4)),((0,-5.5,-3.6),(0,-5.5,2.4)),((0,0,-3.6),(0,-5.5,-3.6)),((0,0,2.4),(0,-5.5,2.4)),((0,0,-.6),(0,-5.5,-.6)))];[tube([M@Vector((0,-2.5,-3.6)),(s*.6,Y1+2,zb)],.02,'rope',4) for s in(-1,1)]
if SH=='C':
    K0,K1=rigid(11.5,176.,16.,10.2);keelbeam(K0+14,K1,8.4,1.6,1.4)
    Q=stations(-2.5,1.6,7.2,4.6,7.0);saloon(Q);cage(Q,BULB,gap=lambda v,z:v.y<-6.3 and abs(v.x)<1.4 and z<3.2)
    FY=34.;Q2=stations(-37.,-32.,6.4,6.4,6.4);B2=[(a,b*.90 if b>0 else b) for a,b in BULB];cage(Q2,B2,gap=lambda v,z:v.y>-26.3 and abs(v.x)<1.4 and z<3.0);bowl_(Q2,BEL[:4]);deckfloor(Q2,.95,'floor_');railq(Q2,.955,0,lambda v:v.y>-27.4 and abs(v.x)<1.5);diner(Q2,4.75,-38.5,-30.5)
    # the bridge between them: the gallery, all in the open, with a wide place in the middle
    wd=lambda y:.85+1.9*max(0,min(1,(4.6-abs(y+16.8))/1.2)) if abs(y+16.8)<4.6 else .85
    Y=[-6.9,-9,-11.0,-12.2,-13.4,-15,-16.8,-18.6,-20.2,-21.4,-22.6,-24.6,-26.6];L_s=[(-wd(y),y) for y in Y];P_=L_s+[(-x,y) for x,y in L_s[::-1]];slab(P_,-.14,0,'ash',0)
    for s in(-1,1):rail([(s*(wd(y)-.06),y,0) for y in Y],1.0,m='mahog2',post='gilt');girder((s*.8,-6.9,-.15),(s*.8,-26.6,-.15),(0,0,-.6),.4,40,.02)
    for y in(-9,-12.2,-21.4,-24.6):
        for s in(-1,1):tube([(s*wd(y),y,0),(s*.8,y,8.4)],.022,'rope',4)
    for x,y,a in((-2.0,-15.2,75),(-2.0,-17.6,100),(2.0,-18.6,-75)):armch(x,y,a,'wicker')
    for x,y in((2.2,-13.9),(-2.2,-19.9)):tubw(x,y,.32,.46);palm(x,y,1.7,12,1.0,int(50+y),.35)
    for y,z in((1.5,7.1),(-3.5,7.0),(-32,6.4),(-37,6.4)):
        for s in(-1,1):tube([(s*1.4,y,z),(s*.8,y,8.4)],.04,'alu',5)
# ---------------------------------------------------------------- people, land, sky
i=_L0.index("_c=json.load(open('/tmp/bld/cast.json'))");exec(compile(_L0[i:_L0.index("who('england:point'",i)],'cast','exec'))
for q in (('germany:folded',-2.6,1.0,0,(0,.2)),('austria:point',2.75,-.6,0,(0,0)),('turkey:lapel',-1.1,2.45,0,(0,0)),('italy:welcome',1.1,2.5,0,(0,0))):who(*q)
if SH=='A':who('england:point',-8.05,6.2,-.05,(-40,30));who('russia:stand',-8.62,4.5,-.05,(-9,8));who('france:welcome',3.6,-14.5,0,(4,-20)) if 0 else None
if SH=='B':who('england:stand',-1.0,-12.5,3.56,(1,-14));who('russia:lapel',.9,-13.6,3.56,(-1,-12.5));who('france:relax' if 'france:relax' in _c else 'france:welcome',-4.3,-19.8,3.56,(-30,-15))
if SH=='C':who('england:stand',-.9,-14.6,0,(1,-16));who('russia:lapel',.7,-15.8,0,(-1,-14.6));who('france:welcome',-1.9,-18.6,0,(-40,-12))
YD=dict(A=-16.,B=-16.,C=-34.5)[SH];XD=dict(A=4.55,B=4.25,C=4.75)[SH]-.42   # diners on both sides, the war in front of them and under them
for n_,sg,dy in(('france:sitTalk',1,-.75),('italy:sitBack',1,.75),('austria:sit',-1,-.75),('turkey:sitBack',-1,.75)):
    if n_ in _c:who(n_,sg*XD,YD+dy*8/9,0,(sg*40,YD+dy*1.6),seat=.47)
    else:print('NO',n_)
cu=new('cutwell',[(1.35*cos(t),YD+1.35*sin(t),z) for z in(-3,.3) for t in np.linspace(0,2*pi,33)[:-1]],[tuple(range(32))[::-1],tuple(range(32,64))]+[(i,(i+1)%32,32+(i+1)%32,32+i) for i in range(32)]);cu.hide_render=True
for o in list(OBJ):
    if o.name.split('.')[0]=='floorpic' or o.type=='MESH' and len(o.data.polygons)<200 and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('ash') and o.dimensions.x>8 and o.dimensions.y>8 and o.dimensions.z<.2:
        m=o.modifiers.new('w','BOOLEAN');m.object=cu;m.operation='DIFFERENCE';m.solver='EXACT'
L_(Tr(0,YD,0),[(1.35,-.35),(1.40,-.1),(1.48,.0),(1.50,.42),(1.42,.45),(1.36,.40)],'wicker',40);put(tube([(1.45*cos(t),1.45*sin(t),.95) for t in np.linspace(0,2*pi,41)],.035,'mahog2',7),Tr(0,YD,0))
for t in np.linspace(0,2*pi,13)[:-1]:tube([(1.45*cos(t),YD+1.45*sin(t),.42),(1.45*cos(t),YD+1.45*sin(t),.95)],.014,'gilt',4)
who('england:lean' if 0 else 'england:stand',1.25,YD-2.1,0,(0,YD))
i=_L0.index("_air=open(os.path.join(HERE,'../hotel-source/airships.py'))");exec(compile(_L0[i:_L0.index("CAMX=dict(",i)],'landx','exec'))
E_=.15
CAMS=dict(whole=((-118,74,0),(0,(-62 if SH!='B' else -16),(14 if SH!='B' else 15)),56 if SH!='B' else 46,.0),near=((-27,23,8.5),(0,-9,5.0),62,.05),inside=((1.9,-5.0,1.95),(-.5,4,2.7),100,E_),
 back=((-2.6,7.0,2.0),(.9,-6,3.3),100,E_),well=((-1.55,YD+1.1,2.15),(.25,YD-.35,-.3),92,.1),
 gallery=dict(A=((-9.1,-.9,1.72),(-6.2,8.5,1.5),92,.1),B=((3.4,-23.2,5.3),(-.9,-8,5.2),92,.1),C=((.15,-23.6,1.85),(-.15,-10,2.5),92,.1))[SH],dine=dict(A=((-1.1,-21.3,2.0),(.5,-12,1.0),102,.35),B=((-1.1,-21.3,2.0),(.5,-12,1.0),102,.35),C=((-1.2,-28.9,2.1),(.5,-38,1.0),104,.3))[SH],floor=((4.6,-4.6,3.4),(-1.6,2.6,.0),88,.1))
BULL=[]
def showextra(v):pass
part('end');i=_L0.index("bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();print('TRIANGLES'");exec(compile("import time\n"+_L0[i:],'render','exec'))
