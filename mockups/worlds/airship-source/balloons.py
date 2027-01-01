# Smaller balloons over the cabin of plan 1: what replaces the 150 m hull Sean found far too big. Concept pictures only, outside only; the cabin is the one of plan_one.py (plain balcony, no kite basket).
#   BAL=santos|zep|deutsch|paris|umbrella|planked|old  VIEW=three,aft,near,side,cut SPP=8 SIZE=960 python3 balloons.py view -> /tmp/bld/out/bal_<BAL>_<view>.png      (side, cut: alone, no sky)
#   santos: pointed silk, as Santos-Dumont flew in 1901. zep: 24 flat sides, blunt, after the first Zeppelin. deutsch: after the first passenger Zeppelins of 1910/11, tail like a stack of shelves. paris: after Ville de Paris (1906) and Clement-Bayard No.1 (1908), steered by gas-filled cushions instead of fins.
#   umbrella, planked: inventions of ours, no such ship existed.
import os
LUX=bool(os.environ.get('LUX'));STRIPE=bool(os.environ.get('STRIPE'));B_L='paris' if LUX else os.environ.get('BAL','santos');_d=os.path.dirname(os.path.abspath(__file__));os.environ['FLEX']='plain';os.environ.setdefault('PRE','ship' if LUX else 'bal_'+B_L);os.environ['HULL']='zep'
Q_=open(os.path.join(_d,'plan_lux.py' if LUX else 'plan_one.py')).read()
def rq_(s,a,b,n=1):assert s.count(a)==n,(s.count(a),a[:70]);return s.replace(a,b)
# profile (radius, place along the hull, nose = -.5), length, middle, radius, flat sides, faces to a side
SP=dict(
 santos=([(0,-.5),(.16,-.468),(.42,-.395),(.70,-.285),(.91,-.15),(1,-.02),(.96,.12),(.80,.265),(.54,.385),(.24,.465),(0,.5)],74.,-14.5,6.7,48,1),
 zep=([(0,-.5),(.30,-.488),(.60,-.455),(.84,-.395),(.97,-.31),(1,-.22),(1,0),(1,.24),(.96,.33),(.82,.41),(.58,.465),(.28,.492),(0,.5)],88.,-21.,6.7,24,2),
 deutsch=([(0,-.5),(.20,-.49),(.46,-.455),(.74,-.39),(.94,-.30),(1,-.21),(1,0),(1,.20),(.92,.30),(.70,.40),(.38,.475),(.14,.497),(0,.5)],94.,-23.,6.5,24,2),
 paris=([(0,-.5),(.24,-.482),(.55,-.43),(.84,-.335),(.99,-.20),(1,-.08),(.93,.07),(.78,.22),(.58,.36),(.40,.46),(.22,.495),(0,.5)],68.,-15.5,6.9,48,1),
 umbrella=([(0,-.5),(.14,-.485),(.42,-.425),(.73,-.315),(.94,-.18),(1,-.05),(.97,.08),(.84,.22),(.60,.35),(.32,.445),(.10,.492),(0,.5)],78.,-15.5,6.7,24,6),
 planked=([(0,-.5),(.10,-.494),(.34,-.44),(.66,-.335),(.90,-.205),(1,-.07),(.985,.07),(.86,.215),(.62,.345),(.34,.44),(.12,.49),(0,.5)],80.,-16.5,6.6,24,4))
if LUX:SP['paris']=([(0,-.5),(.24,-.482),(.52,-.425),(.77,-.335),(.93,-.245),(.99,-.17),(1,-.10),(1,.04),(.985,.11),(.90,.215),(.74,.325),(.55,.42),(.30,.488),(0,.5)],68.,-15.5,6.9,48,1)   # its back is level as far as the roof terrace reaches
OLD=B_L=='old'
p,HL,HY,R,NS,NC=SP.get(B_L,(None,150.,-53.,8.8,24,2));HZ=round(R+(3.4 if OLD else 4.9 if LUX else 4.6),2);import math
_a=math.radians(15);DK=(lambda x,X,Z:next(Z[i]+(Z[i+1]-Z[i])*(x-X[i])/(X[i+1]-X[i]) for i in range(len(X)-1) if X[i]<=x<=X[i+1]))(2.75,[R*math.sin(k*_a) for k in range(4)],[R*math.cos(k*_a) for k in range(4)])
TD=round(HZ+DK+.045,2);DZ=TD-20.55
TONE=dict(santos=((.74,.55,.27),(.63,.45,.20)),zep=((.64,.53,.36),(.55,.44,.28)),deutsch=((.50,.42,.29),(.43,.355,.235)),paris=((.78,.58,.24),(.68,.48,.18)),umbrella=((.84,.76,.60),(.80,.71,.54)),planked=((.105,.030,.013),(.09,.026,.011)),old=((.60,.45,.26),(.50,.365,.20)))[B_L]
# ---- what hangs on each hull
DRESS=r'''
WINE=(.17,.022,.028)
def rope(a,b,r=.02):tube([a,b],r,'rope',3)
def fan(M,r0,r1,a0,a1,n,m='canv',b='bamb',scal=.06,q=.055):  # silk on battens that spread from one place, in the plane x=0 of M; 0 degrees is straight aft
    A=np.linspace(rad(a0),rad(a1),n);V=[];k=5
    for i in range((n-1)*k+1):
        a=rad(a0)+(rad(a1)-rad(a0))*i/((n-1)*k);s=abs(sin(pi*i/k));V+=[(0,-r0*cos(a),r0*sin(a)),(0,-r1*(1-scal*s)*cos(a),r1*(1-scal*s)*sin(a))]
    for d in(-.02,.02):put(reg(new('fan',[(d,y,z) for _,y,z in V],[(2*i,2*i+2,2*i+3,2*i+1) for i in range((n-1)*k)]),m),M)
    for a in A:tube([M@Vector((0,-r0*cos(a),r0*sin(a))),M@Vector((0,-r1*1.01*cos(a),r1*1.01*sin(a)))],q,b,5)
    tube([M@Vector((0,-r0*cos(a),r0*sin(a))) for a in np.linspace(A[0],A[-1],9)],q,b,5)
def ribs(n,r,m,a=.5):
    for i in range(n):line([on(y,2*pi*i/n) for y in np.linspace(HY+HL/2-a,HY-HL/2+a,90)],r,m)
def hoops(d,r,m,y0=4,y1=4,n=24):
    for y in np.arange(HY+HL/2-y0,HY-HL/2+y1,-d):line([on(y,2*pi*i/n) for i in range(n+1)],r,m,4)
def boom(y0,y1,z0,z1,r):  # a slim wooden spar behind the cabin, built like a racing shell; the shaft of the screw runs in it
    P=spl([(0,0),(r*.55,.05),(r,.25),(r*.8,.6),(r*.35,.95),(0,1)],5);L=y0-y1;M=Tr(0,y0,z0)@Rx(90+math.degrees(math.atan2(z1-z0,L))*-1);put(lathe([(a,b*L) for a,b in P],'hullw',n=20),M)
ax=lambda y:Vector((0,y,HZ_))
def dress():
    y0,y1=HY+HL/2,HY-HL/2;side=(-1,1)
    if BAL=='santos':
        ribs(16,.03,'seam');hoops(4.5,.028,'seam',5,4)
        for s in side:line([on(y,s*1.25,.07) for y in np.linspace(y0-8,y1+7,70)],.10,'sbelt',5)
        ya,yb,za,zb=-40.,y1+1.0,4.6,5.6;boom(ya,yb,za,zb,.62)
        for y in np.linspace(-44.5,y1+4,3):
            for s in side:rope((s*.3,y,za+.3+(zb-za)*(ya-y)/(ya-yb)),on(y+1,s*1.25,.08),.022)
        spin(Tr(0,yb-.25,zb)@Rx(90),3.0)
        M=Tr(0,y1+5.5,0);zt=HZ_-hr(y1+5.5)*.55-.15;V=[(0,0,zb+.45),(0,-3.4,zb+.9),(0,-5.0,zb+2.6),(0,-4.9,zt-.3),(0,-3.3,zt+1.1),(0,0,zt)]   # the silk rudder between spar and hull
        for d in(-.02,.02):put(reg(new('rud',[(d,a,b) for _,a,b in V],[tuple(range(6))]),'canv',smooth=False),M)
        tube([M@Vector(v) for v in V+V[:1]],.07,'bamb',5);[tube([M@Vector(V[a]),M@Vector(V[b])],.04,'bamb',4) for a,b in((0,3),(5,2),(0,4),(5,1))]
    if BAL=='zep':
        ribs(24,.05,'seam',1);hoops(7.5,.075,'seam',5,4)
        for y in(-36,-54):bracket(y,1.30,1.7,1.9)
        for s in side:
            p=on(y1+10,s*1.35,.9)
            for k in(0,.9):plane(Matrix.Translation(p+Vector((s*k,0,-.5))),3.4,-1.9,1.9)
            for z in(-2.4,1.4):
                for d in(0,-3.4):tube([p+Vector((0,d,z)),p+Vector((s*.9,d,z))],.04,'bamb',4);tube([p+Vector((0,d,z)),on(y1+10+d,s*(1.35+z*.08))],.05,'bamb',5)
        for z in(-.6,.6):B_(Tr(0,y1+13,HZ_-hr(y1+13)-1.3+z),-3.,3.,-1.1,1.1,-.03,.03,'canv',bev=0)
        for x in(-3,0,3):tube([(x,y1+13,HZ_-hr(y1+13)-1.9),(x,y1+13,HZ_-sqrt_(max(.1,hr(y1+13)**2-x*x))+.1)],.05,'bamb',5)
    if BAL=='deutsch':
        ribs(24,.035,'seam',1);hoops(8.,.045,'seam',6,5)
        # the keel of the cabin runs on to the tail, planked
        Y=np.linspace(-42.,y1+13,26);w=lambda y:float(np.interp(y,[y1+13,-50,-42],[.35,1.3,1.9]));dp=lambda y:float(np.interp(y,[y1+13,-50,-42],[.3,1.1,1.5]));V=[]
        for y in Y:b=HZ_-hr(y);V+=[(-w(y),y,b+.35),(-w(y)*.55,y,b-dp(y)),(w(y)*.55,y,b-dp(y)),(w(y),y,b+.35)]
        reg(new('keel',V,[(4*i+j,4*i+4+j,4*i+5+j,4*i+1+j) for i in range(25) for j in range(3)]+[(0,1,2,3)]),'hullw',smooth=False)
        for j in(1,2):tube([V[4*i+j] for i in range(26)],.06,'gilt',5)
        for y in(-38,-56):bracket(y,1.15,2.0,2.1)
        # tail: shelves and doors, as on the first passenger Zeppelins
        y=y1+9
        for s in side:
            x0=hr(y)*.80;x1=x0+5.0
            for z in(-1.5,0,1.5):B_(Tr(0,y,HZ_+z),min(s*x0*.8,s*x1),max(s*x0*.8,s*x1),-1.5,1.5,-.035,.035,'canv',bev=0);tube([(s*x0*.7,y+1.5,HZ_+z),(s*x1,y+1.5,HZ_+z)],.06,'bamb',5);tube([(s*x0*.5,y-1.5,HZ_+z),(s*x1,y-1.5,HZ_+z)],.05,'bamb',5)
            for x in np.linspace(x0+.6,x1,4):
                for d in(-1.5,1.5):tube([(s*x,y+d,HZ_-1.5),(s*x,y+d,HZ_+1.5)],.05,'bamb',5)
            for x in(x0+2.3,x1):plane(Tr(s*x,y-1.9,HZ_),2.3,-1.9,1.9)
            for d in(-1.5,1.5):tube([(s*x1*.9,y+d,HZ_+1.5),on(y+d,s*2.45)],.045,'bamb',5);tube([(s*x1*.9,y+d,HZ_-1.5),on(y+d,s*.7)],.045,'bamb',5)
        for s in side:reg(new('fin',[(s*hr(y+12)*.97,y+12,HZ_),(s*(hr(y+1.5)*.8+5),y+1.6,HZ_),(s*hr(y+1.5)*.8,y+1.6,HZ_)],[(0,1,2)]),'canv',smooth=False);tube([(s*hr(y+12)*.97,y+12,HZ_),(s*(hr(y+1.5)*.8+5),y+1.6,HZ_)],.07,'bamb',5)
    if BAL=='paris':
        hoops(2.7,.04,'seam',3,3,48);ribs(8,.028,'seam')
        for s in side if STRIPE else ():line([on(y,s*1.2,.07) for y in np.linspace(y0-7,y1+12,70)],.10,'sbelt',5)   # the sewn band that carried the ropes of the cabin on the real ones
        # four pairs of gas-filled cushions instead of fins
        for i in range(4):
            a=pi/4+i*pi/2
            for k in(-1,1):
                b=a+k*.30;yy=y1+6.5;c_=Vector((sin(b),0,-cos(b)));P=spl([(0,0),(.55,.04),(1.05,.20),(1.35,.50),(1.30,.80),(.75,.97),(0,1)],5);r=hr(yy)*.72+.95
                M=Matrix.Translation(Vector((c_.x*r,yy+3.5,HZ_+c_.z*r)))@Rx(90);put(lathe([(q,z*11.5) for q,z in P],'cloth2',n=22),M)
                for z in(3.2,5.6,8.0):q=float(np.interp(z/11.5,[t[1] for t in P],[t[0] for t in P]))+.02;put(tube([(q*cos(t),q*sin(t),z) for t in np.linspace(0,2*pi,19)],.03,'seam',4),M)
        bracket(-31,*((1.25,3.0) if STRIPE==0 or LUXD else (.92,2.3)),2.7)
        ya,yb,za,zb=-38.5,y1+1,4.7,5.2;boom(ya,yb,za,zb,.55);plane(Tr(0,yb+3.4,zb+.3),3.4,0,2.9);plane(Tr(0,yb+3.4,zb-.3),3.4,-2.2,0)
    if BAL=='umbrella':
        for i in range(24):line([on(y,2*pi*i/24,.05) for y in np.linspace(y0-.5,y1+.5,90)],.075,'gilt',5)
        for y in(y0-3.2,y1+5):line([on(y,2*pi*i/48,.05) for i in range(49)],.10,'hullw',5)
        # the tail of a bird: one wide fan lying flat, one standing, silk on gilded battens
        c_=Tr(0,y1+5.5,HZ_);fan(c_@Ry(90),1.2,11.5,-52,52,15,'wine','gilt');fan(c_,1.2,9.5,-38,38,11,'wine','gilt')
        for a in(45,135,225,315):rope(on(y1+15,rad(a)),c_@Vector((5.0*(1 if a<180 else -1),-7.5,0)),.03)
        for y in(-35,):bracket(y,1.12,2.1,2.5)
    if BAL=='planked':
        for y in np.arange(y0-5,y1+5,-9.):line([on(y,2*pi*i/48,.03) for i in range(49)],.085,'gilt',5)
        for s in side:line([on(y,s*1.57,.05) for y in np.linspace(y0-.6,y1+.6,90)],.13,'gilt',5)       # the rubbing strake, as round a yacht
        line([on(y,pi,.04) for y in np.linspace(y0-.4,y1+.4,90)],.09,'hullw',5)
        # a ship's stern: deadwood, one tall wooden rudder, a bronze screw in front of it
        for s in(1,-1):
            V=[(0,y1+17,s*hr(y1+17)*.9),(0,y1+3.2,s*5.4),(0,y1+1.2,s*5.6),(0,y1+1.2,s*.3),(0,y1+4,s*.3)]
            for d in(-.09,.09):put(reg(new('skeg',[(d,a,b) for _,a,b in V],[tuple(range(5))]),'hullw',smooth=False),Tr(0,0,HZ_))
            tube([Vector(v)+Vector((0,0,HZ_)) for v in V[:3]],.12,'gilt',6)
        R_=[(0,.0,5.5),(0,-2.6,5.0),(0,-3.9,3.0),(0,-4.1,0),(0,-3.9,-3.0),(0,-2.6,-5.0),(0,.0,-5.5)]
        for d in(-.08,.08):put(reg(new('rud',[(d,a,b) for _,a,b in R_],[tuple(range(7))]),'wood1',smooth=False),Tr(0,y1+.7,HZ_)@Rz(7))
        tube([Tr(0,y1+.7,HZ_)@Rz(7)@Vector(v) for v in R_+R_[:1]],.10,'gilt',6)
        for s in side:   # the planes that raise and lower the ship, like those of a submarine boat
            V=[(s*hr(y1+14)*.9,y1+14,0),(s*6.3,y1+5.2,0),(s*6.3,y1+2.4,0),(s*hr(y1+4)*.8,y1+3.0,0)]
            for d in(-.07,.07):put(reg(new('pl',[(a,b,d) for a,b,_ in V],[(0,1,2,3)]),'wood1',smooth=False),Tr(0,0,HZ_))
            tube([Vector(v)+Vector((0,0,HZ_)) for v in V],.09,'gilt',6)
        bracket(-37,1.15,1.9,2.4)
'''
TALL=r"""
# ================================================================ the second level, as far as one sees it from outside: the saloon's gallery, its painted ceiling, and the closed deck with bedrooms and kitchen behind it
part('lower')
YP=-19.6;YE=%r;UD=3.0;mat('creamw',(.78,.71,.57),.45);mat('navy2',(.022,.045,.13),.5);mat('pane',(.05,.065,.08),.08);mat('pane2',(1,.66,.34),.4,1.3)
picture('skyp','/tmp/bld/ceil_oval.png',.7)
for s in(-1,1):   # the gallery along the windows, on the level of the balcony
    B_(I4,min(s*3.5,s*5.7),max(s*3.5,s*5.7),YP,YB,2.94,3.10,'mahog',bev=0);tube([(s*3.5,y,2.96) for y in(YP,YB)],.05,'gilt',6);rail([(s*3.52,y,3.1) for y in np.linspace(YP,YB,8)],1.0,m='mahog2',post='gilt',step=.45)
    for y in np.linspace(YP+.1,YB-.1,5):tube([(s*3.5,y,0),(s*3.5,y,6.2)],.05,'gilt',8)
    for y in np.linspace(YP+.5,YB-.5,5):   # curtains, tied back
        V=[(s*5.72,y+(-1)**i*.05+(i-4)*.075*w,z) for z,w in((6.0,1.),(5.2,.95),(4.4,.5),(3.9,.55),(3.15,.8)) for i in range(9)];reg(new('cur',V,[(k*9+i,k*9+i+1,k*9+10+i,k*9+9+i) for k in range(4) for i in range(8)]),'navy2')
B_(I4,-3.5,3.5,YP,YP+1.5,2.94,3.10,'mahog',bev=0);rail([(x,YP+1.5,3.1) for x in np.linspace(-3.5,3.5,5)],1.0,m='mahog2',post='gilt',step=.45)
vz=lambda x:6.0+1.3*sqrt_(max(0,1-(x/5.46)**2));XV=np.linspace(-5.45,5.45,25)
o=reg(new('vault',[(x,y,vz(x)) for y in(YB,YP) for x in XV],[(i,i+1,26+i,25+i) for i in range(24)]),'skyp');u=o.data.uv_layers.new(name='u')
for l in o.data.loops:p=o.data.vertices[l.vertex_index].co;u.data[l.index].uv=((p.y-YP)/(YB-YP),(p.x+5.8)/11.6)
reg(new('endw',[(x,YP+.02,2.9) for x in XV]+[(x,YP+.02,vz(x)) for x in XV],[(i,i+1,26+i,25+i) for i in range(24)]),'creamw',smooth=False)
[globe(s*2.4,y,4.6,.13,top=6.6) for s in(-1,1) for y in(-9.5,-13,-16.5)];[light((0,y,5.0),70,(1,.80,.55),.4) for y in(-10,-16)]
# the closed deck: cabins with curtained windows, a kitchen with its flue, a rounded stern like a ship's
nose_=8.5;hw_=lambda y:6.05*sqrt_(max(0,1-max(0,(YE+nose_-y)/nose_)**2)) if y<YE+nose_ else 6.05
UY=list(np.linspace(YP,YE+nose_,14))+[YE+nose_-nose_*sin(t) for t in np.linspace(0,pi/2,13)[1:]]
pr_=[(-hw_(y),y) for y in UY]+[(hw_(y),y) for y in UY[::-1][1:]];lift_=lambda y:1.5*max(0,(YE+nose_+2-y)/(nose_+2))**1.6
LV=((0,'mahog'),(.95,'creamw'),(2.55,'mahog'),(2.75,'creamw'),(3.05,None));n_=len(pr_)
in_=lambda p,z:(p[0]*(1-.16*max(0,(.95-z)/.95)*(1 if p[1]<YP-4 else 0)),p[1],UD+z+lift_(p[1]))
for (z0,m),(z1,_) in zip(LV,LV[1:]):reg(new('pdeck',[in_(p,z) for p in pr_ for z in(z0,z1)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n_-1)]),m,smooth=True)
reg(new('pbelly',[in_(p,0) for p in pr_],[(i,i+1,n_-2-i,n_-1-i) for i in range(n_//2-1)]),'mahog')
reg(new('pend',[(-6.05,YP,3.),(6.05,YP,3.),(6.05,YP,6.05),(-6.05,YP,6.05)],[(0,1,2,3)]),'creamw',smooth=False)
for z,q in((0,.07),(.95,.055),(2.65,.06),(3.05,.08)):tube([Vector(in_(p,z)) for p in pr_],q,'gilt',6)
cum=[0]
for a,b in zip(pr_,pr_[1:]):cum.append(cum[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
k=int((cum[-1]-1.6)/1.75)
for i in range(k+1):
    d=.8+(cum[-1]-1.6)*i/k;j=max(0,min(n_-2,next(q for q in range(n_) if cum[q]>d)-1));a,b=pr_[j],pr_[j+1];t=(d-cum[j])/(cum[j+1]-cum[j]);x,y=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
    M=Tr(x,y,UD+1.05+lift_(y))@Rz(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])));lit=i%%5==2
    A=[(-.40,0),(.40,0)]+[(.40*cos(t_),.92+.34*sin(t_)) for t_ in np.linspace(0,pi,9)]
    for sg in(-1,1):put(reg(new('win',[(u_,sg*.035,v_) for u_,v_ in A],[tuple(range(len(A)))]),'pane2' if lit else 'pane',smooth=False),M)
    put(tube([(u_,0,v_) for u_,v_ in A+A[:1]],.055,'gilt',5),M);put(tube([(0,0,0),(0,0,1.24)],.022,'gilt',4),M)
    if not lit:
        for sg in(-1,1):
            for f in(-1,1):put(reg(new('wc',[(f*.38,sg*.04,.02),(f*.17,sg*.04,.02),(f*.10,sg*.04,.95),(f*.30,sg*.04,1.1),(f*.38,sg*.04,.95)],[(0,1,2,3,4)]),'creamw',smooth=False),M)
# the roof from the eaves in to the balloon: first nearly flat, then up, the same all round the ship, with a cornice at its edge
def skirt(P,kx,cy,ky,ez,closed=False):
    V=[];C=[];T_=((0,0),(.35,.10),(.68,.28),(.90,.60),(1.0,1.04));m=len(T_)
    for p in P:
        z=ez(p[1]);q=Vector((p[0]*kx,cy+(p[1]-cy)*ky if p[1]>cy else p[1]));r_=max(.4,hr(q.y));q.x=max(-r_*.9,min(r_*.9,q.x));zt=HZ_-sqrt_(max(.02,r_*r_-q.x**2))+.12;zt=max(zt,z+.12);C.append(Vector((p[0],p[1],z)))
        V+=[(p[0]+(q.x-p[0])*a,p[1]+(q.y-p[1])*a,z+(zt-z)*b) for a,b in T_]
    k=len(P);reg(new('skirt',V,[(m*i+j,m*i+m+j,m*i+m+1+j,m*i+1+j) for i in range(k-1) for j in range(m-1)]),'cream3');tube(C,.13,'mahog',6);tube([c_+Vector((0,0,.13)) for c_ in C],.05,'gilt',5);tube([c_-Vector((0,0,.13)) for c_ in C],.04,'gilt',5)
    for i in range(0,k,3):tube([Vector(V[m*i+j])+Vector((0,0,.02)) for j in range(m)],.03,'seam',4)
gl_=[(-W,y) for y in np.linspace(YB,-.2,8)]+half(W,YF-.4,.4,31)+[(W,y) for y in np.linspace(-.2,YB,8)];skirt([out(p,.15) for p in gl_],.77,.4,.80,lambda y:5.78)
for s in(-1,1):skirt([(s*6.05,y) for y in np.linspace(YB,YP,13)],.83,99,1,lambda y:6.05)
def stern_(P):  # the same round the stern, drawn in towards the middle line
    cy=YE+nose_;V=[];C=[];T_=((0,0),(.35,.10),(.68,.28),(.90,.60),(1.0,1.04));m=5
    for p in P:
        z=UD+3.05+lift_(p[1]);y=cy+(p[1]-cy)*.78 if p[1]<cy else p[1];r_=max(.4,hr(y));x=max(-r_*.9,min(r_*.9,p[0]*.83));zt=max(z+.12,HZ_-sqrt_(max(.02,r_*r_-x*x))+.12);C.append(Vector((p[0],p[1],z)));V+=[(p[0]+(x-p[0])*a,p[1]+(y-p[1])*a,z+(zt-z)*b) for a,b in T_]
    k=len(P);reg(new('skirt',V,[(m*i+j,m*i+m+j,m*i+m+1+j,m*i+1+j) for i in range(k-1) for j in range(m-1)]),'cream3');tube(C,.13,'mahog',6);tube([c_+Vector((0,0,.13)) for c_ in C],.05,'gilt',5)
    for i in range(0,k,3):tube([Vector(V[m*i+j])+Vector((0,0,.02)) for j in range(m)],.03,'seam',4)
stern_(pr_)
"""
SHELL=r"""
# ================================================================ the upper storey from outside: a white deck in mahogany and gilt round the saloon and the landing, windows only where the cabins and the kitchen are
part('shell')
YP=-21.9;UD=3.45;mat('creamw',(.78,.71,.57),.45);mat('navy2',(.022,.045,.13),.5);mat('wpane',(.05,.065,.08),.08);mat('pane2',(1,.66,.34),.4,1.3)
"""
def shell_():
    t=TALL;i=t.index("nose_=8.5;");j=t.index("# the roof from the eaves");q=t[i:j]
    def c(a,b,n=1):
        nonlocal q;assert q.count(a)==n,(q.count(a),a[:60]);q=q.replace(a,b)
    c("UY=list(np.linspace(YP,YE+nose_,14))","UY=list(np.linspace(YB,YE+nose_,22))");c("LV=((0,'mahog'),(.95,'creamw'),(2.55,'mahog'),(2.75,'creamw'),(3.05,None))","LV=((0,'mahog'),(.95,'creamw'),(2.38,'mahog'),(2.52,'creamw'),(2.75,None))")
    c("(1 if p[1]<YP-4 else 0)","(1 if p[1]<-32 else 0)")
    i=q.index("reg(new('pbelly'");j=q.index("for z,q in((0,.07)");q=q[:i]+"""for a_,b_ in zip(UY,UY[1:]):
    k0,k1=(UD+.40+lift_(y)-.40*min(1,max(0,(-31.2-y)/2)) for y in(a_,b_))
    if b_>YP:[reg(new('pbelly',[(s*5.55,a_,3.44),(s*5.55,b_,3.44),(s*6.05,b_,3.44),(s*6.05,a_,3.44)],[(0,1,2,3)]),'mahog',smooth=False) for s in(-1,1)]
    else:g_=lambda y:hw_(y)*(.84 if y<-32 else 1);reg(new('pbelly',[(-g_(a_),a_,k0),(g_(a_),a_,k0),(g_(b_),b_,k1),(-g_(b_),b_,k1)],[(0,1,2,3)]),'mahog',smooth=False)
"""+q[j:]
    c("((0,.07),(.95,.055),(2.65,.06),(3.05,.08))","((0,.07),(.95,.055),(2.45,.05),(2.75,.08))");c("k=int((cum[-1]-1.6)/1.75)","cm_=cum[-1];k=int((cm_-1.6)/1.72)")
    c("UD+1.05+lift_(y))@Rz","UD+1.07+lift_(y))@Rz");c("lit=i%%5==2\n","lit=i%%5==2\n    if y>YP-.6:   # blind panels where the saloon and the landing are\n        for sg in(-1,1):put(tube([(u_*q_,sg*.03,v_) for u_,v_ in((-.72,.05),(.72,.05),(.72,1.16),(-.72,1.16),(-.72,.05))],.018,'gilt',5),M) if (q_:=1) else 0\n        continue\n")
    c("(.40*cos(t_),.92+.34*sin(t_))","(.40*cos(t_),.80+.34*sin(t_))");c("(0,0,1.24)","(0,0,1.12)");c("else 'pane',","else 'wpane',");c(".95),(f*.30,sg*.04,1.1),(f*.38,sg*.04,.95)",".85),(f*.30,sg*.04,.98),(f*.38,sg*.04,.85)")
    i=t.index("# the roof from the eaves");k=t[i:];k=k.replace("lambda y:5.78)","lambda y:6.40)").replace(",.77,.4,.80,",",.79,.4,.945,").replace("UD+3.05+","UD+2.75+").replace("p[0]*.83","p[0]*.885")
    a=k.index("for s in(-1,1):skirt(");b=k.index("def stern_");return SHELL+q+k[:a]+k[b:]+"""for s in(-1,1):   # the gable between the roof of the map room and the roof behind it
    reg(new('gable',[(s*6.65,YB,6.35),(s*6.19,YB,6.55),(s*5.7,YB,6.9),(s*5.38,YB,7.4),(s*5.2,YB,7.6),(s*5.0,YB,7.5),(s*5.0,YB,6.15),(s*6.5,YB,6.15)],[tuple(range(8))]),'cream3',smooth=False)
"""+"\npart('upper')\n"
def tall2(s):  # the same for the real rooms of plan_lux.py
    s=rq_(s,"if c.z<7.7 and YB-.1<c.y<YF","if c.z<8.2 and YB-.1<c.y<6.5 and abs(c.x)<5.05*sqrt_(max(0,1-(max(0,c.y-.4)/6.05)**2)) and 1")
    s=rq_(s,"if c.z<8.3 and abs(c.x)<6.3 and -26.0<c.y<YB:","if c.z<8.3 and abs(c.x)<5.15 and -21.9<c.y<YB:")
    s=rq_(s,"(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(n_-1) for j in(0,1)])","(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(n_-1) for j in(0,1) if 0])")
    i=s.index("reg(new('join',V");j=s.index('\n',i);s=s[:i]+s[j:]
    i=s.index("for yc,ln in((-10.7");j=s.index("# ---------------- the landing behind the saloon's",i);s=s[:i]+s[j:]      # gas bags of the old, thicker balloon
    i=s.index("part('top')");s=s[:i]+shell_()%YE_+s[i:] if '%r' in shell_() else s[:i]+"YE=%r\n"%YE_+shell_().replace('%%','%')+s[i:]
    a=s.index("def free(p):return ");b=s.index('\n',a);return s[:a]+"def free(p):return not(p.z>HZ_+3 and (abs(p.x)/3.08)**2.3+(abs(p.y-TYC)/5.04)**2.3<1) and not(-41<p.y<5.2 and p.z<(7.7 if p.y>-22 else 7.) and abs(p.x)<7.2)"+s[b:]
def tall(s):
    i=s.index('# ================================================================ inside the hull');j=s.index("part('top')",i);s=s[:i]+TALL%YE_+s[j:]      # the walkway and the loft wait for the new plan of the redesign thread
    s=rq_(s,"if c.z<6.6 and YB-.1<c.y<YF","if c.z<7.9 and YB-.1<c.y<4.9 and abs(c.x)<4.75*sqrt_(max(0,1-(max(0,c.y-.4)/4.6)**2)) and 1");s=rq_(s,"if c.z<5.0 and abs(c.x)<2.95 and -26.0<c.y<YB:","if c.z<7.6 and abs(c.x)<4.7 and -19.7<c.y<YB:")
    s=rq_(s,"topz=lambda i:czl(OUTL[i][0])","topz=lambda i:6.0 if OUTL[i][1]>-19.7 else 2.98")
    s=rq_(s,"(.52,1.5),(.50,2.7),(.28,3.6),(0,4.35))","(.52,1.5),(.58,2.9),(.52,4.2),(.34,5.3),(.18,6.0))");s=rq_(s,"for z in(.5,1.5,2.7,3.6):","for z in(.5,1.5,2.7,4.2,5.2):")
    s=rq_(s,"(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(n_-1) for j in(0,1)]),'cream3')\npart('lceil')","(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(n_-1) for j in(0,1) if 0]),'cream3')\npart('lceil')")
    i=s.index("XS=[-1,-.9,-.78");j=s.index("# dining on both sides",i);s=s[:i]+"part('lower')\n"+s[j:]
    s=rq_(s,'return 5.75+.75*e*','return 5.55+.45*e*')
    s=rq_(s,'panel(-.85,W,YB,ZG,6.4,','panel(-.85,W-.12,YB,ZG,5.75,');s=rq_(s,'panel(-W,-2.3,YB,ZG,6.4)','panel(-W+.12,-2.3,YB,ZG,5.75)')
    i=s.index("reg(new('join',V");j=s.index('\n',i);s=s[:i]+s[j:]
    return rq_(s,"czl=lambda x:float(np.interp(abs(x),[0,2.4,3.4,4.6,5.6],[2.93,2.93,3.45,4.05,4.35]))","czl=lambda x:2.95")
YE_=dict(santos=-43.,zep=-46.,deutsch=-46.,paris=-41.5,umbrella=-44.,planked=-44.).get(B_L,-44.)
def hullswap(s):
    s=rq_(s,"'HZ_,HR,HL,HY=12.2,8.8,%r,%r'%(HL,HY)","'HZ_,HR,HL,HY=%r,%r,%r,%r'"%(HZ,R,HL,HY))
    i=s.index("PR=dict(zep=(");j=s.index("def rp(s,a,b)");s=s[:i]+"PR=dict(zep=%r);TONE=dict(zep=%r)\n"%((p,HL,HY,NS,NC),TONE)+s[j:]
    i=s.index("def dress():");j=s.index("'''%(*TONE[H_]",i);s=s[:i]+"BAL='%s';STRIPE=%d;LUXD=%d\n"%(B_L,STRIPE or not LUX,LUX)+DRESS[DRESS.index('WINE'):].replace('%','%%')+s[j:]
    s=rq_(s,"reg(o,'cloth',smooth=NC==1)","reg(o,'cloth',smooth=%r)"%(B_L in('santos','paris','umbrella','planked')))
    s=rq_(s,"R=[P[i].lerp(P[i+1],k/NC) for i in range(NS) for k in range(NC)]",{'umbrella':"R=[P[i].lerp(P[i+1],k/NC)*(1+.022*sin(pi*k/NC)) for i in range(NS) for k in range(NC)]",'planked':"R=[Vector((cos(2*pi*(i+k/NC)/NS),sin(2*pi*(i+k/NC)/NS),0)) for i in range(NS) for k in range(NC)]"}.get(B_L,"R=[P[i].lerp(P[i+1],k/NC) for i in range(NS) for k in range(NC)]"))
    s=rq_(s,"    if H_=='france':\n        for f in o.data.polygons:",PAINT+"    if 0:\n        for f in o.data.polygons:")
    return rq_(s,"mat('cream3',%r,.9);",MATS_+"mat('cream3',%r,.9);")
MATS_="mat('hullw',(.20,.075,.028),.28);mat('wine',(.20,.022,.026),.55);mat('wood1',(.105,.030,.013),.25);metal('gilt',(.80,.52,.18),.30);mat('wood2',(.125,.038,.016),.25);mat('wood3',(.082,.023,.011),.27);"
PAINT={'umbrella':"""    for f in o.data.polygons:f.material_index=0
    o.data.materials.append(MATS['wine'])
    for f in o.data.polygons:
        a_=math.atan2(f.center.x,HZ_-f.center.z);a_=abs(a_);f.material_index=2 if a_<rad(60) else 0   # the belly in wine-red silk
""",'planked':"""    [o.data.materials.append(MATS[q]) for q in('wood1','wood2','wood3')];g=np.random.default_rng(3);off=g.integers(0,12,N);ch=g.integers(2,5,(N,20))
    for j in range(K):
        for i in range(N):o.data.polygons[j*N+i].material_index=int(ch[i,(j+off[i])//12])
"""}.get(B_L,'')
if B_L in('umbrella','planked'):Q_=Q_.replace("textured('x'","textured('x'")
def fit(Q_):
    if not OLD:
        if not LUX:Q_=rq_(Q_,"STAIR=r'''","_plan=plan;plan=lambda s:tall(_plan(s))\nSTAIR=r'''")
        o=Q_.index("O_=open(os.path.join(_d,'old_hull.py')).read()")+len("O_=open(os.path.join(_d,'old_hull.py')).read()")
        Q_=Q_[:o]+";O_=hullswap(O_)"+Q_[o:]
        if not LUX:Q_=rq_(Q_,'TYC,TYL,TXW=-11.6,','TYC,TYL,TXW=-17.6,');Q_=rq_(Q_,'-1.2,-10.4,20.55,(1,-10)','-1.2,-16.4,20.55,(1,-16)');Q_=rq_(Q_,'.95,-10.0,20.55,(-1,-10.3)','.95,-16.0,20.55,(-1,-16.3)')   # the terrace sits where the redesign thread has its lift now
        Q_=rq_(Q_,'TD=20.55',"TD=%r"%TD);Q_=rq_(Q_,"if c.z>17 and abs(c.x)<4.45 and","if c.z>HZ_ and abs(c.x)<hr(c.y)*.506 and");Q_=rq_(Q_,"p.z>19 and","p.z>HZ_+3 and")
        Q_=rq_(Q_,"NT=NT[NT.index('from mathutils'):NT.index(\"if WANT('top'\")]","NT=NT[NT.index('from mathutils'):NT.index(\"if WANT('top'\")].replace('R8,OX,OY=8.8,','R8,OX,OY=%r,')"%R)
        Q_=Q_.replace('20.55',repr(TD))

    # the cabin: bronze instead of bare aluminium
    POST="for n_ in('alu','silverc'):MATS[n_].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.50,.30,.11,1)\n" if not OLD else ''
    if B_L=='umbrella':POST+="MATS['cream3'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.20,.022,.026,1)\n"
    if B_L=='planked':POST+="MATS['cream3'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.095,.027,.012,1);MATS['cream3'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.25\n"
    i=Q_.index("# the kite basket on its way");j=Q_.index("'''",i);Q_=Q_[:i]+POST+Q_[j:]
    i=Q_.index("*dict(opera=[(");j=Q_.index("[FLEX]",i)+6;Q_=Q_[:i]+Q_[j+1:]
    for a in ([] if OLD else ["('france:welcome',1.55,-14.2,3.16,(-3,-13.6)),","('germany:lapel',.15,-23.1,3.1,(1,-25)),","('england:stand',-1.3,-11.2,3.1,(-.6,-20)),"])+["('turkey:lapel',-.3,-27.9,24.28,(0,-10)),","('england:lean',-.3,-26.5,24.28,(0,-40)),"]:Q_=rq_(Q_,a,'')
    Q_=rq_(Q_,"near=((-31,20,5.0),(0,-13,6.0),62,.05))","near=((-31,20,5.0),(0,-13,6.0),62,.05),side=((-60,0,0),(0,0,0),40,.1),three=((-80,50,3),(0,-20,9.4),50,.0),aft=((-72,-102,17),(0,-24,9.4),50,.0),below=((-40,40,-16),(0,-12,7),60,.0))")
    Q_=rq_(Q_,"    if v in('cut','cutb'):","""    if v=='side':
        c.type='ORTHO';c.ortho_scale=170.;co.location=(-200,-53,12);co.rotation_euler=(rad(90),0,rad(-90));c.clip_end=400;S.render.film_transparent=True;S.render.resolution_y=int(X*40/170);own=set(OBJ)|set(WHO)
        for o in bpy.data.objects:
            if o.type=='MESH' and o not in own:o.hide_render=True
    if v in('cut','cutb'):""")
    return Q_
if LUX:
    Q_=rq_(Q_,"return lux(s)","return tall2(lux(s))");Q_=rq_(Q_,"exec(compile(P_,'plan_one','exec'))","P_=fit(P_);exec(compile(P_,'plan_one','exec'))");exec(compile(Q_,'plan_lux','exec'))
else:exec(compile(fit(Q_),'plan_one','exec'))
