# Fifth round (2 January 2027, evening), pictures only: the dark pool designed anew, over the whole lower deck, each with a stair of its own. Loaded after wheelpool.py with POOL=night ROUND=5.
#   DARK=rest     the resting hall: rows of men wrapped in sheets, all facing the Earth; down through the safe door, where the treaty vault was
#   DARK=columns  the flooded hall: wide steps into black water, columns, an island for seven; down by the iron spiral stair that already goes up to the gallery
#   DARK=club     the club in the dark: every lamp shows one man; down by a stair in the far corner of the hall, along the walls
# Poses: dark_men.py first.
DARK=os.environ.get('DARK','rest');MEN.update(json.load(open('/tmp/bld/dark_men.json')));SHM=Tr(-2.45,-13.6,3.3)@Rz(-90);PX_=(.6,4.2)
PO=[(PX_[0]+3.75*cos(t),PX_[1]+3.75*sin(t)) for t in np.linspace(0,2*pi,61)[:-1]];PB=[(PX_[0]+3.45*cos(t),PX_[1]+3.45*sin(t)) for t in np.linspace(0,2*pi,61)[:-1]]
STN={'rest':-15.3,'columns':-10.0,'club':-10.0}[DARK];SP_=Vector((5.4,-5.05,0))
def deck_():  # the outline of the lower deck
    P=plan_(.80,40)
    if DARK=='rest':return P
    f=[p for p in P if p[1]>=-9.7];a=max(p[0] for p in f);return [(a,STN)]+[p for p in P if p[1]>=-9.7]+[(-a,STN)]
HOLES={'rest':[(-2.6,1.0,-12.1,-10.5)],'columns':[(4.1,6.7,-6.35,-3.75)],'club':[(-6.95,-5.60,-9.95,-6.75),(-5.60,-4.80,-9.95,-8.75)]}[DARK]
def cells(x0,x1,y0,y1,H):  # a rectangle with rectangular holes, as rectangles
    X=sorted({x0,x1,*[h[0] for h in H],*[h[1] for h in H]});Y=sorted({y0,y1,*[h[2] for h in H],*[h[3] for h in H]})
    for a,b in zip(X,X[1:]):
        for c,d in zip(Y,Y[1:]):
            if a>=x0 and b<=x1 and c>=y0 and d<=y1 and not any(h[0]<=(a+b)/2<=h[1] and h[2]<=(c+d)/2<=h[3] for h in H):yield a,b,c,d
def floor_():
    H=HOLES if DARK!='rest' else []
    for c in cells(-W-.3,W+.3,Y0-.2,Y1+.2,H):B_(I4,*c,-.4,0,'enc',bev=0)
    for a,b,c,d in H:
        if DARK!='columns':wall_([(a,c),(b,c),(b,d),(a,d)],-.45,0,'stoned',True)
    o=[(x,y) for x,y in plan_(.02) if y>9.5];slab(o,-.12,-.02,'smoked',0);barge()
def ceiling():
    P=plan_(.35,40);P=P if DARK=='rest' else [p for p in P if p[1]>=-10.2]
    sheet_([P]+[[(a,c),(b,c),(b,d),(a,d)][::-1] for a,b,c,d in (HOLES if DARK!='club' else [(-6.95,-4.80,-9.95,-6.75)])],-.445,'Pc',False)
    if DARK=='club':sheet_([[(-5.6,-8.75),(-4.8,-8.75),(-4.8,-6.75),(-5.6,-6.75)]],-.445,'Pc',False)
def steps(p,d,w,z,n,run,rise=.195,m='stoned',edge=True):  # from p downwards along d, w wide to the left of d
    d=Vector((*d,0));l=Vector((-d.y,d.x,0));p=Vector((*p,0))
    for i in range(n):
        q=p+d*run*i;zz=z-rise*(i+1);c=[q,q+d*(run+.02),q+d*(run+.02)+l*w,q+l*w];put(slab([(v.x,v.y) for v in c],zz-.19,zz,m,0),I4)
        if edge:tube([tuple(q+l*.06+Vector((0,0,zz+rise))),tuple(q+l*(w-.06)+Vector((0,0,zz+rise)))],.012,'brass',4)
def rails(pts,h=.95):
    P=[Vector(p) for p in pts];tube([tuple(p+Vector((0,0,h))) for p in P],.026,'brass',7)
    for a,b in zip(P,P[1:]):
        n=max(1,round((b-a).length/.5));[tube([tuple(a.lerp(b,i/n)),tuple(a.lerp(b,i/n)+Vector((0,0,h)))],.013,'brass',5) for i in range(n+1)]
# ---- the three stairs
_src=open(os.path.join(HERE,'wheelworld.py')).read();_l=_src[_src.index('def vault():'):_src.index('def prow():')].split('\n')
_old=vault;_i=[i for i,q in enumerate(_l) if q.startswith('    M=Tr(cx,Y0+.03')][0];_j=[i for i,q in enumerate(_l) if q.startswith('    c=Tr(cx-.1')][0]
exec('\n'.join([_l[0].replace('vault','safedoor')]+_l[1:3]+_l[_i:_j]))
def stairhead():  # behind the safe door, where the vault was: a small dark robing room, and the stair down to the right
    x0,x1,y0,y1,H=-6.3,1.0,-12.9,-10.35,2.7;wall_([(x0,y1),(x1,y1),(x1,-12.1),(-2.6,-12.1),(-2.6,y0),(x0,y0)][::-1],0,H,'Pw',True);sheet_([[(x0,y0),(-2.6,y0),(-2.6,y1),(x0,y1)]],0,'Pf');sheet_([[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],H,'Pc',False)
    wall_([(x0-.1,y0-.1),(-2.5,y0-.1),(-2.5,-12.2),(1.1,-12.2),(1.1,y1+.02),(x0-.1,y1+.02)],-.35,H+.1,'stoned');sheet_([[(x0,y0),(1.1,y0),(1.1,y1),(x0,y1)]],H+.1,'hull');wall_([(-2.6,-12.1),(1.0,-12.1)],-.45,0,'Pw');wall_([(-2.6,-10.5),(1.0,-10.5)],-.45,0,'Pw');sheet_([[(-2.6,-10.5),(1,-10.5),(1,-10.35),(-2.6,-10.35)]],0,'Pf');wall_([(1,-12.1),(1,-10.5)],-.45,0,'Pw')
    for i in range(7):  # seven hooks, seven robes
        x=-5.95+.44*i;put(tube([(0,0,0),(0,.08,-.01),(0,.10,.05)],.011,'brass',5),Tr(x,y0,1.72));L_(Tr(x,y0+.13,.62)@Matrix.Diagonal((1,.5,1,1)),[(.20,0),(.17,.5),(.15,.85),(.16,1.0),(.05,1.1),(0,1.1)],'towelw',9)
    globe(-3.7,-11.6,2.1,.11,top=H);light((-3.7,-11.5,1.85),80,(1,.72,.42),.15)
    steps((-2.6,-12.1),(1,0),1.6,0,20,.26);rails([(-2.6,-10.52,0),(2.6,-10.52,-3.9)]);tube([(-2.6,-12.04,.95),(2.6,-12.04,-2.95)],.024,'brass',6);light((3.6,-12.6,-1.2),20,(1,.68,.38),.15);globe(3.6,-12.6,-1.1,.10,top=-.44)
def spiral():  # the stair that goes up to the gallery goes on down
    c=SP_;G=-3.9;n=20;tube([c+Vector((0,0,G)),c],.07,'white2',9);hr=[]
    for i in range(n):
        b=rad(-100-i*(345/n));a=b-rad(24);z=G*(i+1)/n
        if i==n-1:z=G+.02
        put(slab([(.05*cos(a),.05*sin(a)),(1.15*cos(a),1.15*sin(a)),(1.15*cos(b),1.15*sin(b)),(.05*cos(b),.05*sin(b))],z-.05,z,'smoked',0),Matrix.Translation(c));p=c+Vector((1.12*cos(a),1.12*sin(a),z));hr.append(p+Vector((0,0,.95)));tube([p,hr[-1]],.014,'white2',5)
    tube(hr,.03,'brass',7)
    sheet_([[(4.1,-6.35),(6.7,-6.35),(6.7,-3.75),(4.1,-3.75)],[(c.x+1.24*cos(t),c.y+1.24*sin(t)) for t in np.linspace(0,2*pi,33)[:-1]][::-1]],0.0,'smoked');loft([[c+Vector((1.24*cos(t),1.24*sin(t),0)),c+Vector((1.24*cos(t),1.24*sin(t),-.45))] for t in np.linspace(0,2*pi,33)],'copperd')
    A=np.linspace(rad(-62),rad(222),30);R=[c+Vector((1.22*cos(t),1.22*sin(t),0)) for t in A];tube([p+Vector((0,0,1.0)) for p in R],.026,'brass',7);[tube([p,p+Vector((0,0,1.0))],.013,'white2',4) for p in R[::2]]
    # a copper drum round it below, with the round door that locks
    DA=rad(150);r=1.5
    for a0,a1,z0,z1 in((DA+.72,DA+2*pi-.72,ZP,-.44),(DA-.72,DA+.72,-1.72,-.44)):
        for s,rr in((1,r),(-1,r-.05)):loft([[c+Vector((rr*cos(t),rr*sin(t),z0)),c+Vector((rr*cos(t),rr*sin(t),z1))] for t in np.linspace(a0,a1,40)],'copperd')
    for z in(ZP+.9,-1.72,-.62):tube([c+Vector(((r+.01)*cos(t),(r+.01)*sin(t),z)) for t in np.linspace(DA+.72,DA+2*pi-.72 if z<-1 else DA+.72+2*pi,44)],.022,'goldm',5)
    for s in(-1,1):tube([c+Vector((r*cos(DA+s*.72),r*sin(DA+s*.72),z)) for z in(ZP,-1.72)],.05,'goldm',7)
    tube([c+Vector((r*cos(t),r*sin(t),-1.72)) for t in np.linspace(DA-.72,DA+.72,14)],.05,'goldm',7)
    light(c+Vector((.5,.3,-.9)),12,(1,.72,.42),.1)
def cornerstair():
    steps((-6.95,-6.75),(0,-1),1.35,0,9,.235) if 0 else steps((-6.95,-6.75),(0,-1),1.35,0,9,.235)
    put(slab([(-6.95,-9.95),(-5.6,-9.95),(-5.6,-8.86),(-6.95,-8.86)],-1.95,-1.755,'stoned',0),I4);steps((-5.6,-9.95),(1,0),1.2,-1.755,11,.25)
    wall_([(-6.95,-6.75),(-6.95,-9.95),(-2.7,-9.95)],ZP,-.02,'Pw');wall_([(-5.6,-6.75),(-5.6,-8.75),(-2.7,-8.75)],ZP,-.44,'Pw');wall_([(-5.55,-6.75),(-5.55,-8.70),(-2.7,-8.70)],ZP,-.44,'Pw');wall_([(-7.2,-6.75),(-5.55,-6.75)],ZP,-.44,'Pw')
    rails([(-5.56,-6.75,0),(-5.56,-8.72,0),(-4.78,-8.72,0),(-4.78,-9.95,0)]);tube([(-6.88,-6.75,.95),(-6.88,-8.86,-.85),(-6.88,-9.88,-.85),(-5.6,-9.88,-.85),(-2.85,-9.88,-2.95)],.024,'brass',6)
    for y in(-9.95,-8.72):tube([(-2.7,y,ZP),(-2.7,y,-1.75)],.05,'goldm',7)
    tube([(-2.7,-9.95,-1.75),(-2.7,-8.72,-1.75)],.05,'goldm',7);wall_([(-2.7,-9.95),(-2.7,-8.7)],-1.75,-.44,'Pw');globe(-6.3,-9.5,-.35,.10,top=.0);light((-6.2,-9.3,-.6),14,(1,.72,.42),.12)
    for x in(-5.56,):tube([(x,-6.75,0),(x,-6.75,1.25)],.045,'smoked',8);globe(x,-6.75,1.38,.10);light((-6.0,-6.9,1.7),12,(1,.78,.48),.12)
def vault():
    if DARK=='rest':safedoor();tally(stairhead)
    else:_old()
# ---- what stands down there
def pool_(blue=30):
    sheet_([PB],ZB,'Pp');n=len(PO);reg(new('basin',[Vector((*p,ZB)) for p in PB]+[Vector((*p,-4.5)) for p in PO]+[Vector((*p,ZP)) for p in PO],[(i+j,(i+1)%n+j,n+(i+1)%n+j,n+i+j) for i in range(n) for j in(0,n)]),'Pp',smooth=False);sheet_([PO],ZW,'watr')
    for d0,d1,z0,z1 in((0,.34,ZP+.045,ZP+.045),(0,0,ZP-.06,ZP+.045),(.34,.34,ZP+.045,ZP)):
        A=grow(PO,d0);B=grow(PO,d1);reg(new('cope',[Vector((*p,z0)) for p in A]+[Vector((*p,z1)) for p in B],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]),'goldm',smooth=False)
    for i in range(5):k=4-i;B_(I4,-.6,1.8,.4,1.35+.38*k,ZB,ZP-.24*(5-i),'Pp',bev=0)
    for x in(-.6,1.8):tube(curve([(x,.10,ZP),(x,.15,ZP+.85),(x,.75,ZP+.80),(x,2.0,ZP-.35),(x,2.15,ZP-.9)],6),.024,'brass',8)
    waterlamps([(PX_[0]+3.72*cos(t),PX_[1]+3.72*sin(t),-cos(t),-sin(t)) for t in np.linspace(.2,2*pi+.2,9)[:-1]],blue,(.25,.72,1))
def lantern(x,y,z=None,e=3.2):  # a flame behind glass, low
    z=ZP if z is None else z;L_(Tr(x,y,z),[(.07,0),(.07,.03),(.02,.04)],'brass',10);L_(Tr(x,y,z+.05),[(0,0),(.018,.03),(0,.10)],'flamep',8);[tube([(x+.06*cos(a),y+.06*sin(a),z+.02),(x+.06*cos(a),y+.06*sin(a),z+.20)],.006,'brass',4) for a in(.8,2.4,4.0,5.5)];L_(Tr(x,y,z+.20),[(.075,0),(.02,.05),(0,.08)],'brass',10);light((x,y,z+.36),e,(1,.58,.24),.05)
def shade(x,y,top,z,e=18,c=(1,.74,.42)):  # a lamp with a dark green shade, on a pole: light only below it
    tube([(x,y,ZP),(x,y,z+.14)],.016,'brass',6);L_(Tr(x,y,ZP),[(.16,0),(.14,.03),(0,.04)],'brass',16);L_(Tr(x,y,z),[(.24,0),(.20,.09),(.07,.18),(0,.19)],'teal2',22);L_(Tr(x,y,z),[(.235,.002),(.19,.085),(.06,.17)],'canvas',22);L_(Tr(x,y,z+.03),[(0,0),(.035,.03),(0,.07)],'gas',8);l=light((x,y,z-.06),e,c,.06)
def pendant(x,y,z,e=40,r=.34):
    tube([(x,y,z+.2),(x,y,-.44)],.012,'brass',5);L_(Tr(x,y,z),[(r,0),(r*.85,.10),(r*.3,.20),(0,.21)],'teal2',26);L_(Tr(x,y,z),[(r*.98,.002),(r*.8,.09),(r*.28,.19)],'canvas',26);globe(x,y,z+.05,.06);light((x,y,z-.06),e,(1,.74,.42),.10)
def bedman(x,y,k=None,a=0,v=None,folded=False):
    lounger(Tr(x,y,ZP)@Rz(180+a))
    if k:man(k,Tr(x,y,ZP)@Rz(a)@Tr(0,-.12,0),v)
    elif folded:B_(Tr(x,y,ZP)@Rz(a),-.20,.20,.35,.75,.43,.53,'towelw',bev=.03)
def resthall():
    v=Vector(DVIEWS['first'][0]);pool_()
    R=(-8.3,-6.0,-3.7);X=(-4.1,-2.75,-1.4,2.6,3.95,5.3)
    M_={(0,0):'rest',(1,0):'rest2',(5,0):'rest2',(0,1):'rest2',(2,1):'rest',(4,1):'rest2',(5,1):'rest',(1,2):'rest',(3,2):'bask'}
    for j,y in enumerate(R):
        for i,x in enumerate(X):(i,j)==(3,0) or bedman(x,y,M_.get((i,j)),0,v if (i,j) in((2,1),(5,0),(1,2),(4,1)) else Vector((.6,14,-2.2)),True)
    for x,y,a in((-4.6,-1.15,-10),(-3.15,-1.35,-6),(-1.7,-1.5,-3),(2.9,-1.5,3),(4.35,-1.35,6),(5.75,-1.15,10),(-5.5,1.2,-24)):bedman(x,y,None,a)  # the front row is for the players
    for x,y in((-2.07,-7.9),(3.27,-7.9),(-3.42,-5.6),(4.62,-5.6),(-2.07,-3.3),(3.27,-3.3),(-2.4,-1.0),(3.6,-1.0)):lantern(x,y)
    # cabins along the left wall; under one curtain two bare feet
    for i in range(5):
        y=-9.2+1.25*i;B_(I4,-7.2,-5.75,y-.03,y+.03,ZP+.25,ZP+2.15,'cedar2',bev=0)
        if i<4:
            n=17;loft([[Vector((-5.78+.045*cos(t*2.1),y+.05+1.15*t/n,z)) for t in range(n+1)] for z in(ZP+.38,ZP+2.0)],'towelw' if 0 else 'ox');tube([(-5.78,y,ZP+2.03),(-5.78,y+1.25,ZP+2.03)],.014,'brass',5)
    B_(I4,-5.83,-5.72,-9.24,-4.16,ZP+2.1,ZP+2.2,'cedar2',bev=0);man('wait',Tr(-6.02,-6.05,ZP)@Rz(-90));light((-6.6,-6.1,-2.0),22,(1,.66,.34),.1);light((-5.1,-6.3,-1.6),9,(1,.62,.30),.15)
    # the washing place on the right wall: three showers in the open, tiled floor, one gas lamp, no candles
    for i,y in enumerate((-8.6,-7.3,-6.0)):
        tube(curve([(7.15,y,-2.9),(7.12,y,-1.75),(6.95,y,-1.52),(6.62,y,-1.54)],6),.022,'brass',7);L_(Tr(6.62,y,-1.62),[(.02,.07),(.14,0),(.14,-.02),(0,-.02)],'brass',20);put(tube([(.05*cos(t),.05*sin(t),0) for t in np.linspace(0,2*pi,13)],.012,'brass',5),Tr(7.12,y,-2.6)@Ry(90))
    [put(tube([(0,0,0),(0,0,-2.1)],.0028,'waterl',3),Tr(6.62,-7.3,-1.66)@Tr(.11*cos(k*2.4)*((k+1)/22)**.5,.11*sin(k*2.4)*((k+1)/22)**.5,0)) for k in range(22)]
    man('shower',Tr(6.62,-7.3,ZP)@Rz(105),v);globe(7.0,-9.4,-1.3,.11);light((6.7,-9.1,-1.35),22,(1,.80,.55),.15);B_(I4,6.15,7.2,-9.9,-5.2,ZP,ZP+.012,'stoned',bev=0)
    Q=Matrix(((0,0,-1,7.20),(-1,0,0,-4.2),(0,1,0,-2.25),(0,0,0,1)));sign(Q);light((6.3,-4.2,-1.6),5,(1,.75,.45),.1)
    man('towels',Tr(-.55,-8.9,ZP)@Rz(-145),v);man('bath',Tr(-.9,5.9,ZW-.30)@Rz(180),v);man('bath',Tr(2.5,5.2,ZW-.30)@Rz(160),v);man('bath',Tr(.7,7.0,ZW-.30)@Rz(0))
    man('wait',Tr(-1.1,9.9,ZP)@Rz(-10));light((-3.8,-13.9,-1.5),7,(1,.62,.3),.2)
def columns():
    global PO
    P=deck_();v=Vector(DVIEWS['first'][0]);a=max(p[0] for p in P);ys=-2.9;c=Vector((.6,3.0,0));front_=[p for p in P if p[1]>ys]
    sheet_([[(-a,ys),(-a,STN),(a,STN),(a,ys)]],ZP,'Pf')
    wl=[(a,ys)]+front_+[(-a,ys)];sheet_([wl],ZW,'watr');sheet_([wl],ZB+.2,'Pp')
    for i in range(6):B_(I4,-a,a,ys+.42*i,ys+.42*(i+1),ZB+.2,ZP-.17*(i+1)+.0,'Pf',bev=0);tube([(-a,ys+.42*i+.42,ZP-.17*(i+1)),(a,ys+.42*i+.42,ZP-.17*(i+1))],.012,'goldm',4)
    B_(I4,-.3,1.5,ys-.05,1.2,ZB+.2,ZP,'Pf',bev=0);[tube([(x,ys,ZP),(x,1.15,ZP)],.018,'goldm',5) for x in(-.3,1.5)]
    L_(Tr(c.x,c.y,0),[(2.25,ZB+.2),(2.25,ZP),(0,ZP)],'Pf',48);put(tube([(2.25*cos(t),2.25*sin(t),ZP) for t in np.linspace(0,2*pi,49)],.022,'goldm',5),Tr(c.x,c.y,0))
    for z0,z1,r0,r1,m in((0,.42,1.45,1.95,'stoned'),(.42,.47,1.42,1.98,'cedar')):  # the round bench for seven, open towards the causeway
        A=np.linspace(rad(-58),rad(238),40);f=lambda r,z:[c+Vector((r*cos(t),r*sin(t),ZP+z)) for t in A]
        for g,h in((f(r0,z0),f(r0,z1)),(f(r0,z1),f(r1,z1)),(f(r1,z1),f(r1,z0))):loft([[p,q] for p,q in zip(g,h)],m)
        for t in(0,-1):reg(new('e',[f(r0,z0)[t],f(r1,z0)[t],f(r1,z1)[t],f(r0,z1)[t]],[(0,1,2,3)]),m,smooth=False)
    maptable(Tr(c.x,c.y,ZP),.95);pendant(c.x,c.y,-1.75,34,.36)
    for x in(-5.7,-2.7,3.9,6.5):
        for y in(-7.6,-3.6,.4,4.4,8.4):
            if y==.4 and abs(x)<5 or y>8 and abs(x)>6 or y>8 and x<-5 or (x,y)==(6.5,-7.6) and False or (x-5.4)**2+(y+5.05)**2<7:continue
            b=ZP if y<ys else ZB+.2;L_(Tr(x,y,0),[(.30,b),(.30,ZP+.10),(.24,ZP+.16),(.22,ZP+.3),(.20,-1.55),(.25,-1.50),(.25,-1.44),(.22,-1.40),(.30,-1.1),(.52,-.75),(.95,-.52),(1.25,-.445)],'Pw' if 0 else 'stoned',22);put(tube([(.255*cos(t),.255*sin(t),-1.47) for t in np.linspace(0,2*pi,23)],.018,'goldm',5),Tr(x,y,0))
    for x,y,s in((-5.7,.4,1),(3.9,4.4,-1),(-5.7,4.4,1),(3.9,-7.6,-1),(-2.7,-7.6,1)):  # a flame on a bracket, above the water and dry
        q=(x+s*.34,y-.05);tube([(x+s*.19,y,-2.1),(q[0],q[1],-2.12)],.014,'brass',5);lantern(*q,-2.1,6.5)
    for x,y,r in((-3.9,2.3,200),(5.0,6.9,150),(-3.7,7.4,170),(1.9,8.3,185)):man('bath',Tr(x,y,ZW-.30)@Rz(r),v)
    man('float',Tr(4.9,1.9,ZW+.02)@Rz(70));man('bench',Tr(-3.5,-2.50,ZP-.46)@Rz(0),v)
    man('wait',Tr(-5.0,.9,ZB+.35)@Rz(-130),v);man('wait',Tr(-6.3,-6.2,ZP)@Rz(-60),v)
    L_(Tr(-3.9,5.0,0),[(.16,ZB),(.16,ZW+.05),(.42,ZW+.10),(.42,ZW+.15),(0,ZW+.15)],'stoned',20);B_(Tr(-3.9,5.0,ZW+.15),-.2,.2,-.2,.2,0,.02,'towelw',bev=0)
    [L_(Tr(-3.9+.05*(i%8)-.175,5.0+(.14 if i<8 else -.14),ZW+.17),[(.017,0),(.01,.04),(0,.06)],'ebony' if i<8 else 'goldm',6) for i in range(16)];man('bath',Tr(-4.65,5.0,ZW-.34)@Rz(-90));man('bath',Tr(-3.15,5.0,ZW-.34)@Rz(90))
    Q=Matrix(((1,0,0,-4.6),(0,0,-1,STN+.03),(0,1,0,-2.3),(0,0,0,1)));Q=Matrix(((-1,0,0,-3.8),(0,0,1,STN+.03),(0,1,0,-2.3),(0,0,0,1)));sign(Q);light((-3.8,-8.6,-1.2),6,(1,.72,.42),.1)
    light((c.x,c.y+2.9,ZB+.5),26,(.2,.62,1),.3);light((c.x-2.9,c.y,ZB+.5),16,(.2,.62,1),.3);light((c.x+2.9,c.y,ZB+.5),16,(.2,.62,1),.3)
    who('france:table',(c.x-1.0,c.y+.55,ZP),(c.x,c.y));who('russia:lapel',(c.x+.95,c.y+.6,ZP),(c.x,c.y))
def chair(x,y,a,m='leatherg'):  # a deep club chair
    M=Tr(x,y,ZP)@Rz(a);B_(M,-.40,.40,-.38,.42,.10,.44,m,bev=.06,seg=2);B_(M,-.42,.42,-.52,-.28,.10,1.02,m,bev=.09,seg=2);[B_(M,s*.40-.11,s*.40+.11,-.45,.42,.10,.66,m,bev=.07,seg=2) for s in(-1,1)];[L_(M@Tr(sx*.38,sy*.38,0),[(.03,0),(.035,.1)],'brass',6) for sx in(-1,1) for sy in(-1,1)]
def club():
    v=Vector(DVIEWS['first'][0]);pool_();t_=lambda x,y,r=.30:L_(Tr(x,y,ZP),[(.18,0),(.05,.05),(.04,.52),(r,.55),(r,.58),(0,.58)],'smoked',20)
    # the round of seven in the middle is the players'
    c=(1.9,-3.9);L_(Tr(*c,ZP),[(.42,0),(.10,.07),(.09,.62),(.85,.66),(.85,.71),(0,.71)],'smoked',36);flatmap(Tr(*c,ZP+.715),1.1);[chair(c[0]+1.75*cos(a),c[1]+1.75*sin(a),math.degrees(a)+90,'leatherg') for a in np.linspace(0,2*pi,8)[:-1]+.45];pendant(*c,-1.85,42,.40)
    chair(-5.6,-4.4,-35,'ox');man('paper',Tr(-5.6,-4.4,ZP)@Rz(-35)@Tr(0,-.05,-.03),v);N_=Tr(-5.6,-4.4,ZP)@Rz(-35);[loft([[N_@Vector((s*.02,.50,.78)),N_@Vector((s*.38,.43,.80))],[N_@Vector((s*.02,.52,1.26)),N_@Vector((s*.38,.45,1.28))]],'paperw') for s in(-1,1)];shade(-6.35,-4.6,0,-2.35,15)
    t_(-3.6,-1.3,.38);B_(Tr(-3.6,-1.3,ZP+.58),-.22,.22,-.22,.22,0,.025,'canvas',bev=0);[L_(Tr(-3.6+(.15 if i<8 else -.15),-1.3+.05*(i%8)-.175,ZP+.605),[(.018,0),(.01,.045),(0,.07)],'ebony' if i<8 else 'goldm',6) for i in range(16)]
    chair(-4.65,-1.3,-90,'ox');chair(-2.55,-1.3,90,'ox');man('chess',Tr(-4.65,-1.3,ZP)@Rz(-90)@Tr(0,-.05,-.03));man('chess',Tr(-2.55,-1.3,ZP)@Rz(90)@Tr(0,-.05,-.03),v);shade(-3.6,-.45,0,-2.3,15)
    # the barber
    lounger(Tr(5.7,-6.6,ZP)@Rz(180+55));man('rest',Tr(5.7,-6.6,ZP)@Rz(55)@Tr(0,-.12,0));man('towels',Tr(6.55,-7.35,ZP)@Rz(45),v);shade(5.45,-8.2,0,-2.05,17);B_(I4,7.12,7.2,-7.6,-5.6,-3.0,-1.6,'goldm',bev=0);B_(I4,7.10,7.125,-7.52,-5.68,-2.92,-1.68,'mirrord',bev=0)
    # asleep under his paper; and one who sits with his face to the wall
    chair(6.1,-.9,70,'ox');man('gown',Tr(6.1,-.9,ZP)@Rz(70)@Tr(0,-.05,-.03));shade(6.6,-1.7,0,-2.35,10);chair(-6.2,2.7,90,'ox');man('gown',Tr(-6.2,2.7,ZP)@Rz(90)@Tr(0,-.05,-.03));lantern(-5.5,3.5,None,5)
    N2=Tr(6.1,-.9,ZP)@Rz(70)@Tr(0,.05,1.42);loft([[N2@Vector((-.22,.16,-.14)),N2@Vector((.22,.16,-.14))],[N2@Vector((-.23,.10,.14)),N2@Vector((.23,.10,.14))],[N2@Vector((-.20,-.10,.21)),N2@Vector((.20,-.10,.21))]],'paperw')
    # the bar without a barman along the back wall
    B_(I4,.2,5.0,-9.3,-8.75,ZP,ZP+1.05,'smoked',bev=.02);B_(I4,.1,5.1,-9.38,-8.65,ZP+1.05,ZP+1.10,'stoned',bev=0);[B_(I4,.4,4.8,-9.93,-9.7,z,z+.03,'smoked',bev=0) for z in(-2.75,-2.3,-1.85)];[L_(Tr(.6+.21*i,-9.8,-2.72+.45*k),[(.035,0),(.035,.17),(.012,.23),(.012,.29)],('bottleg','bottleb')[(i*7+k)%2],8) for i in range(20) for k in range(3) if (i*5+k*3)%7];man('wait',Tr(2.5,-9.5,ZP)@Rz(0),v);[globe(x,-9.05,ZP+1.45,.09) for x in(.6,4.6)];[light((x,-8.9,ZP+1.6),8,(1,.70,.38),.1) for x in(.6,4.6)]
    man('bath',Tr(-.9,5.9,ZW-.30)@Rz(180),v);man('bath',Tr(2.5,5.2,ZW-.30)@Rz(160),v);man('wait',Tr(-1.1,9.9,ZP)@Rz(-10));lounger(Tr(5.9,4.6,ZP)@Rz(200));man('bask',Tr(5.9,4.6,ZP)@Rz(20)@Tr(0,-.12,0),v);lantern(5.1,5.2)
    Q=Matrix(((0,0,1,-7.20),(1,0,0,-3.4),(0,1,0,-1.9),(0,0,0,1)));sign(Q)
    who('france:table',(c[0]-.2,c[1]+.95,ZP),c) if 0 else None
MATS['Pc'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.62
flat('bottleg',(.02,.10,.05),.15);flat('bottleb',(.14,.05,.01),.15);flat('mirrord',(.5,.55,.6),.03,1.)
def poolhall():
    P=deck_();wall_(P,ZP-.02,-.44,'Pwo',True)
    if DARK in('rest','club'):sheet_([P,PO],ZP,'Pf')
    ceiling();windows();{'rest':resthall,'columns':columns,'club':club}[DARK]()
    if DARK=='columns':tally(spiral)
    if DARK=='club':tally(cornerstair)
def tally(f):
    k=len(OBJ);f();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();print('TRI',DARK,f.__name__,sum(len(p.vertices)-2 for o in OBJ[k:] if o.type=='MESH' for p in o.evaluated_get(dg).data.polygons),flush=True)
def devices():
    backmap();PLANV or floater()
    for o in OBJ:pass
def count_():
    k=len(OBJ);poolhall()
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();t={}
    for o in OBJ[k:]:
        if o.type=='MESH':t.setdefault('men' if o.name.startswith('man') else 'players' if o.name.startswith('who') else 'room',[]).append(sum(len(p.vertices)-2 for p in o.evaluated_get(dg).data.polygons))
    print('TRI',DARK,{a:sum(b) for a,b in t.items()},flush=True)
DVIEWS={'rest':dict(first=((3.35,-11.2,-2.2),(.4,4,-2.75),84,1.35),aisle=((.6,-9.6,-2.24),(.6,5,-2.9),84,1.35),back=((2.9,8.9,-2.15),(-1.0,-7,-2.95),88,1.50),side=((.9,-6.9,-2.24),(6.9,-7.2,-2.7),80,1.50),cab=((-4.85,-7.3,-2.24),(-6.0,-5.75,-3.05),80,.9),hall=((-1.0,-4.9,1.7),(-4.0,-10.5,1.25),84,0.65),head=((-5.3,-10.7,1.66),(-1.3,-12.1,.2),92,.75)),
 'columns':dict(first=((3.7,-4.05,-2.24),(-.2,4.5,-2.75),92,1.35),mid=((.6,-7.0,-2.24),(.6,5,-2.8),84,1.35),back=((1.6,9.4,-2.5),(-.8,-3,-3.0),92,1.50),isle=((.6,-.9,-2.24),(.0,8,-2.75),88,1.35),low=((-1.6,-1.2,-3.0),(-3.4,6.5,-3.5),80,1.50),hall=((1.2,-2.6,1.7),(5.9,-5.9,.9),78,0.65)),
 'club':dict(first=((-2.0,-9.0,-2.24),(1.2,4,-2.8),92,1.65),seat=((1.9,-7.4,-2.24),(.4,4,-2.9),88,1.65),left=((.6,-4.2,-2.24),(-6.3,-1.2,-3.0),84,1.75),right=((1.0,-5.6,-2.24),(6.8,-6.4,-2.9),80,1.75),back=((3.2,8.9,-2.15),(-1.0,-6,-2.95),92,1.75),hall=((-3.0,-4.2,1.7),(-6.3,-9.2,.2),80,0.65))}[DARK]
PARTS=[(globals().get(f.__name__,f),n) for f,n in PARTS if n not in('ph','vault')]+[(vault,'vault'),(count_,'ph')]
