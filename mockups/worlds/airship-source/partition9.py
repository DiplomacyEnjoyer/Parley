# What stands between the map room and the saloon, downstairs and up (the owner, 2027-01-02: it must stay partitioned, perhaps by something other than columns). PART9=glass|gates|curtain|portal
# Run by lux_big.py on the finished, enlarged shapes: the plane y = -6.5 is real metres here. Both sides are seen, so everything is made for both.
PK=os.environ.get('PART9','glass');PY=-6.5;PX=6.9;OUTX=7.42;H1=3.78;F2=3.95;H2=7.05   # ceiling of the lower floor, floor and ceiling of the upper one
mat('velvet9',(.016,.026,.085),.9);mat('glass9',(.80,.86,.86),.05);MATS['glass9'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.10
def bx(x0,x1,z0,z1,m,d=.05,y=PY):
    if x0>x1:x0,x1=x1,x0
    V=[(x,y+s*d,z) for s in(-1,1) for z in(z0,z1) for x in(x0,x1)];reg(new('p9',V,[(0,1,3,2),(5,4,6,7),(1,5,7,3),(4,0,2,6),(2,3,7,6),(4,5,1,0)]),m,smooth=False)
def both(f):[f(s) for s in(-1,1)]
def frame9(x0,x1,z0,z1,m='gilt',r=.012,d=.056):
    for s in(-1,1):
        p=[(x0,PY+s*d,z0),(x1,PY+s*d,z0),(x1,PY+s*d,z1),(x0,PY+s*d,z1)];[tube([p[i],p[(i+1)%4]],r,m,4) for i in range(4)]
def solid9(x0,x1,z0,z1,dado=.95,pw=1.0,low='mahog',up='silk_'):   # a closed piece of wall, dressed like the others
    if x0>x1:x0,x1=x1,x0
    if z1-z0<1.3:dado=0
    if dado:bx(x0,x1,z0,z0+dado,low,.055);bx(x0,x1,z0+dado,z0+dado+.05,'mahog2',.085);bx(x0,x1,z0,z0+.13,'mahog2',.075)
    a=z0+(dado+.05 if dado else 0);bx(x0,x1,a,z1,'mahog',.05);n=max(1,round((x1-x0)/pw));w=(x1-x0)/n
    for i in range(n):
        frame9(x0+w*i+.07,x0+w*(i+1)-.07,a+.08,z1-.08)
        if dado:
            for sd in(-1,1):
                xa,xb=x0+w*i+.07,x0+w*(i+1)-.07;p=[(xa,a+.08),(xb,a+.08),(xb,z1-.08),(xa,z1-.08)];p=p if sd<0 else p[::-1];quad([(x,PY+sd*.053,z) for x,z in p],up,[(sd*x/2.6,z/2.6) for x,z in p])
        if dado:frame9(x0+w*i+.09,x0+w*(i+1)-.09,z0+.22,z0+dado-.10,'mahog2',.014,.06)
def post9(x,z0,z1,w=.09,m='mahog2',d=.10):bx(x-w,x+w,z0,z1,m,d);bx(x-w-.03,x+w+.03,z0,z0+.16,m,d+.03);bx(x-w-.03,x+w+.03,z1-.14,z1,'gilt',d+.025)
def arch9(x0,x1,z0,z1,zt,m='mahog',d=.07,n=18,sq=2.6):  # the piece above an opening: its lower edge is a flat arch springing at z0 and highest at z1
    c=(x0+x1)/2;a=(x1-x0)/2;P=[(c+a*q,z0+(z1-z0)*(1-abs(q)**sq)**(1/sq)) for q in np.sin(np.linspace(-pi/2,pi/2,n+1))]
    for s in(-1,1):reg(new('p9a',[(x,PY+s*d,z) for x,z in P]+[(x,PY+s*d,zt) for x,z in P],[(i,i+1,n+2+i,n+1+i) if s<0 else (i+1,i,n+1+i,n+2+i) for i in range(n)]),m,smooth=False);tube([(x,PY+s*(d+.01),z) for x,z in P],.03,'gilt',5)
    reg(new('p9s',[(x,PY+s*d,z) for s in(-1,1) for x,z in P],[(i+1,i,n+1+i,n+2+i) for i in range(n)]),m,smooth=False);return P
def leaf9(hx,ang,w,z0,z1,kind):  # a door leaf, hinged at hx, turned into the saloon
    a=rad(ang);u=Vector((cos(a),-abs(sin(a)),0));o=Vector((hx,PY-.06,0));q=lambda t,z:tuple(o+u*(t*w)+Vector((0,0,z)))
    if kind=='glass':
        for t0,t1,za,zb in((0,.10,z0,z1),(.90,1,z0,z1),(.1,.9,z0,z0+.75),(.1,.9,z1-.14,z1),(.1,.9,z0+1.95,z0+2.03)):
            n=Vector((-u.y,u.x,0))*.022;V=[tuple(Vector(q(t,z))+n*s) for s in(-1,1) for z in(za,zb) for t in(t0,t1)];reg(new('p9l',V,[(0,1,3,2),(5,4,6,7),(1,5,7,3),(4,0,2,6),(2,3,7,6),(4,5,1,0)]),'mahog2',smooth=False)
        reg(new('p9g',[q(.1,z0+.75),q(.9,z0+.75),q(.9,z1-.14),q(.1,z1-.14)],[(0,1,2,3)]),'glass9',smooth=False)
        for t in(.1,.5,.9):tube([q(t,z0+.75),q(t,z1-.14)],.009,'gilt',4)
        tube([q(.86,z0+1.0),q(.86,z0+1.35)],.018,'gilt',6)
    if kind=='gate':
        n=max(4,int(w/.125))
        for i in range(n+1):tube([q(i/n,z0+.06),q(i/n,z1-.28+.20*(i/n))],.013 if 0<i<n else .026,'gilt',4);put(lathe([(0,0),(.026,.05),(0,.15)],'gilt',n=5),Tr(*q(i/n,z1-.28+.20*(i/n))))
        for z in(.10,.95,1.15):tube([q(0,z0+z),q(1,z0+z)],.02,'gilt',5)
    if kind=='wood':
        n=Vector((-u.y,u.x,0))*.03;V=[tuple(Vector(q(t,z))+n*s) for s in(-1,1) for z in(z0,z1) for t in(0,1)];reg(new('p9l',V,[(0,1,3,2),(5,4,6,7),(1,5,7,3),(4,0,2,6),(2,3,7,6),(4,5,1,0)]),'mahog',smooth=False)
        for s in(-1,1):
            for za,zb in((.15,.85),(1.05,z1-z0-.18)):
                p=[tuple(Vector(q(t,z0+z))+n*s*1.2) for t,z in((.12,za),(.88,za),(.88,zb),(.12,zb))];[tube([p[i],p[(i+1)%4]],.012,'gilt',4) for i in range(4)]
def velvet9(x0,x1,z0,z1,tie,side,top='velvet9',y=PY-.16):  # a curtain drawn to one side: full width at the rail, gathered at the tie
    n,m=34,16;V=[]
    for j in range(m+1):
        t=j/m;z=z0+(z1-z0)*t;k=1-.72*math.exp(-((z-tie)/.55)**2)-(.45*(1-t) if z<tie else 0);k=max(.24,k)
        for i in range(n+1):u=i/n;X=(x0+(x1-x0)*u*k) if side<0 else (x1-(x1-x0)*u*k);V.append((X,y+.07*math.sin(u*n*.95)*(.5+.5*k)+.02*math.sin(u*9+t*4),z))
    o=new('drape9',V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)]);reg(o,top)
    X=x0 if side<0 else x1;w=.30*(x1-x0)*(-side);tube([(X,y,tie+.05),(X+w*.5,y-.12,tie-.06),(X+w,y-.02,tie-.02)],.028,'gilt',6);tube([(X+w*.5,y+.12,tie-.06),(X+w,y+.02,tie-.02)],.028,'gilt',6)
def swag9(x0,x1,z,drop,n=3,y=PY-.17):
    for k in range(n):
        a=x0+(x1-x0)*k/n;b=x0+(x1-x0)*(k+1)/n;N,M_=14,5;V=[(a+(b-a)*i/N,y-.05*math.sin(pi*j/M_*2.5)-.03,z-(drop*(.35+.65*math.sin(pi*i/N)))*j/M_) for j in range(M_+1) for i in range(N+1)]
        reg(new('swag9',V,[(j*(N+1)+i,(j+1)*(N+1)+i,(j+1)*(N+1)+i+1,j*(N+1)+i+1) for j in range(M_) for i in range(N)]),'velvet9');tube([V[M_*(N+1)+i] for i in range(N+1)],.018,'gilt',4)
part('lower')
bx(-OUTX,OUTX,H1-.02,F2-.02,'upper2',.10);bx(-PX,PX,H1-.10,H1,'mahog2',.13)          # the beam under the upper floor
bx(-6.72,6.72,H2-.12,8.02,'upper2',.03,PY-.04)                                                     # the saloon's vault is higher than the ceiling of the map room
def fair9(s):   # outside, where the ship grows wider: the upper storey swings out in a soft curve, below it a post of mahogany
    N=10;P=[(6.66+.68*(3*t*t-2*t**3),-5.0-1.62*t) for t in np.linspace(0,1,N+1)]
    for z0,z1,m,o_ in((3.45,4.51,'mahog',.02),(4.51,6.50,'upper2',0),(6.50,6.78,'mahog',.05),(6.78,7.45,'upper2',0)):
        V=[(s*(x+o_),y,z) for z in(z0,z1) for x,y in P];reg(new('fair9',V,[(i,i+1,N+2+i,N+1+i) if s<0 else (i+1,i,N+1+i,N+2+i) for i in range(N)]),m)
    for z,r_ in((3.47,.045),(4.51,.03),(6.50,.03),(6.80,.04)):tube([(s*(x+.03),y,z) for x,y in P],r_,'gilt',5)
    bx(s*6.55,s*7.34,-.12,H1,'mahog',.06);bx(s*6.55,s*7.36,-.16,.12,'mahog2',.09)
both(fair9)
LOW=lambda:None
if PK=='glass':   # a glazed mahogany screen; in the middle folding doors stand open
    def bays(z0,z1,op,dado,tr,n):
        post9(-op,z0,z1);post9(op,z0,z1);post9(-PX+.1,z0,z1);post9(PX-.1,z0,z1);bx(-op,op,z1-tr,z1-tr+.10,'mahog2',.08);w=2*op/8
        for i in range(8):frame9(-op+w*i+.03,-op+w*(i+1)-.03,z1-tr+.12,z1-.16,'gilt',.010,.02)
        reg(new('p9g',[(-op,PY,z1-tr+.1),(op,PY,z1-tr+.1),(op,PY,z1-.14),(-op,PY,z1-.14)],[(0,1,2,3)]),'glass9',smooth=False)
        for s in(-1,1):
            W=(PX-.2-op-.09)/n
            for i in range(n):
                a=s*(op+.09+W*i);b=s*(op+.09+W*(i+1));x0,x1=min(a,b),max(a,b);bx(x0,x1,z0,z0+dado,'mahog',.05);frame9(x0+.10,x1-.10,z0+.2,z0+dado-.12,'mahog2',.014);bx(x0,x1,z0+dado,z0+dado+.05,'mahog2',.08)
                bx(x0,x0+.05,z0+dado,z1,'mahog2',.05);bx(x1-.05,x1,z0+dado,z1,'mahog2',.05);bx(x0,x1,z1-tr,z1-tr+.08,'mahog2',.06);bx(x0,x1,z1-.14,z1,'mahog2',.07);reg(new('p9g',[(x0,PY,z0+dado),(x1,PY,z0+dado),(x1,PY,z1-.1),(x0,PY,z1-.1)],[(0,1,2,3)]),'glass9',smooth=False)
                frame9(x0+.11,x1-.11,z0+dado+.13,z1-tr-.08,'gilt',.010,.015);frame9(x0+.11,x1-.11,z1-tr+.14,z1-.2,'gilt',.010,.015)
    bays(0,H1-.1,2.6,.95,1.0,4);[leaf9(s*2.5,90-s*12+(0 if s>0 else 0),.95,0,2.68,'glass') for s in(-1,1)];[leaf9(s*2.5-s*.12,90+s*10,.95,0,2.68,'glass') for s in(-1,1)]
    part('upper');bays(F2,H2-.1,2.6,.95,.55,4);[leaf9(s*2.5,90-s*10,.95,F2,F2+2.35,'glass') for s in(-1,1)]
if PK=='gates':   # gilt iron from wall to wall, like the gates of a palace, standing open
    def iron(z0,z1,op):
        for x in(-op,op,-PX+.12,PX-.12):post9(x,z0,z1,.11,'mahog',.11)
        bx(-PX,PX,z1-.10,z1,'gilt',.06)
        for s in(-1,1):
            a,b=op+.12,PX-.24;n=int((b-a)/.14)
            for i in range(n+1):
                x=s*(a+(b-a)*i/n);tube([(x,PY,z0+.05),(x,PY,z1-.42)],.013,'gilt',4);put(lathe([(0,0),(.028,.05),(0,.17)],'gilt',n=5),Tr(x,PY,z1-.42))
            for z in(.08,.95,1.18):tube([(s*a,PY,z0+z),(s*b,PY,z0+z)],.022,'gilt',5)
            for i in range(0,n,1):x=s*(a+(b-a)*(i+.5)/n);tube([(x+.05*cos(t),PY,z0+1.065+.085*sin(t)) for t in np.linspace(0,2*pi,9)],.009,'gilt',3)
        P=arch9(-op,op,z1-.75,z1-.22,z1-.1,'mahog',.07)
        for r_ in(.34,.27):tube([(r_*cos(t),PY+.11,z1-.36+r_*.45*sin(t)) for t in np.linspace(0,2*pi,25)],.02,'gilt',5)
    iron(0,H1-.1,2.2);[leaf9(s*2.06,90-s*22,1.95,0,2.55,'gate') for s in(-1,1)];part('upper');iron(F2,H2-.1,2.2);[leaf9(s*2.06,90-s*22,1.3,F2,F2+2.2,'gate') for s in(-1,1)]
if PK=='curtain':   # a wide arch in each floor with heavy curtains drawn aside
    def stage(z0,z1,op,rise):
        for s in(-1,1):solid9(s*(op+.18),s*PX,z0,z1,pw=1.1);post9(s*(op+.09),z0,z1,.09,'mahog2',.12)
        arch9(-op,op,z1-rise,z1-.25,z1,'mahog',.09)
        for s in(-1,1):velvet9(-op if s<0 else op-1.9,-op+1.9 if s<0 else op,z0+.02,z1-.18,z0+1.25,s)
        swag9(-op+.05,op-.05,z1-.14,.62,4);tube([(-op,PY-.16,z1-.13),(op,PY-.16,z1-.13)],.035,'gilt',6)
    stage(0,H1-.1,3.3,.75);part('upper');stage(F2,H2-.05,3.3,.7)
if PK=='portal':   # a closed wall with one great doorway below, and three arches above
    op=1.55;D=2.95
    for s in(-1,1):
        post9(s*(op+.16),0,D+.1,.16,'mahog2',.15);solid9(s*(op+.32),s*3.55,0,H1-.1,pw=1.0);solid9(s*5.55,s*PX,0,H1-.1,pw=1.2)
        bx(s*3.55,s*5.55,0,.95,'mahog',.055);bx(s*3.55,s*5.55,.95,1.02,'mahog2',.10);frame9(s*3.7,s*5.4,.2,.82,'mahog2',.014);arch9(min(s*3.55,s*5.55),max(s*3.55,s*5.55),2.35,3.25,H1-.1,'mahog',.06)   # a window into the other room on each side
        for x in(3.55,5.55):bx(s*x-.05,s*x+.05,.95,2.5,'mahog2',.09)
        for x in(4.22,4.88):tube([(s*x,PY,1.0),(s*x,PY,3.2)],.014,'gilt',5)
        tube([(s*3.6,PY,2.35),(s*5.5,PY,2.35)],.014,'gilt',5)
    bx(-op-.34,op+.34,D+.06,D+.26,'mahog2',.19);bx(-op-.44,op+.44,D+.26,D+.32,'gilt',.22);bx(-op,op,D,H1-.1,'mahog',.06)
    for sd in(-1,1):tube([(.26*cos(t),PY+sd*.10,3.44+.17*sin(t)) for t in np.linspace(0,2*pi,25)],.022,'gilt',5)
    [leaf9(s*(op-.02),90-s*8,1.42,0,D-.04,'wood') for s in(-1,1)]
    part('upper');z1=H2-.05
    for a,b in((-5.75,-3.95),(-2.1,2.1),(3.95,5.75)):arch9(a,b,z1-1.0,z1-.35,z1,'mahog',.07);[post9(x,F2,z1-.9,.08,'mahog2',.11) for x in(a,b)]
    for s in(-1,1):solid9(s*2.18,s*3.87,F2,z1,pw=.85);solid9(s*5.83,s*PX,F2,z1,pw=1.1)
if PK in('top','bottom','both','opera','stairs','colonnade'):exec(compile(open(os.path.join(HERE,'hall9.py')).read(),'hall9','exec'))
part(None)
print('PARTITION',PK,sum(1 for o in GRP['upper']+GRP['lower'] if o.name.startswith('p9')))
