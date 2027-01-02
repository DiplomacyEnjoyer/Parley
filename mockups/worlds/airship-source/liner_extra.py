# Optional places that only an airship would have (run by liner.py; seen only in their own pictures and in VIEW=outx):
# the bridge, the smoking room, the cloud car, the aeroplane on its hook, the nose room. Nothing here changes the ship itself.
for _n,_c0,_r0 in(('creamc',(.84,.80,.70),.7),('steel',(.45,.46,.48),.4),('wicker',(.42,.27,.13),.8),('velvet',(.03,.12,.09),.9),('wine',(.25,.02,.03),.3),('silk',(.80,.72,.55),.6)):
    if _n not in MATS:mat(_n,_c0,_r0);print('made',_n)
_x0=len(OBJ);XV=dict(bridge=[],smoke=[],cloud=[],plane=[],nose=[])
def boardw(n,P_):  # the live flat map, given in ship coordinates
    k=set(bpy.data.objects);board([tuple(p) for p in P_]);q=[o for o in bpy.data.objects if o not in k];XV[n]+=[o for o in q if o not in OBJ]
class part:
    def __init__(s,n):s.n=n
    def __enter__(s):s.k=len(OBJ)
    def __exit__(s,*a):XV[s.n]+=OBJ[s.k:]
def wheel(M,r,n=8):  # a steering wheel in M's xz plane
    put(tube([(r*cos(t),0,r*sin(t)) for t in np.linspace(0,2*pi,33)],.028,'smoked',7),M);put(tube([(r*.93*cos(t),0,r*.93*sin(t)) for t in np.linspace(0,2*pi,33)],.010,'brass',5),M);L_(M@Rx(90),[(.075,-.05),(.075,.05),(0,.06)],'brass',16)
    for k in range(n):a=2*pi*k/n;put(tube([(.06*cos(a),0,.06*sin(a)),(r*cos(a),0,r*sin(a)),((r+.13)*cos(a),0,(r+.13)*sin(a))],.016,'smoked',5),M)
def dialface(M,r,ink=True):L_(M,[(0,0),(r,0),(r,.03),(r*.9,.045)],'brass',24);L_(M,[(r*.9,.04),(0,.04)],'creamc',24);put(tube([(0,0,.05),(r*.6,r*.4,.05)],.008,'smoked',4),M);[put(tube([(r*.68*cos(a),r*.68*sin(a),.045),(r*.82*cos(a),r*.82*sin(a),.045)],.005,'smoked',4),M) for a in np.linspace(-.6,pi+.6,11)]
def bars(P_,z0,m='brass'):tube([Vector((x,y,z0+.95)) for x,y in P_],.03,m,6);tube([Vector((x,y,z0+.5)) for x,y in P_],.012,m,5);[tube([(x,y,z0),(x,y,z0+.95)],.015,m,5) for x,y in P_]
def easel(M,w=1.5):boardw('nose',[M@Vector(p) for p in((-w/2,0,.95),(w/2,0,.95),(w/2,0,.95+w*.88),(-w/2,0,.95+w*.88))]);B_(M,-w/2-.05,w/2+.05,.008,.05,.90,1.0+w*.88,'smoked',bev=0)
# ---------------- the bridge: a glazed wheelhouse above the foredeck, higher than the eaves, so nobody at the war table looks at it
def wheelhouse():
    z=1.0*0;w=1.75;f=[(w,0),(w,1.3),(w,2.6),(w,3.9),(1.6,4.9),(1.12,5.7),(.42,6.1),(-.42,6.1),(-1.12,5.7),(-1.6,4.9),(-w,3.9),(-w,2.6),(-w,1.3),(-w,0)]
    slab(f,-.10,0,'deckp',0);t=windows(f,2.35,.42,sill=.80,bars=(.55,),frames=30)
    V=[];n=len(f);N=normals(f)
    for k,(u,zz) in enumerate(((1.04,-.10),(.98,-.42),(.72,-.80),(.30,-1.02))):V+=[(x*u,2.7+(y-2.7)*(u*.9+.1),zz) for x,y in f]
    reg(new('belly',V,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)]+[tuple(range(3*n,4*n))]),'cream3')
    q=[tuple(p) for p in t];reg(new('roofin',q+[(0,2.6,2.62)],[(i,(i+1)%n,n) for i in range(n)]),'sail',smooth=False);[tube([p,(0,2.6,2.60)],.02,'alu',4) for p in q[::1]]
    B_(I4,-w,-.42,-.05,-.01,0,2.35,'sail',bev=0);B_(I4,.42,w,-.05,-.01,0,2.35,'sail',bev=0);B_(I4,-w-.4,w+.4,-.05,-.01,2.05,2.5,'sail',bev=0);tube([(-.42,0,0),(-.42,0,2.05),(.42,0,2.05),(.42,0,0)],.03,'brass',6)
    wheel(Tr(0,4.55,1.12),.52);tube([(0,4.62,1.12),(0,4.9,.95),(0,4.9,0)],.05,'brass',8)
    L_(Tr(0,5.35,0),[(.16,0),(.11,.1),(.10,.8),(.17,.92),(.17,1.0),(.14,1.10),(.06,1.17),(0,1.18)],'brass',22)  # compass
    wheel(Tr(-1.28,2.75,1.10)@Rz(90),.46);tube([(-1.36,2.75,1.1),(-1.6,2.75,1.0),(-1.6,2.75,0)],.045,'brass',8)   # height
    [dialface(Tr(-1.60,2.05+.36*k,1.62)@Ry(90),.13) for k in range(0,4) if k!=2]
    for y in(4.35,):L_(Tr(1.18,y,0),[(.20,0),(.09,.06),(.07,.82)],'brass',18);dialface(Tr(1.18-.09,y,1.05)@Ry(-90),.20);L_(Tr(1.10,y,1.05)@Ry(90),[(.21,0),(.21,.16),(0,.16)],'brass',24);tube([(1.02,y,1.05),(1.0,y-.05,1.36)],.018,'smoked',5)   # engine telegraph
    for k in range(4):tube([(1.62,.55+.17*k,0),(1.62,.55+.17*k,1.35),(1.50,.55+.17*k,1.47)],.025,'brass',6);L_(Tr(1.50,.55+.17*k,1.47)@Ry(-55),[(.026,0),(.06,.10)],'brass',12)  # speaking tubes
    for k in range(7):y=1.55+.20*k;tube([(-.62,y,2.52),(-.62,y,2.10)],.006,'smoked',4);L_(Tr(-.62,y,2.02),[(0,0),(.028,.02),(.02,.08),(0,.09)],'p%d'%(k+1),10)  # seven ballast pulls
    tube([(-.62,1.4,2.5),(-.62,2.9,2.5)],.02,'brass',5)
    B_(I4,.70,1.68,1.5,3.3,.86,.92,'smoked',bev=.01);[B_(I4,x-.03,x+.03,y-.03,y+.03,0,.86,'smoked',bev=0) for x in(.76,1.62) for y in(1.6,3.2)];boardw('bridge',[Vector((0,13.4,6.05))+Vector(p) for p in((.76,1.55,.925),(1.62,1.55,.925),(1.62,3.25,.925),(.76,3.25,.925))])
    L_(Tr(1.45,3.12,.92),[(.09,0),(.09,.02),(.012,.03),(.012,.26),(.09,.27),(.05,.38),(0,.39)],'brass',14)
with part('bridge'):
    moved(wheelhouse,Vector((0,13.4,6.05)))
    for x,y in((-1.9,13.6),(1.9,13.6),(-1.9,17.2),(1.9,17.2)):girder((x,y,8.45),(x*1.25,y,hzz(x*1.25,y)+.3),(0,.22,0),.22)
    V=[]
    for x,y in((-1.95,13.4),(1.95,13.4),(1.95,17.4),(1.2,19.3),(0,19.7),(-1.2,19.3),(-1.95,17.4)):V+=[(x,y,8.42),(x*1.35,y+.5,hzz(x*1.35,y+.5)+.5)]
    reg(new('neckb',V,[(2*i,2*((i+1)%7),2*((i+1)%7)+1,2*i+1) for i in range(7)]),'hullc',smooth=False)
    tube([(.0,13.0,6.05),(0,11.6,6.35)],.03,'alu',5);light((0,16,8.3),18,(1,.88,.7),.3)
    who('russia:lean',-.05,17.35,6.05,(0,30));who('england:point',.85,17.0,6.05,(1.5,30))
# ---------------- the smoking room, let into the bottom of the hull behind the bathhouse: over-pressure, double door, one lighter on a chain
SZ=7.55;SY=-60.
def smoke():
    a,b,l,h=-3.3,3.3,-2.7,2.45
    B_(I4,l,1.55,a,b,-.12,0,'ash',bev=0);slab([(-2.3,a+.7),(1.1,a+.7),(1.1,b-.5),(-2.3,b-.5)],0,.012,'velvet',0)
    B_(I4,l-.06,l,a,b,0,h,'paperb',bev=0);B_(I4,l,l+.03,a,b,0,1.0,'ash',bev=0);tube([(l+.04,a,1.0),(l+.04,b,1.0)],.02,'smoked',5)
    B_(I4,l,4.3,a-.06,a,-1.0,h,'paperb',bev=0);B_(I4,l,1.5,a,a+.03,0,1.0,'ash',bev=0);B_(I4,l,4.3,b,b+.06,-1.0,h,'paperb',bev=0);B_(I4,l,1.5,b-.03,b,0,1.0,'ash',bev=0)
    [B_(I4,l+.0,l+.035,y,y+.05,1.0,h,'ash',bev=0) for y in np.arange(a+1.05,b,1.1)]
    B_(I4,l-.05,4.4,a,b,h,h+.05,'sail',bev=0);[girder((l,y,h-.02),(3.9,y,h-.02),(0,0,-.20),.18,r=.014) for y in(-2.2,0,2.2)]
    # the sloping glass in the skin of the hull: one leans on the rail and looks straight down
    A=[(1.62,-.80),(3.35,-.42),(4.25,1.0)]
    for y in np.linspace(a,b,7):tube([(x,y,z) for x,z in A],.024,'alu',5)
    for x,z in((1.62,-.8),(2.48,-.61),(3.35,-.42),(3.8,.29),(4.25,1.0)):tube([(x,a,z),(x,b,z)],.024,'alu',5)
    B_(I4,1.55,1.62,a,b,-.82,0,'ash',bev=0);B_(I4,4.22,4.28,a,b,1.0,h,'sail',bev=0);bars([(1.50,y) for y in np.linspace(a+.05,b-.05,6)],0)
    # the double door, seen from inside: one door with a round window, a cell for one, and the second door
    for y,m in((b-.05,'leatherg'),):
        x=-1.35;B_(I4,x-.46,x+.46,y-.04,y,0,2.02,'smoked',bev=0);B_(I4,x-.40,x+.40,y-.07,y-.04,.12,1.12,m,bev=.02);L_(Tr(x,y-.04,1.55)@Rx(90),[(.17,0),(.17,.03),(.21,.03),(.21,0)],'brass',24);L_(Tr(x,y-.04,1.55)@Rx(90),[(.17,.01),(0,.01)],'lampw',20);wheel(Tr(x+.30,y-.13,1.08),.11,4)
    dialface(Tr(-.45,b-.03,1.62)@Rx(90),.17);tube([(-.45,b-.05,1.8),(-.45,b-.05,2.4)],.02,'copper',6)   # the pressure in the room
    # the bar
    B_(I4,.05,1.40,b-.62,b-.04,0,1.02,'ash',bev=0);B_(I4,.0,1.45,b-.68,b,1.02,1.07,'smoked',bev=.01);[tube([(.1,b-.70,z),(1.4,b-.70,z)],.018,'brass',5) for z in(.16,)]
    B_(I4,.05,1.4,b-.18,b,1.50,1.53,'smoked',bev=0)
    for k in range(7):L_(Tr(.17+.18*k,b-.10,1.53),[(0,0),(.04,0),(.04,.17),(.014,.22),(.014,.29),(0,.29)],('leatherg','win2','citrus','wine','leatherg','cream3','smoked')[k],10)
    for k in range(3):L_(Tr(.4+.25*k,b-.45,1.07),[(0,0),(.034,.002),(.004,.01),(.004,.08),(.05,.14),(.046,.14),(0,.09)],'china',10)
    # the chairs, the table and the lighter
    for x,y,a_ in((-1.75,-2.2,-35),(-1.95,.6,-105),(.45,-2.35,35)):armch(Tr(x,y,0)@Rz(a_),'leatherg')
    L_(Tr(-.75,-1.0,0),[(.26,0),(.05,.05),(.04,.50),(.40,.53),(.40,.56),(0,.56)],'copper',26);L_(Tr(-.75,-1.0,.56),[(.08,0),(.11,.03),(.09,.03),(.07,.012),(0,.012)],'brass',16)
    L_(Tr(-.52,-.86,.56),[(.035,0),(.035,.10),(.02,.12),(0,.12)],'brass',12);tube([(-.52,-.86,.66),(-.55,-.9,1.25),(-.75,-1.0,h-.02)],.007,'brass',4)
    boardw('smoke',[Vector((l+.045,SY+y,SZ+z)) for y,z in((-.95,1.12),(-2.25,1.12),(-2.25,2.26),(-.95,2.26))])
    globe(-.75,-1.0,1.95,.12,top=h);globe(-.4,1.6,1.95,.12,top=h)
mat('paperb',(.045,.095,.13),.8);mat('lampw',(.9,.75,.45),.4,.6)
with part('smoke'):
    moved(smoke,Vector((0,SY,SZ)));light((-.75,SY-1.,SZ+1.75),45,(1,.80,.55),.3);light((-.4,SY+1.6,SZ+1.75),45,(1,.80,.55),.3);light((-.6,SY-2.4,SZ+2.3),25,(1,.85,.65),1.)
    who('turkey:sitBack',-1.95,SY+.6,SZ,(-.7,SY-.6),seat=.46);who('austria:relax',.9,SY+.75,SZ,(4,SY+.1));who('italy:welcome',.75,SY-.55,SZ,(.9,SY+.8))
# ---------------- the cloud car: a little streamlined car on a cable, deep under the ship, with a telephone
CC=Vector((-12.2,-78.,-13.0))
def cloudcar():
    n=30;k=24;pr=lambda t:1.02*(max(0,1-abs((t-.40)/(.40 if t<.40 else .60))**(2.4 if t<.40 else 1.9)))**(.62 if t<.4 else .9);L=6.4;V=[];F=[]
    for i in range(k+1):
        t=i/k;R=max(pr(t),.012)
        for j in range(n):a=2*pi*j/n;V.append((R*sin(a),L*(.40-t),-R*cos(a)*1.05))
    for i in range(k):
        for j in range(n):
            a=(j+.5)*2*pi/n;up=-cos(a);t=(i+.5)/k
            if up>.52 and .20<t<.64:continue
            F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    reg(new('ccar',V,F),'hullc');[tube([Vector(V[i*n+j])*1.006 for i in range(k+1) if not(.2<i/k<.64 and -cos(2*pi*j/n)>.5)] ,.012,'alu',4) for j in range(0,n,3) if -cos(2*pi*j/n)<=.5]
    e0,e1=L*(.4-.208),L*(.4-.625);w=.86;zr=.60;tube([(-w,y,zr) for y in(e1+.0,e0)]+[(-w*.6,e0+.12,zr),(w*.6,e0+.12,zr)]+[(w,y,zr) for y in(e0,e1)]+[(w*.6,e1-.12,zr),(-w*.6,e1-.12,zr),(-w,e1,zr)],.05,'leather',8)
    B_(I4,-.62,.62,e1,e0,-.50,-.46,'ash',bev=0)
    for s,rz in(((0,1.0),180),((0,-.98),0)):chairb(Tr(s[0],s[1],-.46)@Rz(rz),'ebony','wicker')
    B_(I4,-.40,.40,-.24,.24,.24,.27,'smoked',bev=.01);boardw('cloud',[CC+Vector(p) for p in((-.36,-.21,.274),(.36,-.21,.274),(.36,.21,.274),(-.36,.21,.274))]);tube([(0,0,-.46),(0,0,.24)],.03,'brass',6)
    L_(Tr(.52,.1,.16)@Ry(0),[(.0,0),(.07,0),(.07,.10),(.02,.13),(.02,.24),(.05,.27),(0,.27)],'smoked',12);tube([(.52,.1,.41),(.6,.0,.47),(.60,-.1,.41)],.02,'brass',5)
    for a in(0,90,180,270):M=Tr(0,-3.1,0)@Ry(a);put(reg(new('ccf',[(0,.75,.18),(0,-.55,.10),(0,-.65,.95),(0,-.15,.95)],[(0,1,2,3)]),'hullg',smooth=False),M)
    for x in(-.8,.8):
        for y in(e0-.1,e1+.1):tube([(x,y,zr),(0,-.15,2.9)],.012,'steel',4)
    L_(Tr(0,-.15,2.9),[(0,-.10),(.07,0),(0,.1)],'brass',12);L_(Tr(0,-.15,2.30),[(0,-.1),(.08,-.07),(.09,.03),(.03,.10),(0,.10)],'lamp',12)
mat('steel2',(.25,.25,.27),.4)
with part('cloud'):
    moved(cloudcar,CC);tube([CC+Vector((0,-.15,2.9)),Vector((-4.5,-74,hzz(4.5,-74)+.2))],.022,'steel',5)
    who('france:sitTalk',CC.x,CC.y+1.0,CC.z-.46,tuple(CC)[:2],seat=.47);who('germany:table' if 0 else 'russia:lapel',0,0,-900) if 0 else None;who('italy:sitBack',CC.x,CC.y-.98,CC.z-.46,tuple(CC)[:2],seat=.47)
# ---------------- the aeroplane on its hook: canvas and ash, two seats side by side
PL=Vector((0,-58.4,.35))
def plane():
    sec=[(-1.05,1.55,.62,.62),(0,1.1,.62,.62),(1.4,-.9,.56,.52),(3.0,-4.9,.12,.16)]  # x half breadth, height
    st=[(1.75,.56,.46),(.75,.62,.52),(-.55,.60,.50),(-1.9,.42,.40),(-3.3,.27,.28),(-4.9,.10,.16)]
    C=lambda s,t:[Vector((sx*s[1],s[0],sz*s[2])) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))]
    for a,b in zip(st,st[1:]):
        A,B=C(a,0),C(b,0);[tube([p,q],.030,'ash',5) for p,q in zip(A,B)]
        if a[0]<-.4:
            for i in range(4):tube([A[i],B[(i+1)%4]],.006,'steel',3);tube([B[i],B[(i+1)%4]],.02,'ash',4)
    for a,b in((st[0],st[1]),(st[1],st[2])):
        A,B=C(a,0),C(b,0);[reg(new('skin',[A[i],A[j],B[j],B[i]],[(0,1,2,3)]),'sail',smooth=False) for i,j in((0,1),(1,2),(3,0))]
    A=C(st[0],0);B=C(st[1],0);reg(new('cowl',A+[Vector((0,2.0,0))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]),'copper',smooth=False);reg(new('hood',[A[3],A[2],B[2],B[3]],[(0,1,2,3)]),'copper',smooth=False)
    for i in range(5):a=2*pi*i/5+pi/2;L_(Tr(0,1.95,0)@Ry(math.degrees(a))@Tr(0,0,.16),[(.10,0),(.12,.05),(.12,.36),(.06,.42),(0,.42)],'steel2',10)
    prop(Tr(0,2.28,0)@Rx(90)@Rz(25),1.25,'smoked')
    for s in(-1,1):  # cambered wings, ribs, wire bracing
        nx,ny=10,8;V=[]
        for i in range(nx+1):
            x=.62+4.2*i/nx;c0=1.75*(1 if i<nx-1 else .93)
            for j in range(ny+1):u=j/ny;V.append((s*x,1.15-c0*u,.42+.10*(x-.6)/4.2*2+.16*sin(pi*u**.75)-.02))
        F=[(i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1) for i in range(nx) for j in range(ny)];reg(new('wing',V,F),'sail')
        for i in range(nx+1):tube([Vector(V[i*(ny+1)+j])+Vector((0,0,.004)) for j in range(ny+1)],.014,'ash',4)
        for j in(0,2,6,ny):tube([V[i*(ny+1)+j] for i in range(nx+1)],.016,'ash',4)
        for i in(4,8):
            for j in(1,6):tube([(0,.6 if j<3 else -.2,1.45),V[i*(ny+1)+j]],.007,'steel',3);tube([(0,.75,-1.05),V[i*(ny+1)+j]],.007,'steel',3)
        for y in(.75,):tube([(s*.50,.95,-.45),(s*.62,.80,-1.05)],.028,'ash',5);tube([(s*.50,.2,-.45),(s*.62,.70,-1.05)],.028,'ash',5);[put(tube([(0,.30*cos(t),.30*sin(t)) for t in np.linspace(0,2*pi,25)],.035,'black_',6),Tr(s*.74,.75,-1.1))];[put(tube([(0,0,0),(0,.29*cos(t),.29*sin(t))],.006,'steel',3),Tr(s*.74,.75,-1.1)) for t in np.linspace(0,2*pi,13)[:-1]]
    tube([(-.74,.75,-1.1),(.74,.75,-1.1)],.03,'ash',5)
    reg(new('tail',[(-1.35,-4.1,.18),(1.35,-4.1,.18),(1.15,-5.1,.18),(-1.15,-5.1,.18)],[(0,1,2,3)]),'sail',smooth=False);reg(new('rudp',[(0,-4.95,-.45),(0,-5.65,-.35),(0,-5.6,.65),(0,-4.95,.55)],[(0,1,2,3)]),'p5',smooth=False);tube([(0,-4.95,-.5),(0,-4.95,.6)],.02,'ash',5)
    for s in(-1,1):tube([(s*.3,.75,.5),(0,.6,1.45),(s*.3,-.3,.5)],.024,'ash',5)
    B_(I4,-.52,.52,-.62,-.12,-.18,-.08,'leatherg',bev=.03);B_(I4,-.52,.52,-.66,-.56,-.1,.48,'leatherg',bev=.03);wheel(Tr(0,.32,.42),.17,4)
    # the hook and the trapeze
    tube([(0,.1,1.05),(0,.1,1.78),(0,.18,1.88),(0,.28,1.82)],.03,'steel2',6);[tube([(s*.3,.75-.0,.52),(0,.1,1.2),(s*.3,-.3,.52)],.02,'steel2',5) for s in(-1,1)]
    tube([(-.8,.18,1.80),(.8,.18,1.80)],.045,'brass',7)
with part('plane'):
    moved(plane,PL)
    for s in(-1,1):girder((s*.8,PL.y+.18,PL.z+1.8),(s*1.6,PL.y+1.6,hzz(1.6,PL.y+1.6)+.3),(0,.24,0),.22);girder((s*.8,PL.y+.18,PL.z+1.8),(s*1.6,PL.y-2.2,hzz(1.6,PL.y-2.2)+.3),(0,.24,0),.22);tube([(s*.8,PL.y+.18,PL.z+1.8),(-s*1.6,PL.y-2.2,hzz(1.6,PL.y-2.2)+.3)],.012,'steel',4)
    # a landing stage from the stern
    y0,y1=-51.2,PL.y+1.35;B_(I4,-2.5,-1.55,y1+.05,y0+.6,-.08,-.02,'ash',bev=0);B_(I4,-2.5,1.2,y0-.35,y0+.7,-.08,-.02,'ash',bev=0);bars([(-2.45,y) for y in np.linspace(y1+.1,y0+.6,5)],-.02,'alu');[tube([(-2.4,y,-.05),(-2.6,y+.4,hzz(2.6,y)+.3)],.022,'alu',5) for y in(y1+.2,y1+3.2,y0)]
    B_(I4,-1.6,-.66,y1+.05,y1+.95,-.08,-.02,'ash',bev=0)
    who('england:stand',-2.0,PL.y+1.9,-.02,(0,PL.y));who('russia:lapel',-2.0,PL.y+3.3,-.02,(-1.6,PL.y));
    who('turkey:sitBack',.26,PL.y-.36,PL.z-.08,(.26,PL.y+9),seat=0)
# ---------------- the nose room: inside the very tip of the hull, where the girders run together, with the great round window
NF=HZC-2.7
def noseroom():
    Y_=[38.6,41.2,43.8,46.4,48.4,49.7];k=14
    for i in range(k):
        a=2*pi*(i+.5)/k;P_=[Vector(((hr(y)-.28)*sin(a),y,HZC-(hr(y)-.28)*cos(a))) for y in Y_]
        for p,q in zip(P_,P_[1:]):girder(p,q,Vector((-sin(a),0,cos(a)))*.26,.24,r=.018)
    for y in Y_[:-1]:
        P_=[Vector(((hr(y)-.28)*sin(2*pi*(i+.5)/k),y,HZC-(hr(y)-.28)*cos(2*pi*(i+.5)/k))) for i in range(k+1)]
        for p,q in zip(P_,P_[1:]):girder(p,q,(Vector((0,y,HZC))-(p+q)/2).normalized()*.26,.22,r=.016)
        for i in range(k):tube([P_[i],P_[(i+5)%k]],.007,'steel',3) if y==Y_[0] else None
    yr=49.75;R=hr(yr);put(tube([(R*cos(t),yr,HZC+R*sin(t)) for t in np.linspace(0,2*pi,49)],.10,'goldp',8),I4)
    for i in range(16):a=2*pi*i/16;tube([(R*cos(a),yr,HZC+R*sin(a)),(R*.55*cos(a),yr+.62,HZC+R*.55*sin(a)),(.42*cos(a),yr+.98,HZC+.42*sin(a))],.028,'alu',5)
    for f,d in((.55,.62),(.80,.33)):tube([(R*f*cos(t),yr+d,HZC+R*f*sin(t)) for t in np.linspace(0,2*pi,49)],.024,'alu',5)
    L_(Tr(0,yr+.7,HZC)@Rx(-90),[(.44,0),(.44,.36),(.30,.60),(.16,.72),(.16,.95),(0,.95)],'goldp',28)
    f=[(min(2.9,sqrt_(max(.2,(hr(y)-.6)**2-2.7**2))),y) for y in np.linspace(38.6,48.0,9)];P_=[(x,y) for x,y in f]+[(-x,y) for x,y in f[::-1]];slab(P_,NF-.10,NF,'deckp',0);bars([(x-.06,y) for x,y in f]+[(-x+.06,y) for x,y in f[::-1]],NF,'alu')
    reg(new('bag',[],[]),'silk') if 0 else None
    n=40;V=[];F=[]  # the first gas bag, behind the room
    for r_,d in((0,37.9),(2.,37.85),(4.,37.6),(5.6,37.1),(7.0,36.2),(7.9,35.0)):V+=[(r_*cos(2*pi*i/n),d,HZC+r_*sin(2*pi*i/n)) for i in range(n)]
    reg(new('bag',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(5) for i in range(n)]),'silk')
    # winch with the mooring rope, two long benches, the map
    M=Tr(0,45.7,NF);[B_(M,s*.62-.05,s*.62+.05,-.35,.35,0,.85,'keel',bev=.01) for s in(-1,1)];put(tube([(-.8,0,.6),(.8,0,.6)],.04,'brass',7),M);L_(M@Tr(-.55,0,.6)@Ry(90),[(.32,0),(.32,.04),(.2,.05),(.2,1.05),(.32,1.06),(.32,1.10)],'brass',24)
    for q in range(12):put(tube([(-.44+.078*q+.0,.225*cos(t),.6+.225*sin(t)) for t in np.linspace(0,2*pi,17)],.034,'rope',5),M)
    tube([(0,45.9,NF+.8),(0,49.9,HZC-.1)],.03,'rope',6);wheel(M@Tr(.86,0,.6)@Rz(90),.30,6)
    for s in(-1,1):M=Tr(s*2.15,42.2,NF);B_(M,-.26,.26,-1.35,1.35,.40,.47,'leatherg',bev=.03);[B_(M,-.2,.2,y-.03,y+.03,0,.4,'ash',bev=0) for y in(-1.2,0,1.2)]
    easel(Tr(-2.1,45.6,NF)@Rz(62),1.25)
with part('nose'):
    noseroom();who('germany:folded',.95,47.0,NF,(.5,60));who('france:welcome',-.95,46.9,NF,(.3,48.0));light((0,43,HZC+1.5),60,(1,.9,.74),1.2)
def showextra(v):
    for k,q in XV.items():
        for o in q:o.hide_render=not(v in(k,'outx'))
    for o in [ENVN]+CAPO:o.hide_render=v in('nose','outx')
    for o in BANDO:o.hide_render=v=='nose'
    for o in OBJ:
        if o.name.split('.')[0]=='env' and o is not ENVN:o.hide_render=v=='smoke'
