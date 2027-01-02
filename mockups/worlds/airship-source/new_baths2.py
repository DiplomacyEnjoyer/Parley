# The bath, larger, for the verdict of 1 Jan 2027, 20:37 UTC: roomy, luxurious, of one piece with the ship, a deep pool one steps down into, nothing in the way. Run by new_rooms.py after new_baths.py.
# Three looks on one plan, 6.8 m along the ship, 4.1 m deep at the ends and 5.3 m in the middle of a bay:  sal (the saloon's white, gold and mahogany) . pal (green tiles and mahogany arches) . noc (black marble and gold, one round window)
# Views: sal,salback . pal,palback . noc,nocback
_L9=open('light_rooms.py').read();exec(_L9[_L9.index('def checks('):_L9.index('def ldoor(')]);exec(_L9[_L9.index('def panels('):_L9.index('def build_bar(')])
SHUT=6
A3,B3,H3=3.4,4.5,3.55;BAY=1.25;bd=lambda x:BAY*max(0,1-abs(x/A3)**2.2);out=lambda z:B3*(pr_(z) if z<1.3 else 1-.13*max(0,(z-1.3)/(H3-1.3))**2.1);_hol=holed
def holed(x0,x1,z0,z1,holes,m,g=.0,dz=.16,inside=False):
    o=_hol(x0,x1,z0,z1,holes,m,g,dz,inside)
    for v in o.data.vertices:v.co.y+=bd(v.co.x)
    return o
def on3(x,z,g=.0):return (x,out(z)-g+bd(x),z)
def bend(z,g,r,m,n=8,x0=-A3,x1=A3):return tube([on3(x,z,g) for x in np.linspace(x0,x1,33)],r,m,n)   # a rod along the bay
def band(z0,z1,g,m,x0=-A3,x1=A3):X=np.linspace(x0,x1,33);return reg(new('band',[on3(x,z,g) for x in X for z in(z0,z1)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(32)]),m)
def marble(n,c,v,r=.10,sc=1.3,amt=.55,dist=1.6,thin=.055):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];g=N.new('ShaderNodeNewGeometry');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=7;t.inputs['Distortion'].default_value=dist;L.new(g.outputs['Position'],t.inputs['Vector']);a=N.new('ShaderNodeMath');a.operation='SUBTRACT';a.inputs[1].default_value=.5;L.new(t.outputs[0],a.inputs[0]);q=N.new('ShaderNodeMath');q.operation='ABSOLUTE';L.new(a.outputs[0],q.inputs[0]);p=N.new('ShaderNodeMapRange');p.inputs[1].default_value=0;p.inputs[2].default_value=thin;p.inputs[3].default_value=amt;p.inputs[4].default_value=0;L.new(q.outputs[0],p.inputs[0]);x=N.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(*c,1);x.inputs[7].default_value=(*v,1);L.new(p.outputs[0],x.inputs[0]);L.new(x.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=r;MATS[n]=m
def tilep(n,c,grout,q=8,var=6,r=.14,brick=False):
    N=1024;im=_I3.new('RGB',(N,N),grout);d=_ID3.Draw(im);g=np.random.default_rng(len(n));s=N//q;h=s//2 if brick else s
    for j in range(N//h):
        for i in range(-1,q+1):v=int(g.integers(-var,var+1));x=i*s+(s//2 if brick and j%2 else 0);d.rectangle((x+3,j*h+3,x+s-3,j*h+h-3),fill=tuple(max(0,min(255,k+v)) for k in c))
    f='/tmp/bld/nr_%s_%d.png'%(n,os.getpid());im.save(f);picture(n,f,r)
marble('mwhite',(.74,.72,.67),(.42,.40,.38));marble('mgrey',(.40,.41,.40),(.68,.67,.64));marble('mblack',(.014,.014,.017),(.55,.47,.32),.10,.55,.42,.5,.016);marble('mblack2',(.050,.050,.056),(.42,.38,.30),.12,.7,.30,.5,.014);marble('mgreen',(.025,.10,.070),(.35,.48,.40),.10,1.4,.45)
tilep('t_green',(24,84,66),(12,44,36),8,10,.12,True);tilep('t_cream',(226,216,190),(176,164,138),8,5,.2,True);tilep('t_aqua',(70,150,146),(44,110,110),16,12,.15);tilep('t_blue',(18,62,104),(10,34,60),20,16,.12);tilep('t_sea',(40,120,112),(24,80,76),16,14,.14)
mat('velv',(.022,.045,.13),.85);mat('ceilb',(.020,.026,.045),.5);watery('poolw',(.10,.44,.44),.46);watery('pooln',(.02,.16,.24),.52);watery('poolg',(.05,.34,.28),.48)
def tq(P,m,s=1.):return tiled([tuple(p) for p in P],m,s)
def shellw(holes,m):
    holed(-A3,A3,0,H3+.05,holes,m);holed(-A3,A3,0,H3+.05,holes,'pane',inside=True)
def ends(f):  # both end walls: f(M, width) dresses a wall whose x runs along it and whose +y points into the room
    for s in(-1,1):
        Z=np.linspace(0,H3+.1,14);f(Tr(s*A3,0 if s>0 else out(.3),0)@Rz(90*s),out(.3),s)
def sheet(M,x0,x1,z0,z1,y,m,s=1.):tq([M@Vector(p) for p in((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1))],m,s)
def inner(f):  # the wall with the door: two stretches and the piece above
    f(I4@Tr(-A3,0,0),A3-.56,0);f(Tr(.56,0,0),A3-.56,0)
def pool(shape,lin,wat,cop,stairs,top=0.,w=-.14,bot=-1.28,cw=.26,bm=None):  # shape(k,z): the outline grown by k. A broad stone kerb level with the floor, water a hand below it, 1.14 m deep
    a,b=shape(0,top+.03),shape(cw,top+.03);n=len(a);reg(new('kerb',a+b+shape(cw,0)+shape(0,-.20),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[(n+i,n+(i+1)%n,2*n+(i+1)%n,2*n+i) for i in range(n)]+[(i,(i+1)%n,3*n+(i+1)%n,3*n+i) for i in range(n)]),cop,smooth=False)
    t,u=shape(0,-.20),shape(0,bot);o=new('plin',t+u,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);per=[0]
    for i in range(n):per.append(per[-1]+math.dist(t[i],t[(i+1)%n]))
    ul=o.data.uv_layers.new(name='u')
    for p in o.data.polygons:
        i=p.index
        for l in p.loop_indices:v=o.data.loops[l].vertex_index;ul.data[l].uv=(per[i+(1 if v%n==(i+1)%n else 0)],(0 if v<n else bot+.2))
    o.data.materials.append(MATS[lin]);OBJ.append(o);reg(new('pbot',u,[tuple(range(n))]),bm or cop,smooth=False);reg(new('pwat',shape(0,w),[tuple(range(n))]),wat,smooth=False);stairs()
sup=lambda cx,cy,rx,ry,p=2.6,N=48:lambda k,z:[(cx+(rx+k)*np.sign(cos(t))*abs(cos(t))**(2/p),cy+(ry+k)*np.sign(sin(t))*abs(sin(t))**(2/p),z) for t in np.linspace(0,2*pi,N+1)[:-1]]
def rectp(x0,x1,y0,y1):return lambda k,z:[(x0-k,y0-k,z),(x1+k,y0-k,z),(x1+k,y1+k,z),(x0-k,y1+k,z)]
def grab(P,m='brass2',r=.022):tube(spl3(P),r,m,8);[L_(Tr(P[i][0],P[i][1],.03),[(.045,0),(.045,.012),(0,.014)],m,14) for i in(0,)]
def spl3(p):return cv(p,6)
def floorb(m0,m1,sz,hole,turn=0.):
    k=len(OBJ);checks(-A3,A3,-.02,B3*.9+BAY,sz,m0,m1,hole=[p[:2] for p in hole],turn=turn)
def mench(x0,x1,y0,y1,m,top,z=.47):B_(I4,x0,x1,y0,y1,.10,z-.06,m,bev=0);B_(I4,x0-.03,x1+.03,y0-.03,y1+.03,z-.06,z,top,bev=.012);B_(I4,x0+.05,x1-.05,y0+.05,y1-.05,0,.10,m,bev=0)
def towels(x,y,z,n=3,m='wh'):[B_(Tr(x,y,z+.075*i),-.17,.17,-.13,.13,0,.07,m,bev=.025) for i in range(n)]
def common(eye,mx=-2.0,mw=1.25,mz=1.22,sg=(1,.72,2.05),clk=2.80):
    bigmap(Tr(mx,.08,mz)@Rz(180),mw);clock_(Tr(0,.14,clk),k=.40);knockdoor(Tr(0,0,0),'italy:stand');s,y,z=sg;plate(Tr(s*(A3-.05),y,z)@Rz(-90*s)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125)
def globel(x,y,z,d):  # a wall lamp, d: into the room
    p=Vector((x,y,z));d=Vector(d);q=p+d*.20;tube([p,p+d*.16-Vector((0,0,.07)),q-Vector((0,0,.06))],.014,'gilt',6);L_(Tr(*q),[(.05,-.08),(.10,-.02),(.115,.06),(.08,.17),(.05,.20)],'dimglow',20);glow(q+d*.2,6,(1,.76,.48),.12)
def showerhead(M,lin=None):  # a thermal shower: one brass ring overhead on a riser, a low round tray; the man stands at M's origin
    L_(M,[(.56,0),(.58,.05),(.52,.05),(.50,.02),(0,.015)],'mwhite',40);put(tube([(0,-.50,.1),(0,-.50,2.28),(0,-.30,2.42),(0,0,2.42),(0,0,2.32)],.022,'brass2',8),M);L_(M@Tr(0,0,2.20),[(0,.12),(.03,.11),(.17,.02),(.17,0),(0,0)],'brass2',28);[put(tube([(.46*cos(t),.46*sin(t),z) for t in np.linspace(rad(200),rad(340),18)],.014,'brass2',6),M) for z in(.75,1.2,1.65)];[put(tube([(.46*cos(rad(t)),.46*sin(rad(t)),.05),(.46*cos(rad(t)),.46*sin(rad(t)),1.9)],.016,'brass2',7),M) for t in(205,335)]
    g=np.random.default_rng(2)
    for i in range(40):q=.15*g.random()**.5;t=g.uniform(0,2*pi);z=g.uniform(1.8,2.15);put(tube([(q*cos(t),q*sin(t),z),(q*1.2*cos(t),q*1.2*sin(t),z-.18)],.003,'fallw',3),M)
def fern(x,y,h=1.0,s=1):tubw(x,y,.24,.40);leafy(x,y,.38,18,h,.10,.55,int(30+7*x+s),'leaf')
def colm(x,y,z1,r=.085,m='upper2',g='gilt'):L_(Tr(x,y,.0),[(r*2.1,0),(r*2.1,.07),(r*1.5,.14),(r,.22),(r*.86,z1*.6),(r*.8,z1-.42)],m,20);L_(Tr(x,y,z1-.42),[(r*.85,0),(r*1.25,.03),(r,.08),(r*1.5,.24),(r*2.4,.36),(r*2.4,.42)],g,20)
# ---------------------------------------------------------------- A. the saloon goes on: white, gold and mahogany, a tall glazed bay with navy curtains, an oval pool of white marble
def bath_sal():
    xs=(-3.05,-1.85,-.62,.62,1.85,3.05);HO=[rrect(a+.05,b-.05,.50,3.05,.10,3) for a,b in zip(xs,xs[1:])];shellw(HO,'upper2')
    for h in HO:frame(h,.030,'gilt',.015)
    [bend(z,.02,.016,'gilt',6,-3.05,3.05) for z in(2.35,)];band(0,.46,.015,'mahog');bend(.47,.06,.05,'mahog2');bend(.06,.03,.05,'mahog2');bend(3.16,.05,.035,'gilt');bend(3.27,.04,.014,'gilt')
    for x in xs[1:-1]:tube([on3(x,z,.055) for z in np.linspace(.5,3.1,10)],.020,'gilt',6)
    def wall(M,w,s):
        sheet(M,-.5*bool(s),w+.5*bool(s),0,H3+.1,-.01,'upper2');panels(M,0,w,3 if w>3 else 3);n=3
        for i in range(n):x0,x1=w*i/n+.10,w*(i+1)/n-.10;[put(tube([(x0+d,.006,1.22+d),(x1-d,.006,1.22+d),(x1-d,.006,2.95-d),(x0+d,.006,2.95-d),(x0+d,.006,1.22+d)],q,'gilt',6),M) for d,q in((0,.016),(.07,.007))]
        put(tube([(0,.02,3.16),(w,.02,3.16)],.035,'gilt',8),M)
    ends(wall);inner(wall);sheet(I4,-.56,.56,2.2,H3,-.01,'upper2')
    B_(I4,-A3,A3,-.05,B3+BAY,H3,H3+.04,'upper2',bev=0);[tube([(2.75*q*cos(t),2.35+1.75*q*sin(t),H3-.02) for t in np.linspace(0,2*pi,73)],r,'gilt',8) for q,r in((1,.045),(1.07,.016),(.93,.012))]
    _L=globals().get('chand');M=Tr(0,2.35,0);tube([(0,2.35,H3),(0,2.35,3.1)],.016,'gilt',6);tube([(.42*cos(t),2.35+.42*sin(t),3.0) for t in np.linspace(0,2*pi,37)],.02,'gilt',6)
    for i in range(6):a=pi/3*i;x,y=.42*cos(a),2.35+.42*sin(a);tube([(0,2.35,3.1),(x*.6,2.35+(y-2.35)*.6,2.95),(x,y,3.0)],.012,'gilt',5);L_(Tr(x,y,3.02),[(.02,0),(.06,.04),(.07,.09),(.04,.14),(0,.155)],'dimglow',16)
    glow((0,2.35,2.75),22,(1,.86,.66),.4)
    sh=sup(-.05,3.02,2.05,1.42,2.3);floorb('mwhite','mgrey',.42,sh(.26,0),45)
    def st():  # steps the width of the pool's front, each following its curve
        for k in range(4):
            z=-.34-.235*k;y=1.60+.02+.29*(k+1);P=[p for p in sh(-.005,z)];Q=[(p[0],min(p[1],y),z) for p in P if p[1]<y+1e-6]
            X=[p for p in P if p[1]<=y];xa=min(p[0] for p in X);xb=max(p[0] for p in X);Q=[p for p in X];Q=sorted(Q,key=lambda p:p[0]);L=[(xa,y,z)]+Q+[(xb,y,z)];reg(new('stp',L,[tuple(range(len(L)))]),'mwhite',smooth=False);reg(new('str',[(xa,y,z),(xb,y,z),(xb,y,z-.235),(xa,y,z-.235)],[(0,1,2,3)]),'mgrey',smooth=False);tube([(xa,y,z),(xb,y,z)],.012,'gilt',5)
    pool(sh,'t_aqua','poolw','mwhite',st,bm='mwhite')
    for s in(-1,1):grab([(s*.72-.05,1.30,.03),(s*.72-.05,1.30,.80),(s*.72-.05,1.55,.98),(s*.72-.05,2.35,.35),(s*.72-.05,2.45,-.75)],'gilt')
    eye=(.1,1.6,1.7);M=Tr(-2.78,3.42,0)@Rz(-135);showerhead(M);oldman('shower',M@Tr(0,0,.04),eye)
    mench(2.86,3.30,1.05,3.25,'mahog','mahog2');oldman('bench',Tr(3.16,1.85,0)@Rz(90),eye);oldman('suit',Tr(3.16,2.65,0)@Rz(90),eye);towels(3.08,1.30,.47)
    oldman('bath',Tr(1.42,3.55,-.24)@Rz(130),eye)
    for x,s in((-3.16,-1),(3.16,1)):
        n,kk=22,14;V=[]
        for j in range(kk+1):
            z=3.12-3.0*j/kk;q=abs(z-1.2)/1.9 if z>1.2 else (1.2-z)/1.1*.5;ww=.52*(.34+.66*min(1,q)**.8)
            for i in range(n+1):u=i/n;X=x-s*ww*u;V.append((X,on3(X,max(z,.5),.17)[1]+.035*sin(u*2*pi*4),z))
        reg(new('drp',V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(kk) for i in range(n)]),'velv')
    fern(-2.95,.42,1.1,2);globel(-.92,.0,1.95,(0,1,0));globel(.92,.0,1.95,(0,1,0));globel(2.6,0,1.95,(0,1,0));common(eye)
# ---------------------------------------------------------------- B. the plunge bath of a grand hotel: bottle green tiles, three mahogany arches, a long pool right under the windows, steps as wide as the room's middle
def arched(c,w,z0,zs):return [(c+w/2,z) for z in np.linspace(z0,zs,8)]+[(c+w/2*cos(t),zs+w/2*sin(t)) for t in np.linspace(0,pi,17)[1:-1]]+[(c-w/2,z) for z in np.linspace(zs,z0,8)]+[(c+x,z0) for x in np.linspace(-w/2,w/2,8)[1:-1]]
def bath_pal():
    cs=(-2.02,0,2.02);HO=[arched(c,1.62,.46,2.22) for c in cs];o=holed(-A3,A3,0,H3+.05,HO,'t_cream');u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',(o.data.vertices[l.vertex_index].co.x/1.,o.data.vertices[l.vertex_index].co.z/1.)) for l in o.data.loops];holed(-A3,A3,0,H3+.05,HO,'pane',inside=True)
    for c,h in zip(cs,HO):
        frame(h,.065,'mahog2',.03);frame(h,.016,'gilt',.10);tube([on3(c,z,.02) for z in np.linspace(.46,3.02,12)],.022,'mahog2',6);tube([on3(x,2.22,.02) for x in np.linspace(c-.81,c+.81,7)],.028,'mahog2',6);[tube([on3(c+.30*cos(t),2.22+.30*sin(t),.02) for t in np.linspace(0,pi,13)],.016,'mahog2',6)];[tube([on3(c+.30*cos(t),2.22+.30*sin(t),.02),on3(c+.79*cos(t),2.22+.79*sin(t),.02)],.014,'mahog2',5) for t in(pi/4,3*pi/4)]
    X=np.linspace(-A3,A3,33);o=new('gb',[on3(x,z,.012) for x in X for z in(0,.42)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(32)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',(X[l.vertex_index//2],.42*(l.vertex_index%2))) for l in o.data.loops];o.data.materials.append(MATS['t_green']);OBJ.append(o);bend(.43,.05,.045,'mahog2')
    def wall(M,w,s):
        sheet(M,-.5*bool(s),w+.5*bool(s),0,1.30,.0,'t_green');sheet(M,-.5*bool(s),w+.5*bool(s),1.30,H3+.1,.0,'t_cream');put(tube([(0,.01,1.30),(w+.1,.01,1.30)],.030,'mahog2',8),M);put(tube([(0,.01,1.38),(w+.1,.01,1.38)],.010,'gilt',5),M);put(tube([(0,.01,.05),(w,.01,.05)],.05,'mgreen',6),M)
    ends(wall);inner(wall);sheet(I4,-.56,.56,2.2,H3,.0,'t_cream')
    # a shallow barrel of cream tiles on two mahogany arches
    zc=lambda y:3.02+.50*(1-(2*y/5.4-1)**2)**.5 if 0<=y<=5.4 else 3.02;Y=np.linspace(0,5.4,25);o=new('barl',[(x,y,zc(y)) for x in(-A3,A3) for y in Y],[(j,j+1,26+j,25+j) for j in range(24)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',(0 if l.vertex_index<25 else 6.8,Y[l.vertex_index%25])) for l in o.data.loops];o.data.materials.append(MATS['t_cream']);OBJ.append(o);[setattr(p,'use_smooth',True) for p in o.data.polygons];B_(I4,-A3,A3,-.1,6,H3+.05,H3+.09,'mahog',bev=0)
    for x in(-A3+.06,-1.12,1.12,A3-.06):tube([(x,y,zc(y)-.05) for y in Y],.075,'mahog2',8);tube([(x,y,zc(y)-.13) for y in Y],.012,'gilt',5)
    x0,x1,y0,y1=-2.15,2.15,1.72,4.34;sh=rectp(x0,x1,y0,y1);floorb('mwhite','mgreen',.36,sh(.24,0))
    def st():
        for k in range(4):z=-.34-.235*k;ya=y0;yb=y0+.30*(k+1);quad_([(x0,ya,z),(x1,ya,z),(x1,yb,z),(x0,yb,z)],'mwhite');tq([(x0,yb,z),(x1,yb,z),(x1,yb,z-.235),(x0,yb,z-.235)],'t_green');tube([(x0,yb,z),(x1,yb,z)],.012,'brass2',5)
    pool(sh,'t_sea','poolg','mwhite',st,cw=.24,bm='mwhite')
    for s in(-1,1):grab([(s*.95,1.40,.03),(s*.95,1.40,.82),(s*.95,1.65,.98),(s*.95,2.55,.25),(s*.95,2.65,-.85)])
    [colm(s*2.72,1.36,zc(1.36)-.02,.075,'mahog2','gilt') for s in()]
    eye=(.1,1.6,1.7)
    # the shower stands in a niche of green marble; the men sit on a long marble bench with a back of mahogany
    M=Tr(-2.82,3.20,0)@Rz(-120);showerhead(M);oldman('shower',M@Tr(0,0,.04),eye)
    mench(2.84,3.34,.45,3.05,'mgreen','mwhite')
    for y,k in((1.25,'suit'),(1.95,'bench'),(2.65,'bench')):oldman(k,Tr(3.14,y,0)@Rz(90),eye)
    towels(3.08,.68,.47,3);oldman('bath',Tr(1.55,3.75,-.24)@Rz(140),eye);fern(-2.95,.42,1.1,1)
    for x in(-.95,.95,2.55):globel(x,0,1.98,(0,1,0))
    [globel(s*(A3-.0),1.65,2.25,(-s,0,0)) for s in(1,)];common(eye,sg=(1,.72,2.08),clk=2.72);glow((0,2.2,2.8),24,(1,.86,.64),.5)
# ---------------------------------------------------------------- C. the night bath: black marble and gold, one round window on the war, a round pool of blue mosaic with a ring of steps
def bath_noc():
    c0,R=(0,1.86),1.40;ci=[(R*cos(t),c0[1]+R*sin(t)) for t in np.linspace(0,2*pi,49)[:-1]];shellw([ci],'mblack')
    frame(ci,.085,'gilt',.03);frame([(x*1.10,c0[1]+(z-c0[1])*1.10) for x,z in ci],.018,'gilt',.02)
    for q in(-1,1):tube([on3(q*.48,z,.02) for z in np.linspace(c0[1]-(R**2-.48**2)**.5,c0[1]+(R**2-.48**2)**.5,10)],.024,'gilt',6)
    tube([on3(x,2.35,.02) for x in np.linspace(-(R**2-.49**2)**.5,(R**2-.49**2)**.5,13)],.024,'gilt',6);[bend(z,.02,r,'gilt') for z,r in((.10,.022),(3.10,.040),(3.20,.014))]
    def wall(M,w,s):
        sheet(M,-.5*bool(s),w+.5*bool(s),0,H3+.1,.0,'mblack');n=3 if w>3 else 2
        for i in range(n):x0,x1=w*i/n+.10,w*(i+1)/n-.10;put(tube([(x0,.008,.30),(x1,.008,.30),(x1,.008,2.90),(x0,.008,2.90),(x0,.008,.30)],.014,'gilt',6),M);sheet(M,x0+.05,x1-.05,.35,2.85,.006,'mblack2')
        put(tube([(0,.02,3.10),(w+.2,.02,3.10)],.040,'gilt',8),M);put(tube([(0,.02,.10),(w+.2,.02,.10)],.022,'gilt',6),M)
    ends(wall);inner(wall);sheet(I4,-.56,.56,2.2,H3,.0,'mblack')
    # the ceiling: a shallow dark dome on gold ribs, lit from a hidden gallery round its foot
    cy=2.72;Q=[(2.25*cos(t),cy+2.25*sin(t)) for t in np.linspace(0,2*pi,49)[:-1]];Pq=[V2((-A3,-.05)),V2((A3,-.05)),V2((A3,6)),V2((-A3,6))]+[V2(p) for p in Q];v,_,f,*_r=_geo.delaunay_2d_cdt(Pq,[(i,(i+1)%4) for i in range(4)]+[(4+i,4+(i+1)%48) for i in range(48)],[],0,1e-5);reg(new('cel',[(p.x,p.y,3.27) for p in v],[q for q in f if not all(i>=4 for i in q)]),'ceilb',smooth=False)
    dz=lambda q:3.30+.34*(1-q*q);V=[(x*q+0*(1-q),cy+(y-cy)*q,dz(q)) for q in(1,.85,.65,.4,.15) for x,y in Q]+[(0,cy,dz(0))];F=[(a*48+i,a*48+(i+1)%48,(a+1)*48+(i+1)%48,(a+1)*48+i) for a in range(4) for i in range(48)]+[(4*48+i,4*48+(i+1)%48,240) for i in range(48)];reg(new('dome',V,F),'ceilb');B_(I4,-A3,A3,-.1,6.1,3.68,3.72,'ceilb',bev=0)
    tube([(x,y,3.27) for x,y in Q+Q[:1]],.045,'gilt',8)
    for i in range(12):t=2*pi*i/12;tube([(2.25*q*cos(t),cy+2.25*q*sin(t),dz(q)-.012) for q in np.linspace(1,.16,9)],.016,'gilt',6)
    L_(Tr(0,cy,3.42),[(.10,.2),(.36,.16),(.36,.12),(.22,.0),(0,-.06)],'dimglow',32);tube([(.36*cos(t),cy+.36*sin(t),3.56) for t in np.linspace(0,2*pi,37)],.022,'gilt',6)
    for i in range(10):t=2*pi*(i+.5)/10;L_(Tr(2.25*cos(t),cy+2.25*sin(t),3.20),[(0,-.05),(.045,-.03),(.05,.01),(.03,.05)],'dimglow',12);glow((2.1*cos(t),cy+2.1*sin(t),3.14),2.6,(1,.72,.42),.08)
    glow((0,cy,3.1),20,(1,.80,.54),.4)
    sh=sup(0,3.02,1.62,1.62,2.,64);floorb('mblack2','mwhite',.50,sh(.30,0),45)
    def st():
        for k in range(4):
            z=-.34-.235*k;r0,r1=1.62-.27*k,1.62-.27*(k+1);a=[pi*1.02+pi*.96*i/24 for i in range(25)];V=[(r*cos(t),3.02+r*sin(t),z) for r in(r0+.0,r1) for t in a]+[(r1*cos(t),3.02+r1*sin(t),z-.235) for t in a]
            reg(new('rst',V,[(i,i+1,26+i,25+i) for i in range(24)]),'mwhite',smooth=False);reg(new('rsr',V,[(25+i,26+i,51+i,50+i) for i in range(24)]),'mblack2');tube([(r1*cos(t),3.02+r1*sin(t),z) for t in a],.012,'gilt',5)
            [reg(new('rsd',[(s*r0,3.02,z),(s*r1,3.02,z),(s*r1,3.02,-1.28),(s*r0,3.02,-1.28)],[(0,1,2,3)]),'mblack2',smooth=False) for s in(-1,1)]
    pool(sh,'t_blue','pooln','mwhite',st,cw=.30,bm='t_blue' if 0 else 'mwhite');P=sh(.15,.034);tube(P+P[:1],.010,'gilt',5)
    for s in(-1,1):grab([(s*.62,1.02,.03),(s*.62,1.02,.80),(s*.60,1.28,.97),(s*.58,2.2,.25),(s*.58,2.3,-.8)],'gilt')
    eye=(.1,1.0,1.7);M=Tr(-2.72,3.25,0)@Rz(-125);showerhead(M);oldman('shower',M@Tr(0,0,.04),eye)
    mench(2.86,3.34,.50,2.95,'mblack2','mwhite');oldman('bench',Tr(3.14,1.70,0)@Rz(90),eye);oldman('suit',Tr(3.14,2.48,0)@Rz(90),eye);towels(3.10,.85,.47)
    oldman('bath',Tr(.85,3.85,-.24)@Rz(155),eye);[globel(x,0,2.0,(0,1,0)) for x in(-.95,.95)];globel(-A3,1.9+.55,2.1,(1,0,0));globel(A3,1.5,2.35,(-1,0,0));common(eye,sg=(-1,1.35,2.02),clk=2.72);glow((0,3.0,-.8),6,(.5,.85,1),.3)
# ----------------------------------------------------------------
for nm,fn in(('sal',bath_sal),('pal',bath_pal),('noc',bath_noc)):
    if WANT(nm,nm+'back'):
        with place('%s %sback'%(nm,nm),Tr(0,-4.2,2.2)@Rz(90)) as P_:
            fn();q=-1.28
            PE=dict(sal=((-1.15,3.35,(1.0,3.3)),(-.05,3.85,(1.2,3.4))),pal=((-1.25,3.55,(1.0,3.6)),(-.25,3.95,(1.5,3.6))),noc=((-.75,3.45,(.8,3.7)),(.15,4.05,(.4,2.)) ))[nm]
            for n_,(x,y,to) in zip(('england_swim:lapel','austria_swim:welcome'),PE):who(n_,x,y,q,to)
            P_.cam(nm,(.0,.32,1.74),(-.02,3.7,.98),108,.55 if nm!='noc' else .9);P_.cam(nm+'back',(-1.95,3.95,1.72) if nm!='noc' else (1.95,3.9,1.72),(.55,.9,1.0) if nm!='noc' else (-.55,.9,1.0),106,.8)
