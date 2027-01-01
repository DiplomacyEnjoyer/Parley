# Today's airship, cabin untouched, under an older and cruder balloon. HULL=zep|france|santos VIEW=whole,near python3 old_hull.py view -> /tmp/bld/out/hull_<HULL>_<view>.png
#   zep: cotton over a frame of 24 flat sides, like the first Zeppelin (1900). france: fat in front, banded cover, like La France (1884). santos: varnished silk, pointed at both ends, screw and rudder on an open beam, like Santos-Dumont's No. 6 (1901).
import os
H_=os.environ.get('HULL','zep');os.environ.setdefault('PRE','hull_'+H_);_d=os.path.dirname(os.path.abspath(__file__));T_=open(os.path.join(_d,'ship_today.py')).read()
PR=dict(zep=([(0,-.5),(.22,-.488),(.50,-.45),(.73,-.398),(.90,-.34),(.985,-.28),(1,-.23),(1,0),(1,.35),(.94,.395),(.78,.435),(.52,.47),(.24,.492),(0,.5)],150.,-53.,24,2),
 france=([(0,-.5),(.20,-.475),(.46,-.42),(.71,-.36),(.91,-.275),(1,-.17),(.98,-.05),(.90,.09),(.75,.22),(.54,.33),(.27,.43),(0,.5)],112.,-34.,48,1),
 santos=([(0,-.5),(.19,-.465),(.47,-.385),(.74,-.275),(.93,-.14),(1,0),(.94,.14),(.76,.275),(.49,.385),(.20,.465),(0,.5)],100.,-24.,48,1))
TONE=dict(zep=((.60,.45,.26),(.50,.365,.20)),france=((.70,.50,.26),(.58,.39,.185)),santos=((.72,.57,.32),(.60,.45,.23)))
def rp(s,a,b):assert s.count(a)==1,(s.count(a),a[:60]);return s.replace(a,b)
def old(s):
    p,HL,HY,n,c=PR[H_];s=rp(s,'HZ_,HR,HL,HY=12.2,8.8,120.,-38.','HZ_,HR,HL,HY=12.2,8.8,%r,%r'%(HL,HY));a=s.index('hp=[(0,-.5)');b=s.index('hs=spl(',a);s=s[:a]+'hp=%r\n'%p+s[b:]
    s=rp(s,"hull=put(lathe(hs,'cloth',n=48,full=True),HM)","hull=skin_(hs,HM)");s=rp(s,"H2=HM","H2=I4")   # the skin is already in place
    a=s.index("for i in range(22):a=2*pi*(i+.5)/22");b=s.index("PROPS=[]",a);s=s[:a]+s[b:]
    s=rp(s,"for s in(-1,1):pod(s*11.6,-43,5.2);pod(s*8.6,-64,5.6)","dress()")
    return rp(s,"# ================================================================ sizes",KIT+"\n# sizes")
KIT=r'''
two_sided('cloth',%r,(1,.78,.48),.14);two_sided('cloth2',%r,(1,.76,.45),.12);mat('cream3',%r,.9);mat('canv',(.80,.72,.56),.9);mat('seam',(.44,.33,.19),.9);mat('rope',(.38,.28,.15),.9);mat('bamb',(.55,.36,.15),.5);mat('sbelt',(.22,.10,.04),.5)
H_,NS,NC=%r,%r,%r
def skin_(hs,M):  # flat sides, each NC faces wide; a few lengths from another bolt of cloth
    z_=np.array([q[1] for q in hs]);r_=np.array([q[0] for q in hs]);zz=sorted({*np.round(np.linspace(z_[0],z_[-1],121),4).tolist(),*np.round(z_[:8],4).tolist(),*np.round(z_[-8:],4).tolist()});hs=[(float(np.interp(z,z_,r_)),z) for z in zz]   # short rows, so that the cabin's place can be cut out cleanly
    N=NS*NC;P=[Vector((cos(2*pi*i/NS),sin(2*pi*i/NS),0)) for i in range(NS+1)];R=[P[i].lerp(P[i+1],k/NC) for i in range(NS) for k in range(NC)]
    o=new('hull',[tuple(M@Vector((r*p.x,r*p.y,z))) for r,z in hs for p in R],[(j*N+i,(j)*N+(i+1)%%N,(j+1)*N+(i+1)%%N,(j+1)*N+i) for j in range(len(hs)-1) for i in range(N)]);reg(o,'cloth',smooth=NC==1)
    o.data.materials.append(MATS['cloth2']);rr=np.random.default_rng(4);K=len(hs)-1
    for a,b in zip(rr.integers(0,NS,70 if NC>1 else 30),rr.integers(1,K//4-1,70 if NC>1 else 30)):
        for j in range(b*4,min(K,b*4+4)):
            for k in range(NC if NC>1 else 3):o.data.polygons[j*N+(a*NC+k)%%N].material_index=1
    if H_=='france':
        for f in o.data.polygons:f.material_index=1 if f.center.z<HZ_-3.6 and f.center.y<-4 else 0   # the darker belly cloth
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    for v in o.data.vertices:pass
    o.matrix_world=M@M.inverted();return o
on=lambda y,a,d=.03:Vector(((hr(y)+d)*sin(a),y,HZ_-(hr(y)+d)*cos(a)))  # a point on the skin; a=0 is the keel line
def free(p):return not(-28.6<p.y<YF+.6 and p.z<(6.9 if p.y>YB-.5 else 6.4 if p.y<-21.3 else 5.1) and abs(p.x)<7.2)
def line(P,r,m,n=3):
    q=[]
    for p in P+[None]:
        if p is not None and free(p):q.append(p);continue
        if len(q)>1:tube(q,r,m,n)
        q=[]
def bracket(y,a,out,r,h=0):  # a screw on struts at the hull's side, its shaft led down to the engine below
    for s in(-1,1):
        p=on(y,s*a,out);p.z-=h;spin(Matrix.Translation(p)@Rx(90),r);tube([p+Vector((0,-.3,0)),p+Vector((0,1.5,0))],.09,'alu',6)
        for da in(-.22,.22):
            for d in(-1.3,1.6):tube([p+Vector((0,d*.5+.4,0)),on(y+d,s*(a+da))],.06,'bamb',5)
def plane(M,w,h0,h1,m='canv'):  # canvas on a bamboo frame
    B_(M,-.03,.03,-w,0,h0,h1,m,bev=0)
    for a,b in(((0,0,h0),(0,0,h1)),((0,-w,h0),(0,-w,h1)),((0,0,h0),(0,-w,h0)),((0,0,h1),(0,-w,h1)),((0,0,(h0+h1)/2),(0,-w,(h0+h1)/2))):tube([M@Vector(a),M@Vector(b)],.06,'bamb',5)
def dress():
    y0,y1=HY+HL/2,HY-HL/2
    if H_=='zep':
        for i in range(24):line([on(y,2*pi*i/24) for y in np.linspace(y0-1,y1+1,80)],.055,'seam')
        for y in np.arange(y0-6,y1+4,-8.):line([on(y,2*pi*i/24) for i in range(25)],.085,'seam',4)
        for y in(-48,-96):bracket(y,1.28,2.0,2.1)
        for s in(-1,1):
            p=on(y1+13,s*1.3,1.0)
            for k in(0,.9):plane(Matrix.Translation(p+Vector((s*k,0,-.6))),3.6,-2.1,1.9)
            for z in(-2.7,1.3):
                for d in(0,-3.6):tube([p+Vector((0,d,z)),p+Vector((s*.9,d,z))],.04,'bamb',4);tube([p+Vector((0,d,z)),on(y1+13+d,s*(1.3+z*.06))],.05,'alu',5)
        for d in(-1.0,1.0):line([on(y,0,.0)+Vector((d*.7,0,-.9)) for y in np.arange(-32,y1+22,-3.)],.06,'alu',5)
        Y=np.arange(-32,y1+22,-3.);[tube([on(a,0)+Vector((s*.7,0,-.9)),on(a,s*.22)],.04,'alu',4) for a in Y for s in(-1,1)];[tube([on(a,0)+Vector((.7*(-1)**i,0,-.9)),on(b,0)+Vector((-.7*(-1)**i,0,-.9))],.035,'alu',4) for i,(a,b) in enumerate(zip(Y,Y[1:]))]
    if H_=='france':
        for y in np.arange(y0-3,y1+3,-2.6):line([on(y,a) for a in np.linspace(.0,2*pi,49)],.045,'seam')
        for s in(-1,1):line([on(y,s*1.16,.06) for y in np.linspace(y0-7,y1+9,60)],.10,'sbelt',5)
        for y in(-44,):bracket(y,1.02,2.4,2.9)
        M=Tr(0,y1+7.5,HZ_-.4);plane(M,7.0,-4.6,4.6);[tube([M@Vector((0,-3.5,z)),on(y1+14,a,.05)],.03,'rope',4) for z in(-4.6,4.6) for a in((.6,-.6) if z<0 else(pi-.6,pi+.6))]
        for s in(-1,1):
            M=Tr(s*.6,y1+15,HZ_)@Ry(s*90);plane(M@Tr(0,0,3.0),4.2,0,4.0)
    if H_=='santos':
        for i in range(16):line([on(y,2*pi*i/16) for y in np.linspace(y0-.8,y1+.8,70)],.03,'seam')
        for y in np.arange(y0-7,y1+5,-5.):line([on(y,a) for a in np.linspace(0,2*pi,41)],.028,'seam')
        for s in(-1,1):line([on(y,s*1.2,.08) for y in np.linspace(y0-9,y1+9,60)],.10,'sbelt',5)
        # the open beam behind the cabin: motor, screw and rudder hang on it, as in 1901
        zb=3.5;Y=np.linspace(-28.4,y1+7,8)
        for a,b in zip(Y,Y[1:]):lattice((0,a,zb),(0,b,zb),(0,0,1.3),k=6,r=.05);[tube([(s*.7,a,zb+1.3),(s*.7,b,zb+1.3)],.06,'bamb',5) for s in(-1,1)];[tube([(s*.7,a,zb+1.3),(0,a,zb)],.045,'bamb',4) for s in(-1,1)];tube([(-.7,a,zb+1.3),(.7,a,zb+1.3)],.045,'bamb',4);tube([(.7,a,zb+1.3),(-.7,b,zb+1.3)],.03,'bamb',4)
        for y in np.linspace(-29,y1+8,15):
            for s in(-1,1):tube([(s*.7,y,zb+1.3),on(max(y,y1+10),s*1.2,.08)],.025,'rope',3)
        spin(Tr(0,y1+5.8,zb+.8)@Rx(90),3.1);tube([(0,y1+5.8,zb+.8),(0,-38,zb+.8)],.07,'brass',6);B_(Tr(0,-40,zb+.9),-.45,.45,-1.3,1.3,-.4,.5,'smoked',bev=.05)
        M=Tr(0,y1+10.5,7.0);V=[(0,0,-2.0)]+[(0,-5.2*sin(t),.6+ -3.2*cos(t)) for t in np.linspace(.5,pi-.1,14)]+[(0,0,3.6)];V=[v for v in V];n=len(V);put(slab([(0,0)],0,0,'canv',0) if 0 else reg(new('rud',V+[(.06,y,z) for _,y,z in V],[tuple(range(n))[::-1],tuple(range(n,2*n))]),'canv',smooth=False),M);tube([M@Vector(v) for v in V+V[:1]],.06,'bamb',5)
'''%(*TONE[H_],TONE[H_][0],H_,PR[H_][3],PR[H_][4])
T_=rp(T_,"_S0=open(os.path.join(_A,'ship.py')).read()","_S0=old(open(os.path.join(_A,'ship.py')).read())").replace("os.environ.setdefault('PRE','now')","0")
T_=T_.replace("CAMS.update(whole=","CAMS.update(whole=")
exec(compile(T_,'old_hull','exec'))
