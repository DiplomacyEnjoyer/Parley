# Map room, saloon and both balconies as one design (the owner, 2027-01-02, 18:36 UTC: "like someone actually designed this as like a luxury evil airship", judged from the front).
# One order of white and gilt columns runs through both floors, in line with the row that carries the front balcony. From every column a peacock's tail opens under the beam: gilt ribs on
# dark enamel, each ending in an eye, the same eye as on the wallpaper. PART9=top (glazed mahogany screen only upstairs, columns below), bottom (only downstairs), both.
# Run by partition9.py, which has made the beam and the sides of the ship. Real metres: x starboard, y to the bow, z up.
mat('enam9',(.006,.050,.056),.28);mat('eyeg9',(.010,.16,.15),.25);mat('eyen9',(.006,.012,.085),.22)
COLX=(-6.05,-4.15,4.15,6.05);SCREEN={'top':(0,1),'bottom':(1,0),'both':(1,1)}[PK]
def eye9(x,z,r,ang=pi/2,sd=1,d=.0,k=10):   # ang: the way the feather points, in the plane of the screen
    u=(cos(ang),sin(ang));w=(-u[1],u[0]);P=lambda a,b,o:(x+u[0]*a+w[0]*b,PY+sd*(d+o),z+u[1]*a+w[1]*b)
    for q,o,m,e,k in((1.0,.010,'gilt',0,k),(.78,.016,'eyeg9',0,k-2),(.50,.022,'eyen9',-.10,k-4),(.17,.028,'gilt',.16,4)):
        V=[P(r*(1.28*q*cos(t)+e),r*q*.92*sin(t),o) for t in np.linspace(0,2*pi,k+1)[:-1]];F=tuple(range(k));reg(new('eye9',V,[F if sd*1<0 else F[::-1]]),m,smooth=False)
def tail9(x,s,a,z0,z1,n,d=.05,back=True):   # from the column at x towards s: a wide and z1-z0 high, its lower edge a quarter of an ellipse
    h=z1-z0;T_=np.linspace(0,pi/2,11);ed=[(x+s*a*(1-cos(t)),z0+h*sin(t)) for t in T_]
    for sd in(-1,1):
        V=[(X,PY+sd*d,Z) for X,Z in ed]+[(X,PY+sd*d,z1) for X,_ in ed];reg(new('tail9',V,[(i,i+1,12+i,11+i) for i in range(10)]),'enam9',smooth=False);tube([(X,PY+sd*(d+.008),Z) for X,Z in ed],.020,'gilt',4)
        for i in range(1,n if back or sd>0 else 1):
            A=a*(i/n)**1.15;u1=.93 if i%2 else .74;C=lambda u:(x+s*A*(1-cos(u*pi/2)),z0+h*(.04*(n-i)/n)+h*sin(u*pi/2)*.97)
            tube([(*(lambda q:(q[0],PY+sd*(d+.006),q[1]))(C(u)),) for u in np.linspace(.12,u1,5)],.0075,'gilt',3)
            if 1:p,q=C(u1),C(u1-.06);eye9(p[0],p[1]-.02,min(.062,.030+.05*a),math.atan2(p[1]-q[1],p[0]-q[0]),sd,d)
    reg(new('tsof9',[(X,PY+sd*d,Z) for X,Z in ed for sd in(-1,1)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(10)]),'mahog2')
def fan9(c,a,h,z0,n,d=.03,ring=True):   # a whole tail, spread over a door: half an ellipse from z0
    for sd in(-1,1):
        for i in range(n+1):
            t=pi*i/n;L=1. if i%2==0 else .76;e=(c+a*L*cos(t)*.97,z0+h*L*sin(t)*.95+.03);o=(c+.20*cos(t),z0+.15*sin(t)+.03);tube([(o[0],PY+sd*d,o[1]),(e[0],PY+sd*d,e[1])],.009,'gilt',3)
            if 0<i<n:eye9(e[0],e[1]-.01,.060 if L==1. else .048,math.atan2(e[1]-o[1],e[0]-o[0]),sd,d)
        tube([(c+a*cos(t),PY+sd*d,z0+h*sin(t)) for t in np.linspace(0,pi,37)],.020,'gilt',4);eye9(c,z0+.13,.125,pi/2,sd,d+.01,18)
def cornice9(z0,z1,w,d=.15):   # cream with gilt beads and eyes, as on the edge of the front balcony
    bx(-w,w,z0,z1,'upper2',d)
    for sd in(-1,1):
        for z in(z0+.012,z1-.02):tube([(-w,PY+sd*(d+.004),z),(w,PY+sd*(d+.004),z)],.018,'gilt',3)
        for i in range(-7,8):
            if abs(i*.86)<w-.2:eye9(i*.86,(z0+z1)/2,.078,pi/2,sd,d,10)
def col9(x,y,z0,z1,r=.085):   # the ship's column (colu in plan_lux.py) with twelve sides
    L_(Tr(x,y,z0),[(r*2.1,0),(r*2.1,.07),(r*1.5,.14),(r,.22),(r*.8,z1-z0-.42)],'upper2',12);L_(Tr(x,y,z1-.42),[(r*.85,0),(r*1.25,.03),(r*1.0,.08),(r*1.5,.24),(r*2.4,.42)],'gilt',12)
def storey9(z0,z1,screen,wall):
    h=1.02;zs=z1-h
    for s in(-1,1):
        for x in(4.15,6.05):col9(s*x,PY,z0,z1)
        for x,q,a,n in((4.15,-1,1.95,8),(4.15,1,.94,4),(6.05,-1,.94,4),(6.05,1,wall-6.05,3)):tail9(s*x,s*q,a,zs,z1,n)
    if not screen:return
    op=2.20;D=z0+2.42
    for s in(-1,1):
        post9(s*op,z0,z1,.065,'mahog2',.075)
        for xa,xb in((op+.065,4.07),(4.23,5.97),(6.13,wall)):
            a,b=sorted((s*xa,s*xb));bx(a,b,z0,z0+.86,'mahog',.045);bx(a,b,z0+.86,z0+.91,'mahog2',.075);bx(a,b,z0,z0+.12,'mahog2',.06);n=max(1,round((b-a)/.85));w=(b-a)/n
            for i in range(n):
                p,q=a+w*i+.09,a+w*(i+1)-.09;bx(p,q,z0+.20,z0+.78,'mahog2',.058);frame9(p+.05,q-.05,z0+.25,z0+.73,'gilt',.008,.062)
                if i:bx(a+w*i-.022,a+w*i+.022,z0+.91,z1,'mahog2',.035)
            reg(new('p9g',[(a,PY,z0+.91),(b,PY,z0+.91),(b,PY,z1),(a,PY,z1)],[(0,1,2,3)]),'glass9',smooth=False);bx(a,b,zs-.03,zs+.03,'mahog2',.04)
            for i in range(n):frame9(a+w*i+.05,a+w*(i+1)-.05,z0+.97,zs-.08,'gilt',.008,.012)
        [leaf9(s*(op-.05)-s*k*.11,90-s*(9-15*k),.92,z0,D,'glass') for k in(0,1)]
    if z0>1:   # upstairs nothing of the map hangs behind it: a whole tail stands over the doors
        bx(-op,op,D,D+.07,'mahog2',.06);fan9(0,op-.10,z1-D-.10,D+.07,14);reg(new('p9g',[(-op,PY,D+.07),(op,PY,D+.07),(op,PY,z1),(-op,PY,z1)],[(0,1,2,3)]),'glass9',smooth=False)
part('lower');cornice9(H1-.30,H1,6.72);storey9(0,H1-.30,SCREEN[0],6.72)
part('upper');cornice9(H2-.22,H2-.02,6.72,.12);storey9(F2,H2-.22,SCREEN[1],6.72)
# a peacock in gilt in the middle of each balcony's rail, its tail spread: what one sees first from the bow, and from the saloon
def crest9(y,sd,w=1.25):
    global PY
    keep=PY;PY=y
    try:
        z=F2+.07;H_=.88
        for o in list(GRP['upper']):   # open gilt work in place of the balusters: the table is seen through it from the balcony
            if o.type=='MESH' and mat0(o)=='gilt':
                lo,hi=bb(o)
                if lo[0]>-w*1.06 and hi[0]<w*1.06 and hi[0]-lo[0]<.3 and abs((lo[1]+hi[1])/2-y)<.45 and lo[2]>F2-.02 and hi[2]<5.0:GRP['upper'].remove(o);OBJ.remove(o) if o in OBJ else 0;bpy.data.objects.remove(o)
        for r_,q_ in((1.06,.022),(.30,.014)):tube([(w*r_*cos(t),PY,z+H_*r_*.99*sin(t)) for t in np.linspace(0,pi,33)],q_,'gilt',5)
        for i in range(15):
            t=pi*(.03+.94*i/14);L=1. if i%2==0 else .70;e=(w*L*cos(t)*.93,z+H_*.93*L*sin(t))
            for o_ in(-1,1):tube([(0,PY+o_*.008,z+.04),(e[0],PY+o_*.008,e[1])],.011,'gilt',3);eye9(e[0],e[1],.082 if L==1. else .062,math.atan2(e[1]-z,e[0]),o_,.004)
        put(L_(I4,[(0,0),(.05,.03),(.085,.14),(.075,.24),(.035,.36),(.026,.46),(.040,.50),(.040,.55),(0,.60)],'gilt',14),Tr(0,PY+sd*.08,z));[tube([(0,PY+sd*.08,z+.58),(k*.03,PY+sd*.08,z+.68)],.006,'gilt',3) for k in(-1,0,1)]
    finally:PY=keep
crest9(-2.72,1)
# the row of columns under the front balcony gets the same tails, towards the bow
for k in('upper','lower'):
    for o in list(GRP[k]):
        if o.type=='MESH' and (o.name.startswith('spandrel') or o.name.startswith('soff') or mat0(o)=='gilt'):
            lo,hi=bb(o)
            if lo[1]>-4.36 and hi[1]<-3.96 and hi[2]<3.72 and lo[2]>3.0 and not(hi[0]-lo[0]<.45 and min(abs((lo[0]+hi[0])/2-c) for c in COLX)<.05):GRP[k].remove(o);OBJ.remove(o) if o in OBJ else 0;bpy.data.objects.remove(o)
part('lower');_k=PY;PY=-4.15
for s in(-1,1):
    for x,q,a,n in((4.15,-1,1.95,8),(4.15,1,.94,4),(6.05,-1,.94,4)):tail9(s*x,s*q,a,2.74,3.64,n,back=False)
bx(-6.1,6.1,3.60,3.68,'upper2',.06,PY);[tube([(-6.1,PY+d_,3.60),(6.1,PY+d_,3.60)],.014,'gilt',4) for d_ in(-.065,.065)];PY=_k
# the same parquet on both balconies, because they are one room now
for o in list(GRP['upper']):
    if o.type=='MESH' and mat0(o)=='ash':
        lo,hi=bb(o)
        if hi[2]<F2+.05 and lo[2]>3.5 and hi[1]>-6.6 and hi[0]-lo[0]>3:o.data=o.data.copy();o.data.materials.clear();plain_(o);print('BALCONY FLOOR',[round(v,2) for v in(*lo,*hi)],mat0(o),len(o.data.materials))
# the bosses on the edge of the balcony become eyes
n_e=0
for k in('upper','lower'):
    for o in list(GRP[k]):
        if o.type=='MESH' and mat0(o)=='gilt':
            lo,hi=bb(o);c=[(l+h)/2 for l,h in zip(lo,hi)]
            if 3.5<c[2]<3.95 and max(h-l for l,h in zip(lo,hi))<.2 and -3.9<c[1]<-2.5:
                n_e+=1;g=c[0]/5.;nn=Vector((g*.55,1,0)).normalized();tt=Vector((-nn.y,nn.x,0));r=.085
                for q_,o_,m_ in((1.,.05,'gilt'),(.78,.056,'eyeg9'),(.5,.062,'eyen9'),(.18,.068,'gilt')):
                    reg(new('boss9',[tuple(Vector(c)+nn*o_+tt*(r*.92*q_*cos(t))+Vector((0,0,r*1.25*q_*sin(t)+(.1*r if q_<.6 else 0)))) for t in np.linspace(0,2*pi,11)[:-1]],[tuple(range(10))[::-1]]),m_,smooth=False)
print('EYES',n_e)
# the closed piece beside each stair, where the ship grows wider: wallpaper over mahogany, like the walls behind
for s in(-1,1):
    a,b=sorted((s*6.60,s*7.30));yy=PY+.066;quad([(b,yy,1.02),(a,yy,1.02),(a,yy,3.55),(b,yy,3.55)],'silk_',[(0,.4),(.27,.4),(.27,1.37),(0,1.37)])
    for z0_,z1_ in((1.02,3.55),(.24,.84)):p=[(a+.03,yy+.006,z0_),(b-.03,yy+.006,z0_),(b-.03,yy+.006,z1_),(a+.03,yy+.006,z1_)];[tube([p[i],p[(i+1)%4]],.014,'gilt',4) for i in range(4)]
# ---- the second way up: a straight stair in the after starboard corner of the saloon, from the floor to the landing
if os.environ.get('STAIR9','1')=='1':
    SX0,SX1,SY0,SY1,NR=3.70,4.78,-15.5,-21.3,22;RH,TR=F2/NR,(SY0-SY1)/(NR-1)
    def cut_box(k,lo_,hi_):
        for o in list(GRP[k]):
            if o.type!='MESH':continue
            M_=o.matrix_world;kill=[f for f in o.data.polygons if all(a<=c<=b for a,c,b in zip(lo_,M_@f.center,hi_))]
            if kill:
                import bmesh;b=bmesh.new();b.from_mesh(o.data if o.data.users==1 else o.data.copy());b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.faces[f.index] for f in kill],context='FACES');me=o.data.copy();b.to_mesh(me);o.data=me
    for k in('upper','lower'):cut_box(k,(2.80,-21.62,F2+.01),(4.94,-21.20,6.95))
    part('lower')
    for i in range(NR-1):
        y=SY0-i*TR;z=(i+1)*RH;quad9=lambda V,m:reg(new('st9',V,[(0,1,2,3)]),m,smooth=False)
        quad9([(SX0,y+.03,z),(SX1,y+.03,z),(SX1,y-TR,z),(SX0,y-TR,z)][::-1],'mahog2');quad9([(SX0,y,z-RH),(SX1,y,z-RH),(SX1,y,z),(SX0,y,z)],'upper2');tube([(SX0,y+.03,z-.012),(SX1,y+.03,z-.012)],.014,'gilt',4)
        quad9([(SX0+.22,y+.034,z+.004),(SX1-.22,y+.034,z+.004),(SX1-.22,y-TR,z+.004),(SX0+.22,y-TR,z+.004)][::-1],'rugg')
    for x in(SX0,SX1):
        V=[];n=12
        for j in range(n+1):t=j/n;y=SY0+.05+(SY1-SY0-.05)*t;z=F2*t;V+=[(x,y,max(0,z-.30)),(x,y,min(F2,z+.20))]
        for o_ in(-.03,.03):reg(new('str9',[(a+o_,b,c) for a,b,c in V],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)]),'upper2',smooth=False)
        tube([(x-.035*(1 if x==SX0 else -1),b,c) for a,b,c in V[1::2]],.016,'gilt',5)
        P=[(x,SY0-.10+(SY1-SY0+.10)*t,max(.0,F2*t)+.20) for t in np.linspace(0,1,12)];balu(P[:] if x==SX0 else P[:9],.86,.27)
        post9_=L_(Tr(x,SY0+.06,0),[(0,0),(.075,0),(.075,.08),(.045,.14),(.040,.95),(.07,1.0),(.07,1.06),(.03,1.10),(.06,1.16),(.06,1.22),(0,1.28)],'gilt',14)
    reg(new('sof9',[(SX0,SY0-.25,.0),(SX1,SY0-.25,.0),(SX1,SY1,F2-.30),(SX0,SY1,F2-.30)],[(0,1,2,3)]),'upper2',smooth=False)
    part('upper');PYk=PY
    for x0,x1 in((2.93,3.58),):   # what is left of the wall beside the map
        reg(new('w9',[(x0,-21.36,F2),(x1,-21.36,F2),(x1,-21.36,6.9),(x0,-21.36,6.9)],[(0,1,2,3)]),'mahog',smooth=False)
    for a,b in((2.96,3.52),(-4.68,-2.98)):
        quad([(a,-21.27,F2+.98),(b,-21.27,F2+.98),(b,-21.27,6.60),(a,-21.27,6.60)],'silk_',[(a/2.6,0),(b/2.6,0),(b/2.6,.64),(a/2.6,.64)]);p=[(a,-21.262,F2+.98),(b,-21.262,F2+.98),(b,-21.262,6.60),(a,-21.262,6.60)];[tube([p[i],p[(i+1)%4]],.016,'gilt',4) for i in range(4)]
    for x in(3.62,4.86):bx(x-.05,x+.05,F2,6.35,'mahog2',.09,-21.38)
    bx(3.54,4.94,6.30,6.95,'mahog',.06,-21.38);tube([(3.54,-21.28,6.32),(4.94,-21.28,6.32)],.022,'gilt',5)
part(None);print('HALL9',PK,flush=True)
