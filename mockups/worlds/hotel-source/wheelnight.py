# Third round (2 January 2027), pictures only: the night pool as Sean picked it, larger and lockable, and how one goes outside through the shell.  Loaded after wheelpool.py with POOL=night ROUND=3.
_r2=dict(poolhall=poolhall,showers=showers,floater=floater)
LOCKI=float(os.environ.get('LOCKI','96'));LOCKO=float(os.environ.get('LOCKO','0'))
KNOCK=os.environ.get('GATE')=='0';PC=(.7,4.7);PR=4.5;PO=[(PC[0]+PR*cos(t),PC[1]+PR*sin(t)) for t in np.linspace(0,2*pi,73)[:-1]];XS=-5.72;DY=10.15;DZ=-2.84
PEYE=(1.6,-2.7,-2.10)
pierce('Pw','Pwd',[('o',(XS,DY,DZ),(1,0,0),1.06,.4)])
mat('starl',(.85,.92,1),.5,14);flat('skinl',(.50,.29,.20),.6);flat('trunk',(.40,.06,.03),.7);flat('waxg',(.62,.52,.36),.6)
def candle(x,y,z,h,r=.035,lit=0):
    L_(Tr(x,y,z),[(r,0),(r*.96,h),(0,h-.01)],'waxg',9);L_(Tr(x,y,z+h),[(0,0),(.016,.028),(0,.095)],'flamep',7)
    if lit:light((x,y,z+h+.16),lit,(1,.56,.22),.07)
def cluster(x,y,z,n,seed,lit=5):
    q=np.random.default_rng(seed)
    for i in range(n):a=i*2.4;d=.075*i**.6;candle(x+d*cos(a),y+d*sin(a),z,q.uniform(.08,.34)*(1.25 if i==0 else 1),q.uniform(.026,.045),lit if i==0 else 0)
def poolhall():
    f=[p for p in plan_(.80,40) if p[1]>=3.7];a=f[0][0];R=[(a,-5.0)]+f+[(-a,-5.0)];cx,cy=PC
    wall_(R+[R[0]],ZP-.02,-.44,'Pwo');sheet_([R,PO],ZP,'Pf')
    st=[(SX0+.005,SY0),(SX1,SY0),(SX1,SY1),(SX0+.005,SY1)];c_=[p for p in plan_(.35,40) if p[1]>=-5.2];c_=[(c_[0][0],-5.2)]+c_+[(-c_[0][0],-5.2)];sheet_([c_,st[::-1]],-.445,'Pc',False)
    n=len(PO);wall_(PO,ZB,ZP,'Pp',True);sheet_([PO],ZB,'Ppo' if FLOORW else 'Pp');sheet_([PO],ZW,'watr')
    L_(Tr(cx,cy,ZP),[(PR,-.07),(PR,.05),(PR+.36,.05),(PR+.40,0)],'goldm',72)
    if FLOORW:L_(Tr(cx,cy,ZB),[(1.70,-.75),(1.74,-.75),(1.74,.02),(1.90,.05),(1.94,0)],'goldm',56);[tube([(cx-1.7*cos(t),cy-1.7*sin(t),ZB-.04),(cx+1.7*cos(t),cy+1.7*sin(t),ZB-.04)],.03,'goldm',6) for t in(pi/4,-pi/4)]
    if FLOORW:
        q=np.random.default_rng(5)
        for i in range(420):z=q.uniform(-34,-22);r_=(-z)*.9*q.uniform()**.5;a=q.uniform(0,2*pi);L_(Tr(cx+r_*cos(a),cy+r_*sin(a),z),[(0,-.03),(.03*q.choice([.6,.8,1,1.7]),0),(0,.03)],'starl',5)
    y0=cy-PR
    for i in range(5):k=4-i;B_(I4,cx-1.3,cx+1.3,y0-.0,y0+1.0+.36*k,ZB,ZP-.24*(5-i),'Pp',bev=0)
    for x in(cx-1.3,cx+1.3):tube(curve([(x,y0-.15,ZP),(x,y0-.1,ZP+.85),(x,y0+.5,ZP+.80),(x,y0+1.8,ZP-.35),(x,y0+1.95,ZP-.9)],6),.024,'brass',8)
    # the stair in its own shaft; at its foot a round door that locks
    m=21;h=(SY1-SY0)/m
    for i in range(m):y=SY0+h*i;z=-(i+1)*3.9/m;B_(I4,SX0,SX1+.05,y,y+h+.01,ZP if i<m-1 else ZP-.01,z,'stoned',bev=0);B_(I4,SX0+.15,SX1-.10,y,y+h,z,z+.012,'ox',bev=0)
    yf=front(XS,.80)[0].y;V=[(XS,SY0-.2),(XS,yf+.05)];wall_(V,ZP,-.44,'Pwd');wall_([(XS+.16,SY0-.2),(XS+.16,yf+.05)],ZP,-.44,'Pwd');wall_([(-XW,SY0-.2),(XS+.16,SY0-.2)],ZP,-.44,'Pw')
    tube([(SX0+.07,SY0,.95),(SX0+.07,SY1,-2.95)],.03,'brass',8);rail([(SX1+.04,SY0,0),(SX1+.04,SY1+.05,0),(SX0,SY1+.05,0)]);[(tube([(x,SY0,0),(x,SY0,1.25)],.045,'smoked',8),globe(x,SY0,1.38,.11)) for x in(SX0,SX1+.04)];light((-6.55,4.3,1.5),16,(1,.78,.48),.12);globe(-6.5,9.6,-1.1,.11,top=-.44);light((-6.5,9.6,-1.3),13,(1,.66,.34),.15)
    Q=Tr(XS+.08,DY,DZ)@Ry(90);L_(Q,[(1.06,-.10),(1.06,.10)],'goldm',48);[put(tube([(1.09*cos(t),1.09*sin(t),z) for t in np.linspace(0,2*pi,49)],.055,'goldm',8),Q) for z in(-.09,.09)]
    D=Tr(XS+.22,DY-1.06,DZ)@Rz(float(os.environ.get('GATE','-98')))@Tr(0,1.06,0)@Ry(90);put(_lathe([(.44,-.04),(1.03,-.04),(1.03,.04),(.44,.04),(.44,-.04)],'copperd',n=48),D@Tr(-.55,0,0) if 0 else D);put(tube([(.45*cos(t),.45*sin(t),0) for t in np.linspace(0,2*pi,25)],.05,'goldm',7),D);[put(tube([(r_*cos(t),r_*sin(t),z) for t in np.linspace(0,2*pi,49)],.022,'goldm',6),D) for r_ in(.72,.98) for z in(-.045,.045)]
    windows();showers()
    # candles: round the pool, on the floor along the walls, a few under the window
    for i in range(18):
        t=2*pi*(i+.5)/18
        if abs(t-1.5*pi)>.42:cluster(cx+(PR+.80)*cos(t),cy+(PR+.80)*sin(t),ZP,(3,5,2,4)[i%4],i,4.2 if i%2==0 else 0)
    for i,(x,y) in enumerate(((6.9,-4.6),(6.9,-1.0),(6.85,3.6),(-2.6,-4.7),(2.8,-4.7),(.1,-4.75),(-5.35,4.2),(-5.35,7.0),(6.3,9.6),(-6.9,3.3))):cluster(x,y,ZP,7,40+i,7)
    for i,x in enumerate((-3.6,-1.2,1.2,3.4,5.4)):p=front(x,.98)[0];cluster(p.x,p.y-.1,ZP,4,60+i,2.5)
    for r_ in(PR+.1,1.9):tube([(cx+r_*cos(t),cy+r_*sin(t),-.47) for t in np.linspace(0,2*pi,61)],.03,'goldm',6)
    v=Vector(PEYE);waterlamps([(cx+(PR-.03)*cos(t),cy+(PR-.03)*sin(t),-cos(t),-sin(t)) for t in np.linspace(.3,2*pi+.3,9)[:-1]],24 if not FLOORW else 15,(.22,.66,1))
    for x,y in((-1.6,6.9),(1.0,7.9),(3.4,6.3),(-2.3,3.9)):
        man('bath',Tr(x,y,ZW-.30)@Rz(180),v);L_(Tr(x,y,ZW-.30)@Matrix.Diagonal((1.15,.85,1,1)),[(.13,-.30),(.17,-.20),(.185,-.02),(.17,.06),(.0,.08)],'trunk',16)
        for s_ in(-1,1):tube([(x+s_*.095,y,ZW-.50),(x+s_*.10,y-.02,ZB+.35),(x+s_*.11,y,ZB+.04)],.062,'skinl',8)
    who('austria:relax',(-3.9,10.9,ZP),(0,14));who('france:table',(4.7,10.6,ZP),(1,14));KNOCK and (who('italy:welcome',(-6.72,10.15,ZP),(-3,10)),light((-6.0,9.6,-1.9),10,(1,.8,.55),.15));light((.7,11.2,-3.2),7,(1,.62,.3),.3)
def showers():
    v=Vector(PEYE);x=-6.35
    for i,y in enumerate((-3.9,-2.7)):
        tube(curve([(-7.15,y,-2.9),(-7.10,y,-1.75),(-6.8,y,-1.55),(x,y,-1.58)],6),.022,'brass',8);L_(Tr(x,y,-1.66),[(.02,.07),(.14,.0),(.14,-.02),(0,-.02)],'brass',24)
        if i==0:[put(tube([(0,0,0),(0,0,-2.1)],.0028,'waterl',3),Tr(x,y,-1.70)@Tr(.11*cos(k*2.4)*((k+1)/22)**.5,.11*sin(k*2.4)*((k+1)/22)**.5,0)) for k in range(22)]
    man('shower',Tr(x,-3.9,ZP)@Rz(-75),v);B_(I4,-7.1,-6.68,.3,2.7,ZP+.40,ZP+.47,'cedar2',bev=.01);[B_(I4,-7.05,-6.72,y,y+.07,ZP,ZP+.40,'cedar2',bev=0) for y in(.4,2.5)];man('bench',Tr(-6.85,1.1,ZP+.02)@Rz(-90),v)
    for y in(.6,1.9,2.4):L_(Tr(-7.08,y,-3.05)@Rz(90)@Matrix.Diagonal((1,.42,1,1)),spl([(.22,0),(.19,.35),(.15,.65),(.18,.82),(.05,.95),(0,.95)],3),'towelw',12)
    SIGNP(Matrix(((0,0,1,-XW+.03),(1,0,0,-1.3),(0,1,0,-2.2),(0,0,0,1))));light((-6.2,-2.4,-1.1),15,(1,.62,.3),.2);globe(-6.2,-2.4,-.95,.10,top=-.44)
# ---- outside: a deck on the stern, a cable, and a ring of brass to meet at
RG=Vector((-3.7,-40.,11.5));CA=Vector((-3.7,-16.3,4.35))
def ring_(c,n,suits_):
    M=Matrix.Translation(c);R=1.9
    put(tube([(R*cos(t),R*sin(t),1.02) for t in np.linspace(0,2*pi,61)],.05,'brass',9),M);put(tube([(R*cos(t),R*sin(t),.0) for t in np.linspace(0,2*pi,61)],.035,'white2',7),M)
    for k in range(8):t=2*pi*(k+.5)/8;put(tube([(R*cos(t),R*sin(t),0),(R*cos(t),R*sin(t),1.02)],.022,'white2',6),M);put(tube([(0,0,.5),(R*cos(t),R*sin(t),.0)],.014,'white2',5),M)
    L_(M@Tr(0,0,.5),[(0,-.16),(.10,-.10),(.15,0),(.10,.10),(0,.16)],'port',18);light(tuple(c+Vector((0,0,.95))),60,(1,.80,.52),.2)
    for a,col,ly in suits_:
        k=len(OBJ);suit(I4,col);bpy.context.view_layer.update();F=M@Tr((R+.42)*cos(rad(a)),(R+.42)*sin(rad(a)),-.22+ly)@Rz(a+90)@Rx(7);[setattr(o,'matrix_world',F@o.matrix_world) for o in OBJ[k:]]
def outside_():
    ring_(RG,0,((75,'p2',.0),(150,'p6',.10),(215,'p4',-.06),(20,'p1',.05)));tube([tuple(CA),tuple(RG+Vector((0,1.9,1.02)))],.022,'brass',6)
    for s in(-1,1):tube([(CA.x+s*.55,-16.0,3.28),(CA.x+s*.55,-16.0,4.6)],.04,'brass',7)
    tube([(CA.x-.55,-16.0,4.6),(CA.x+.55,-16.0,4.6)],.04,'brass',7);F=Matrix.Translation(CA.lerp(RG,.38)+Vector((.5,0,-1.15)))@Rz(165)@Rx(16);k=len(OBJ);suit(I4,'p7');bpy.context.view_layer.update();[setattr(o,'matrix_world',F@o.matrix_world) for o in OBJ[k:]]
    light((-3.7,-15.2,5.6),40,(1,.8,.5),.2)
def lockroom():
    if any(v in('lock','deckv','up3') for v in VIEWS):
        maptable(Tr(-3.7,-13.25,3.3),1.05)
        for x,y,a,c in((-4.95,-12.9,-75,'p2'),(-2.5,-13.1,80,'p4'),(-4.6,-14.5,-40,'p6')):
            k=len(OBJ);suit(I4,c);bpy.context.view_layer.update();F=Tr(x,y,3.3)@Rz(a);[setattr(o,'matrix_world',F@o.matrix_world) for o in OBJ[k:]]
def hatch():
    light((-3.4,-8.9,5.6),34,(1,.80,.54),.3);a=rad(48);X=SHM@Tr(1.98*sin(a),1.98*cos(a),1.72)@Rz(180-48)@Rx(90)
    if LOCKI>50:who('england:stand',(-2.75,-9.25,3.3),(-3.7,-12))
    put(tube([(x,0,z) for x,z in door_(.92,2.35)],.07,'brass',8),Tr(-3.7,Y0,3.3));B_(I4,-4.55,-2.85,-11.35,Y0+.1,3.16,3.29,'smoked',bev=0)
    for y in(-10.35,-10.75):put(tube([(x,0,z) for x,z in door_(.92,2.35)],.05,'white2',6),Tr(-3.7,y,3.3))
def floater():pass
PARTS=[(globals().get(f.__name__,f),n) for f,n in PARTS]+[(outside_,'os'),(lockroom,'lr')]
