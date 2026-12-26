import bpy,bmesh,math,sys,numpy as np
from mathutils import Vector,Matrix,Euler
from math import pi,sin,cos,radians as rad
MODE=sys.argv[1] # 'view' or 'bake'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
TIN=dict(oak=(.50,.315,.175),walnut=(.200,.115,.066),plaster=(.72,.625,.50),stone=(.50,.475,.43),leaf=(.060,.125,.040),leaf2=(.17,.055,.045),maple=(.20,.24,.055),bark=(.16,.11,.075),fabric=(.055,.150,.215),linen=(.62,.53,.42),brass=(.62,.42,.18),coral=(.70,.20,.115),rock=(.235,.215,.19),moss=(.115,.155,.045),glow=(1,.80,.55),plan=(.62,.55,.42),pine=(.035,.075,.036),soil=(.05,.035,.025),blossom=(.50,.24,.22),flame=(1,.50,.16),pool=(.05,.17,.17),bath=(.05,.42,.42),tub=(.05,.40,.46))
MATS={}
for n,c in TIN.items():
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c+(1,);b.inputs['Roughness'].default_value=.6
    if n in('glow','flame','bath','tub'):b.inputs['Emission Color'].default_value=c+(1,);b.inputs['Emission Strength'].default_value={'glow':9,'flame':14,'bath':1.5,'tub':1.1}[n]
    MATS[n]=m
OBJ=[];PC=0 # which part a shape belongs to: 0 house, 1 cabin shell, 2 cabin inside, 3 door, 4 slot cover, 5 bar
NAMES=['house','shell','inside','door','cover','bar','grounds','ribs','gate','grotto','water']
def reg(o,mat,bev=0,seg=3,smooth=True,sub=0):
    o.data.materials.clear();o.data.materials.append(MATS[mat])
    if bev:
        md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=seg;md.limit_method='ANGLE';md.angle_limit=rad(35);md.harden_normals=False
    if sub:
        md=o.modifiers.new('s','SUBSURF');md.levels=md.render_levels=sub
    if smooth:o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if bev:
        md=o.modifiers.new('w','WEIGHTED_NORMAL');md.keep_sharp=False
    o['pc']=PC;OBJ.append(o);return o
def new(name,V,F):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(v) for v in V],[],F);m.update();o=bpy.data.objects.new(name,m);C.objects.link(o);return o
def slab(pts,z0,z1,mat,bev=.03,seg=3,hole=None):
    """solid with flat top from an outline (counter-clockwise), optional matching inner outline"""
    n=len(pts);V=[(x,y,z1) for x,y in pts]+[(x,y,z0) for x,y in pts];F=[]
    for i in range(n):j=(i+1)%n;F.append((i,n+i,n+j,j))
    if hole:
        k=len(hole);assert k==n;V+=[(x,y,z1) for x,y in hole]+[(x,y,z0) for x,y in hole]
        for i in range(n):
            j=(i+1)%n;F+=[(2*n+i,2*n+j,3*n+j,3*n+i),(i,j,2*n+j,2*n+i),(n+j,n+i,3*n+i,3*n+j)]
    else:F+=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
    return reg(new('slab',V,F),mat,bev,seg)
P=lambda r,a:(r*sin(a),r*cos(a))   # a: angle from front (+Y) toward +X
def arc(r0,r1,a0,a1,z0,z1,mat,bev=.03,n=None,cap=True,seg=2):
    n=n or max(6,int(abs(a1-a0)*max(r0,r1)/.30));A=[a0+(a1-a0)*i/n for i in range(n+1)];w=abs(r1-r0)/2;mid=(r0+r1)/2;pts=[P(r1,a) for a in A]
    if cap:
        for e,sg in ((a1,1),(a0,-1)):
            if sg==-1:pts+=[P(r0,a) for a in reversed(A)]
            c=P(mid,e);d=(cos(e)*sg,-sin(e)*sg);r=(sin(e)*sg,cos(e)*sg);pts+=[(c[0]+d[0]*w*sin(q)+r[0]*w*cos(q),c[1]+d[1]*w*sin(q)+r[1]*w*cos(q)) for q in [pi*k/6 for k in range(1,6)]]
    else:pts+=[P(r0,a) for a in reversed(A)]
    return slab(pts[::-1],z0,z1,mat,bev,seg)
def lathe(prof,mat,at=(0,0,0),n=22,sx=1,sy=1):
    V=[];F=[];k=len(prof)
    for i in range(n):
        a=2*pi*i/n
        for r,z in prof:V.append((r*cos(a)*sx+at[0],r*sin(a)*sy+at[1],z+at[2]))
    for i in range(n):
        for j in range(k-1):a,b=i*k+j,((i+1)%n)*k+j;F.append((a,b,b+1,a+1))
    o=new('lathe',V,F);bm=bmesh.new();bm.from_mesh(o.data)
    for e in bm.edges:
        p,q=sorted(v.index for v in e.verts)
        if p//k==q//k==(n*5//8):e.seam=True
    lt=bm.faces.layers.int.new('lt')
    for f in bm.faces:f[lt]=1
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(o.data);bm.free();return reg(o,mat)
def fillet(p,r=.02,k=2):  # round the corners of a profile
    o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        a,b,c=map(Vector,(a,b,c));u=(a-b);v=(c-b);q=min(r,u.length*.45,v.length*.45);u=b+u.normalized()*q;v=b+v.normalized()*q
        for i in range(k+1):t=i/k;o.append(tuple(u*(1-t)**2+b*2*t*(1-t)+v*t*t))
    o.append(p[-1]);return o
def tube(pts,r,mat,n=8):
    V=[];F=[];pts=[Vector(p) for p in pts];up=Vector((.3,.2,1)).normalized()
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();a=d.cross(up);a=a.normalized() if a.length>.01 else Vector((1,0,0));b=d.cross(a);q=r(i/(len(pts)-1)) if callable(r) else r
        for k in range(n):t=2*pi*k/n;V.append(p+a*cos(t)*q+b*sin(t)*q)
    for i in range(len(pts)-1):
        for k in range(n):F.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    return reg(new('tube',V,F),mat)
sq=lambda a,b,e,n=72:[(math.copysign(abs(cos(t))**(2/e),cos(t))*a,math.copysign(abs(sin(t))**(2/e),sin(t))*b) for t in [2*pi*(i+.5)/n for i in range(n)]]
R=np.random.default_rng(4)
def pillow(s,t,mat,n=9):  # a soft stuffed square, standing on its edge, facing Y
    V=[];F=[];g=[-cos(pi*i/n) for i in range(n+1)]
    for sd in(1,-1):
        o=len(V)
        for v in g:
            for u in g:pin=1-.09*(u*u*(1-v*v)+0*v)-.0;pv=1-.09*(v*v*(1-u*u));h=((1-u*u)*(1-v*v))**.42;V.append((u*s*(1-.08*(1-v*v)*u*u),sd*t*h,v*s*(1-.08*(1-u*u)*v*v)))
        for j in range(n):
            for i in range(n):q=(o+j*(n+1)+i,o+j*(n+1)+i+1,o+(j+1)*(n+1)+i+1,o+(j+1)*(n+1)+i);F.append(q if sd<0 else q[::-1])
    o=new('pillow',V,F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(o.data);bm.free();return reg(o,mat)
def spl(p,k=3):  # a flowing curve through the points of a profile
    p=[p[0]]+list(p)+[p[-1]];o=[]
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for i in range(k):t=i/k;o.append(tuple(max(0,.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3)) for q in(0,1)))
    return o+[p[-1]]
# ---- floor ----
n=64;blob=[P(6.15+.55*max(0,-cos(a))+.12*sin(2*a+.5),a) for a in [2*pi*i/n for i in range(n)]][::-1]
D=4.05;ring=[P(D,a) for a in [2*pi*i/n for i in range(n)]][::-1]
slab(blob,-.55,0,'stone',.07,2,hole=ring);slab([P(D-.035,a) for a in [2*pi*i/n for i in range(n)]][::-1],-.3,.0,'oak',0)
arc(D-.03,D+.0,0,2*pi-.001,-.05,.006,'brass',0,n=64,cap=False)
# ---- low wall and seat round the front ----
arc(5.25,5.85,rad(-62),rad(66),0,.36,'plaster',.05);arc(5.18,5.90,rad(-63.5),rad(67.5),.36,.43,'oak',.022)
arc(5.28,5.62,rad(-40),rad(-4),.43,.52,'fabric',.04,seg=3)
for a in(-36,-9):
    o=pillow(.25,.115,['coral','linen'][a==-9]);x,y=P(5.60,rad(a));o.matrix_world=Matrix.Translation((x,y,.735))@Euler((rad(-20),rad(4),-rad(a))).to_matrix().to_4x4()
# ---- tall curved wall with a lit niche, left and behind ----
W0,W1=rad(-172),rad(-84);N0,N1=rad(-150),rad(-112);r0,r1=5.45,5.95
arc(r0,r1,W0,N0,0,2.75,'plaster',.06);arc(r0,r1,N1,W1,0,2.75,'plaster',.06);arc(r0+.32,r1,N0-.02,N1+.02,.5,2.3,'plaster',0,cap=False);arc(r0-.035,r1+.02,N0-.10,N1+.10,2.10,2.77,'plaster',.03,cap=False);arc(r0-.04,r1,N0-.02,N1+.02,0,.62,'walnut',.02,cap=False)
arc(r0-.10,r1,N0-.01,N1+.01,.62,.68,'oak',.018,cap=False);arc(r0+.05,r1-.1,N0-.01,N1+.01,1.34,1.385,'oak',.012,cap=False)
arc(r0+.27,r0+.30,N0+.02,N1-.02,2.095,2.115,'glow',0,cap=False);arc(r0+.27,r0+.30,N0+.02,N1-.02,1.318,1.336,'glow',0,cap=False);arc(r0+.06,r0+.09,N0+.02,N1-.02,.012,.028,'glow',0,cap=False)
def on(a,z,r=5.62):x,y=P(r,rad(a));return (x,y,z)
lathe([(0,0)]+spl([(.055,0),(.10,.045),(.105,.10),(.06,.19),(.032,.25),(.042,.31)]),'linen',on(-145,.68));lathe([(0,0)]+spl([(.06,0),(.115,.04),(.125,.09),(.09,.145),(.05,.165)]),'coral',on(-140,.68));lathe([(0,0)]+spl([(.045,0),(.058,.03),(.058,.15),(.024,.23),(.019,.33)]),'walnut',on(-119,.68))
lathe(fillet([(0,0),(.06,0),(.08,.12),(.07,.2)],.02),'stone',on(-126,1.385));lathe(fillet([(0,0),(.05,0),(.075,.05),(.075,.10),(.03,.14)],.02),'fabric',on(-121,1.385))
x=-146.
for i in range(9):
    w=R.uniform(.028,.05);h=R.uniform(.20,.28);x+=w/5.6*180/pi+.05;o=slab(sq(w/2,.085,12,8),0,h,['coral','linen','fabric','walnut','linen','plaster'][i%6],0);p=on(x,1.385);o.matrix_world=Matrix.Translation(p)@Matrix.Rotation(-rad(x),4,'Z')
o=lathe([(0,.0),(.13,.0),(.13,.03),(0,.03)],'brass',(0,0,0));o.matrix_world=Matrix.Translation(on(-131,.812))@Matrix.Rotation(-rad(-131),4,'Z')@Matrix.Rotation(rad(82),4,'X')
# ---- timber fins, right and behind ----
for i in range(2,17):
    a=rad(98+i*4.1);x,y=P(5.65,a);o=slab(sq(.045,.17,7,12),.10,3.28,'oak',0);o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(-a+rad(24),4,'Z')
arc(5.44,5.86,rad(103),rad(167),0,.10,'stone',.02)
# ---- the roof: one sweeping slab with a round opening over the table ----
n=84;A=[2*pi*i/n for i in range(n)]
def roofr(a):
    a=(a+pi)%(2*pi)-pi;f=max(0,cos(a+rad(38)));return 6.55-3.2*f**1.2+.3*sin(a-.4)*max(0,-cos(a))
OC=2.15;rf=[P(roofr(a),a) for a in A][::-1];oc=[(x*1.0,y-.0) for x,y in [P(OC,a) for a in A]][::-1]
slab(rf,3.42,3.66,'stone',.06,2,hole=oc);rin=[P(roofr(a)-.16,a) for a in A][::-1];oin=[P(OC+.16,a) for a in A][::-1];slab(rin,3.34,3.42,'oak',.02,1,hole=oin)
def strip(f,z,w=.022):
    for i in range(n):pass
    o=slab([P(f(a)+w,a) for a in A][::-1],z,z+.016,'glow',0,hole=[P(f(a),a) for a in A][::-1]);return o
strip(lambda a:OC+.08,3.395)
for a in(-150,-118,-84,84,118,150,180):lathe([(0,0),(.05,0)],'glow',P(4.4,rad(a))+(3.336,),n=12);lathe([(.05,.0),(.052,-.008),(.068,-.008),(.07,.004)],'brass',P(4.4,rad(a))+(3.34,),n=12)
for a in(72,):x,y=P(4.66,rad(a));lathe(fillet([(0,0),(.20,0),(.20,.05),(.135,.07),(.125,3.27),(.17,3.34)],.03),'oak',(x,y,0),n=20)
# ---- the war table ----
BW,BD=3.40,3.12;E=9
slab(sq(BW/2+.27,BD/2+.27,6,72),.74,.88,'oak',.055,3,hole=sq(BW/2-.008,BD/2-.008,30,72));slab(sq(BW/2+.04,BD/2+.04,30,40),.76,.82,'walnut',0)
o=lathe(fillet([(0,0),(.80,0),(.92,.05),(1.05,.30),(1.42,.62),(1.62,.745)],.12,3),'oak',(0,0,0),n=44,sx=1.06,sy=.97)
# ---- stools ----
for x,y in((2.75,.75),(2.45,-1.85),(-2.75,-.95),(-1.1,-2.75)):lathe(fillet([(0,.0),(.17,.0),(.21,.06),(.21,.31),(.20,.33)],.05),'oak',(x,y,0));lathe(fillet([(.205,.33),(.215,.36),(.205,.42),(.13,.445),(0,.45)],.03),'fabric',(x,y,0))
# ---- planters and plants ----
def bowl(x,y,r,h):lathe(fillet([(0,0),(r*.62,0),(r*.86,h*.25),(r,h*.78),(r*.97,h),(r*.88,h),(r*.84,h*.86)],.04,2),'plaster',(x,y,0),n=26);lathe([(r*.86,h*.86),(0,h*.86)],'soil',(x,y,0))
def leaf(base,az,tilt,L,W,mat,droop=.9,notch=0):
    V=[];F=[];m=6;q=2
    for i in range(m+1):
        t=i/m;a=tilt-droop*t*t;s=L/m
        if i==0:c=Vector((0,0,0))
        else:c=c+Vector((cos(a)*s,0,sin(a)*s))
        w=W*(sin(pi*min(1,t*.93+.05))**.75)*(1-.25*t)
        for j in range(-q,q+1):
            u=j/q;V.append(c+Vector((-abs(u)*w*.25*(1 if notch else 0)-sin(a)*-abs(u)*w*.0,u*w,(abs(u)**1.3)*w*.42-.02*w*cos(j*2.2)*(i%2))))
    k=2*q+1
    for i in range(m):
        for j in range(k-1):F.append((i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j))
    M=Matrix.Translation(base)@Matrix.Rotation(az,4,'Z');return reg(new('leaf',[M@v for v in V],F),mat)
def plant(x,y,z,n,L,W,mat,h=.35,seed=1):
    r=np.random.default_rng(seed)
    for i in range(n):
        az=i*2.4+r.uniform(-.3,.3);t=1.25-.85*(i/n);s=r.uniform(.8,1.1);top=Vector((x+cos(az)*(.05+.28*i/n)*L,y+sin(az)*(.05+.28*i/n)*L,z+h*(1.25-.7*i/n)*s));tube([(x+cos(az)*.03,y+sin(az)*.03,z-.05),((x*1.3+top.x*.7)/2,(y*1.3+top.y*.7)/2,z+h*.55*s),top],.010,mat,4);leaf(top,az,t,L*s,W*s,mat,r.uniform(.9,1.5))
x,y=P(4.75,rad(-76));bowl(x,y,.52,.46);TX=(x,y)
x,y=P(4.80,rad(109));bowl(x,y,.44,.50);plant(x,y,.45,15,.72,.15,'leaf',.75,3)
x,y=P(4.75,rad(-101));bowl(x,y,.30,.32);plant(x,y,.29,12,.40,.10,'leaf2',.28,5)
x,y=P(4.86,rad(64));bowl(x,y,.26,.28);plant(x,y,.25,12,.34,.085,'leaf',.2,8)
x,y,_=on(-115,0);plant(x,y,1.40,9,.20,.05,'leaf',.10,9)
# a small maple in the left planter: the sun comes through it
r=np.random.default_rng(12);tips=[];TR=Vector((TX[0],TX[1],.4))
def branch(p,d,L,w,k):
    pts=[p];q=p.copy();v=d.copy()
    for i in range(6):v=(v+Vector((r.normal(0,.17),r.normal(0,.17),r.normal(.03,.10)))).normalized();q=q+v*L/6;pts.append(q.copy())
    tube(pts if k<2 else pts[::2]+[pts[-1]]*(len(pts[::2])*2-1!=len(pts)),lambda t:w*(1-.55*t),'bark',6 if k<2 else 4)
    if k>=2:tips.append((pts[-1],v));tips.append((pts[3],v))
    if k<3:
        for i in range(3 if k else 4):
            a=r.uniform(0,2*pi) if k else i*pi/2+r.uniform(-.3,.3);nd=(v*.62+Vector((cos(a),sin(a),r.uniform(.05,.45)))*.85).normalized();branch(pts[-1] if i%2==0 or k==0 else pts[4],nd,L*r.uniform(.56,.72),w*.52,k+1)
branch(TR,Vector((.10,.12,1)).normalized(),1.75,.058,0)
V=[];F=[]
for p,d in tips:
    for i in range(18):
        c=p+Vector(r.normal(0,1,3))*Vector((.20,.20,.10)).length*.62;a=r.uniform(0,2*pi);s=r.uniform(.066,.106);e=Euler((r.normal(0,.45),r.normal(0,.45),a)).to_matrix();b=len(V)
        V+=[c+e@(Vector(q)*s) for q in((-1,0,0),(-.1,.58,.12),(1.15,0,-.12),(-.1,-.58,.12))];F+=[(b,b+2,b+1),(b,b+3,b+2)]
reg(new('maple',V,F),'maple');print('maple tris',len(F)*1.3,len(tips))
# ---- a pendant in coral and a doorway glow at the back ----
x,y=P(3.9,rad(205));lathe(fillet([(.03,.16),(.10,.14),(.27,.03),(.28,0),(.26,0),(.09,.11)],.02),'coral',(x,y,2.25));lathe([(0,.07),(.05,.09)],'glow',(x,y,2.22));tube([(x,y,2.40),(x,y,3.35)],.006,'brass',6)
# ---- rocks, moss and pines just outside the wall ----
from mathutils import noise
def rock(x,y,z,s,seed,sz=.8):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
    for v in bm.verts:
        p=v.co*1.1+Vector((seed*3.1,seed,0));d=noise.fractal(p*.9,1,2,4)*.40+(abs(noise.noise(p*1.7))-.2)*.35;v.co*=1+d;v.co.z*=sz
    m=bpy.data.meshes.new('rock');bm.to_mesh(m);bm.free();o=bpy.data.objects.new('rock',m);C.objects.link(o);o.location=(x,y,z);o.scale=(s,s,s);o.rotation_euler=(0,0,seed*1.7);bpy.context.view_layer.update();reg(o,'rock');m.materials.append(MATS['moss'])
    for f in m.polygons:f.material_index=1 if f.normal.z>.62+.25*noise.noise(f.center*2.+Vector((seed,0,0))) else 0
    dc=o.modifiers.new('d','DECIMATE');dc.ratio=.24
for a,r_,z,s,sz in((-52,6.9,-.95,1.25,.75),(-41,7.6,-1.5,1.5,.8),(47,7.7,-1.5,1.45,.8),(-70,7.2,-.7,1.4,.95),(30,8.0,-2.3,1.5,.7),(-24,8.0,-2.4,1.5,.7),(4,8.3,-2.9,1.7,.6)):x,y=P(r_,rad(a));rock(x,y,z,s,int(a)%17+1,sz)
def pine(x,y,z,h,seed):
    r=np.random.default_rng(seed);tube([(x,y,z),(x+.05,y,z+h*.5),(x,y,z+h*.97)],lambda t:.035*h/2.5*(1-t*.9)+.004,'bark',6);V=[];F=[]
    for l in range(11):
        f=l/11;zc=z+h*(.16+.80*f);R_=h*.235*(1-f)**.8+.03;m=8
        for k in range(m):
            a=2*pi*(k+(l%2)*.5)/m+r.uniform(-.15,.15);L=R_*r.uniform(.82,1.12);w=R_*.42;b=len(V);c=Vector((x,y,zc));u=Vector((cos(a),sin(a),0));t=Vector((-sin(a),cos(a),0))
            V+=[c+Vector((0,0,.10*R_)),c+u*L*.55+t*w*.55-Vector((0,0,.22*R_)),c+u*L*.55-t*w*.55-Vector((0,0,.22*R_)),c+u*L-Vector((0,0,.36*R_)),c+u*L*.55-Vector((0,0,.10*R_))];F+=[(b,b+4,b+1),(b,b+2,b+4),(b+1,b+4,b+3),(b+4,b+2,b+3)]
    reg(new('pine',V,F),'pine',smooth=False)
for a,r_,z,h,sd in((-57,8.6,-2.0,3.7,1),(-47,9.8,-3.2,4.3,2),(-66,9.6,-1.9,4.6,6)):x,y=P(r_,rad(a));pine(x,y,z,h,sd)
# ---- the planning shack: a small timber cabin behind the house ----
CX,YF,YB=.45,-8.20,-11.10;HW=1.80;CH=2.50
def box(x0,x1,y0,y1,z0,z1,mat,bev=0,seg=1):
    V=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))];return reg(new('box',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),mat,bev,seg,smooth=bev>0)
def ushape(w,yf,yb,rr,k=5):  # open towards the house, with two round corners at the back
    return [(CX-w,yf)]+[(CX-w+rr-rr*cos(t),yb+rr-rr*sin(t)) for t in [pi/2*q/k for q in range(k+1)]]+[(CX+w-rr+rr*sin(t),yb+rr-rr*cos(t)) for t in [pi/2*q/k for q in range(k+1)]]+[(CX+w,yf)]
def sheet(path,z0,z1,mat,flip=False):
    n=len(path);V=[(x,y,z0) for x,y in path]+[(x,y,z1) for x,y in path];F=[(i,i+1,n+i+1,n+i) for i in range(n-1)];return reg(new('sheet',V,[f[::-1] for f in F] if flip else F),mat)
def rrect(cx,cy,a,b,rr,k=4):
    o=[]
    for sx,sy,t0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)):o+=[(cx+sx*(a-rr)+rr*cos(t0+pi/2*q/k),cy+sy*(b-rr)+rr*sin(t0+pi/2*q/k)) for q in range(k+1)]
    return o
WX,WW,WZ,WH=-.12,.92,1.30,.46   # window centre, width, height of its centre, height
DX,DW,DH=1.32,.94,2.08
PC=1
sheet(ushape(HW,YF,YB,.55),-.55,CH,'plaster')                                         # outer wall
slab(rrect(CX,(YF+YB)/2+.22,HW+.30,(YF-YB)/2+.52,.62),CH,CH+.17,'stone',.05,2)          # roof
slab(rrect(CX,(YF+YB)/2+.22,HW+.14,(YF-YB)/2+.36,.50),CH-.03,CH,'oak',0)               # its timber underside
slab(rrect(CX-.0,-7.35,1.15,1.25,.35),-.42,-.02,'stone',.05,2)                          # the step across
x0,x1=CX-HW,CX+HW;a0,a1=WX-WW/2,WX+WW/2;d0,d1=DX-DW/2,DX+DW/2;ya,yb_=YF-.13,YF
gx=[x0,a0,a1,d0,d1,x1];gz=[0,WZ-WH/2,WZ+WH/2,DH,CH];solid=lambda i,j:0<=i<5 and 0<=j<4 and not(i==1 and j==1) and not(i==3 and j<3);V=[(x,y,z) for y in(ya,yb_) for z in gz for x in gx];F=[];id_=lambda k,i,j:k*30+j*6+i
for i in range(5):
    for j in range(4):
        if not solid(i,j):continue
        F+=[(id_(0,i,j),id_(0,i+1,j),id_(0,i+1,j+1),id_(0,i,j+1)),(id_(1,i+1,j),id_(1,i,j),id_(1,i,j+1),id_(1,i+1,j+1))]
reg(new('front',V,F),'oak',smooth=False) # one front wall with two openings; the timber frames cover the cut edges
box(x0,x1,ya,yb_,-.55,0,'stone')
for q in((a0-.07,a1+.07,WZ+WH/2-.012,WZ+WH/2+.07),(a0-.07,a1+.07,WZ-WH/2-.07,WZ-WH/2+.012),(a0-.07,a0+.012,WZ-WH/2+.012,WZ+WH/2-.012),(a1-.012,a1+.07,WZ-WH/2+.012,WZ+WH/2-.012)):box(q[0],q[1],ya-.035,yb_+.05,q[2],q[3],'walnut',.008)
for q in((d0-.07,d1+.07,DH-.012,DH+.07),(d0-.07,d0+.012,0,DH-.012),(d1-.012,d1+.07,0,DH-.012)):box(q[0],q[1],ya,yb_+.045,q[2],q[3],'walnut',.008)
# slats: from the terrace they hide the room; within about two metres you look down between them
SD,SP,SL=.115,.0265,.325;nz=int(WH/SP)
for i in range(-2,nz+3):
    z=WZ-WH/2+(i+.5)*SP;y0,y1=YF-.122,YF-.122+SD;t=.0028;h=SL*SD/2
    if z-h<WZ-WH/2 or z+h>WZ+WH/2:continue
    V=[(x,y,zz) for x in(a0,a1) for y,zz in((y0,z-h-t),(y1,z+h-t),(y1,z+h+t),(y0,z-h+t))];reg(new('slat',V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),'oak',smooth=False)
box(a0,a1,YF-.122,YF-.02,WZ-WH/2,WZ-WH/2+.028,'walnut');box(a0,a1,YF-.10,YF,WZ+WH/2-.030,WZ+WH/2,'walnut')
lathe([(0,0),(.055,0)],'glow',(DX,YF+.30,CH-.034),n=12)
for a,r_,z,s,sz in((-172,11.6,-1.35,1.5,.7),(171,11.9,-1.4,1.6,.7),(-166,9.2,-1.2,1.3,.7),(164,9.4,-1.15,1.25,.7)):x,y=P(r_,rad(a));rock(x,y,z,s,int(a)%17+1,sz)
for a,r_,z,h,sd in((-167,11.2,-1.2,3.9,8),(163,11.6,-1.4,4.4,9)):x,y=P(r_,rad(a));pine(x,y,z,h,sd)
PC=2
IW=HW-.14;IB=YB+.14
sheet(ushape(IW,ya,IB,.42),0,.95,'oak',True);sheet(ushape(IW,ya,IB,.42),.95,CH-.03,'plaster',True);sheet(ushape(IW-.022,ya,IB+.022,.40),.93,.975,'walnut',True);_t=ushape(IW-.022,ya,IB+.022,.40);_u=ushape(IW,ya,IB,.42);_n=len(_t);reg(new('rail',[(x,y,.975) for x,y in _t+_u],[(i,i+1,_n+i+1,_n+i)[::-1] for i in range(_n-1)]),'walnut',smooth=False)
fl=ushape(IW,ya,IB,.42);reg(new('floor',[(x,y,.002) for x,y in fl],[tuple(range(len(fl)))]),'walnut',smooth=False);reg(new('ceil',[(x,y,CH-.032) for x,y in fl],[tuple(range(len(fl)))[::-1]]),'oak',smooth=False)
TXY=(0,-9.72)
lathe(fillet([(0,0),(.26,0),(.24,.04),(.07,.12),(.06,.64),(.16,.70),(.56,.70),(.58,.725),(.56,.75),(0,.75)],.02),'oak',(*TXY,0),n=32)
for x,y in((TXY[0]-.92,-9.88),(TXY[0]+.92,-9.88)):lathe(fillet([(0,.0),(.17,.0),(.20,.06),(.20,.36),(0,.38)],.05),'walnut',(x,y,0),n=16);lathe(fillet([(.195,.36),(.21,.40),(.195,.45),(0,.47)],.03),'coral' if x>0 else 'fabric',(x,y,0),n=16)
for x,y in((TXY[0]-.30,TXY[1]-.10),(TXY[0]+.31,TXY[1]+.12)):lathe([(0,.0),(.036,.0),(.042,.03),(.040,.085),(.034,.085),(.034,.02)],'linen',(x,y,.75),n=12)
BZ=1.86;lathe([(0,BZ-.054)]+spl([(.012,BZ-.052),(.036,BZ-.036),(.047,BZ-.008),(.038,BZ+.024),(.022,BZ+.05)]),'glow',(*TXY,0),n=18);lathe([(.024,BZ+.045),(.026,BZ+.10),(.006,BZ+.115)],'brass',(*TXY,0),n=12);tube([(*TXY,BZ+.11),(*TXY,CH-.03)],.005,'walnut',4)
# the plan board on the back wall; the map on it is drawn by the page
MX,MZ,MW,MH=CX,1.56,1.42,1.30
box(MX-MW/2-.05,MX+MW/2+.05,IB,IB+.035,MZ-MH/2-.05,MZ+MH/2+.05,'walnut',.01)
reg(new('plan',[(MX-MW/2,IB+.037,MZ-MH/2),(MX+MW/2,IB+.037,MZ-MH/2),(MX+MW/2,IB+.037,MZ+MH/2),(MX-MW/2,IB+.037,MZ+MH/2)],[(3,2,1,0)]),'plan',smooth=False)
# a shelf on the right with charts in a tub, and one plant
box(CX+IW-.26,CX+IW,-10.35,-9.25,1.22,1.255,'walnut',.006)
lathe([(0,0)]+spl([(.05,0),(.095,.045),(.09,.11),(.04,.17),(.045,.20)]),'coral',(CX+IW-.13,-9.95,1.255),n=16);lathe(fillet([(0,0),(.06,0),(.08,.12),(.07,.2)],.02),'stone',(CX+IW-.13,-9.60,1.255),n=16)
lathe(fillet([(0,0),(.15,0),(.18,.34),(.16,.34),(.15,.05)],.02),'stone',(CX+IW-.30,-10.45,0),n=16)
for i,(dx,dy,h) in enumerate(((.05,.04,.74),(-.07,.02,.82),(.02,-.07,.66),(-.03,.08,.70))):tube([(CX+IW-.30+dx*.5,-10.45+dy*.5,.06),(CX+IW-.30+dx*1.6,-10.45+dy*1.6,h)],.028,['linen','plaster','linen','fabric'][i],8)
lathe(fillet([(0,0),(.13,0),(.17,.24),(.15,.24),(.14,.20),(0,.20)],.02),'plaster',(CX-IW+.32,-10.55,0),n=16);plant(CX-IW+.32,-10.55,.22,9,.46,.11,'leaf',.42,21)
PC=3 # the door stands just inside the opening and swings in on its right edge
def upright(o,x,y,z):o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rad(90),4,'X');return o
def rows(cx,cy,a,b,n):  # a rectangle outline with n points on each side
    c=[(cx+a,cy-b),(cx+a,cy+b),(cx-a,cy+b),(cx-a,cy-b)];return [(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n) for p,q in zip(c,c[1:]+c[:1]) for i in range(n)]
SZ_=1.50;upright(slab(rows(0,DH/2+.0,DW/2+.035,DH/2+.03,1),0,.05,'oak',0,hole=rows(0,SZ_,.17,.055,1)),DX,ya-.002,.0)
for z in(.28,1.86):box(DX-DW/2+.02,DX+DW/2-.02,ya-.075,ya-.05,z-.05,z+.05,'walnut',.008)
tube([(DX-DW/2+.10,ya+.035,.92),(DX-DW/2+.10,ya+.075,.95),(DX-DW/2+.10,ya+.075,1.17),(DX-DW/2+.10,ya+.035,1.20)],.011,'brass',6)
PC=4;box(DX-.20,DX+.20,ya-.072,ya-.055,SZ_-.075,SZ_+.075,'walnut',.006)
PC=5;box(DX-.78,DX+.10,ya-.125,ya-.080,1.02,1.12,'walnut',.014,2);lathe(fillet([(0,-.04),(.034,-.03),(.042,0),(.034,.03),(0,.04)],.012),'coral',(DX+.02,ya-.150,1.07),n=14)
PC=2
for x in(DX-DW/2-.17,):box(x-.05,x+.05,ya-.14,ya,.985,1.02,'brass',.006);box(x-.05,x+.05,ya-.14,ya-.128,1.02,1.08,'brass',.003)
exec(compile(open('/tmp/bld/grounds.py').read(),'grounds.py','exec'))
PC=0
# ---- merge into one object per light map: house and cabin shell; cabin inside; grounds; grotto inside. Water has none ----
GROUP=[0,0,1,1,1,1,2,2,2,3,4]
dg=bpy.context.evaluated_depsgraph_get();done=[[],[],[],[],[]]
for o in OBJ:
    e=o.evaluated_get(dg);m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=False,depsgraph=dg);m.transform(o.matrix_world);pc=o['pc'];at=m.attributes.new('pc','INT','FACE');at.data.foreach_set('value',[pc]*len(m.polygons));q=bpy.data.objects.new('n',m);done[GROUP[pc]].append(q)
for o in OBJ:bpy.data.objects.remove(o)
def finish(done,name,margin):
    for q in done:C.objects.link(q)
    bpy.ops.object.select_all(action='DESELECT')
    for q in done:q.select_set(True)
    bpy.context.view_layer.objects.active=done[0];bpy.ops.object.join();O=bpy.context.view_layer.objects.active;O.name=name;M=O.data
    if name in'XG':cull(M)
    # first UV: metres, projected along the main axis (planks run along Y); second: light map
    uv=M.uv_layers.new(name='UVMap') if not M.uv_layers else M.uv_layers[0]
    for p in M.polygons:
        nn=p.normal;a=max(range(3),key=lambda i:abs(nn[i]));mn=M.materials[p.material_index].name;cab=p.center.y<-7.9 or name in'XGW'
        for li in p.loop_indices:
            c=M.vertices[M.loops[li].vertex_index].co
            if mn=='plan':t=(.5-(c.x-MX)/MW,.5+(c.z-MZ)/MH)
            elif a==2:t=(c.x,c.y)
            else:t=(math.atan2(c.x,c.y)*5.5 if math.hypot(c.x,c.y)>3.6 and not cab else (c.y if a==0 else c.x),c.z)
            uv.data[li].uv=t
    bm=bmesh.new();bm.from_mesh(M);bm.normal_update();dl=[f for f in bm.faces if (f.normal.z<-.9 and f.calc_center_median().z<.0005) or (name in'AB' and f.normal.z>.9 and f.calc_center_median().z>3.36)];bmesh.ops.delete(bm,geom=dl,context='FACES')
    lay=bm.faces.layers.int['pc'];cnt={}
    for f in bm.faces:cnt[f[lay]]=cnt.get(f[lay],0)+len(f.verts)-2
    print('TRIS',{NAMES[k]:v for k,v in cnt.items()});bm.to_mesh(M);bm.free()
    if name=='W' or 'count' in sys.argv or MODE=='view':return O
    l2=M.uv_layers.new(name='Light');M.uv_layers.active=l2
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=rad(60),island_margin=.0016,area_weight=.2,correct_aspect=True,scale_to_bounds=False);bpy.ops.mesh.select_all(action='DESELECT')
    bm=bmesh.from_edit_mesh(M);lt=bm.faces.layers.int['lt']
    for f in bm.faces:
        if f[lt]:f.select=True
    bmesh.update_edit_mesh(M)
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.002);bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale()
    bm=bmesh.from_edit_mesh(M);uvl=bm.loops.layers.uv['Light'];small={i for i,m in enumerate(M.materials) if m.name in('leaf','leaf2','maple','blossom','pine')}
    for f in bm.faces:
        if f.material_index in small:
            for lp in f.loops:lp[uvl].uv*=.28
    bmesh.update_edit_mesh(M)
    bpy.ops.uv.pack_islands(margin=margin,margin_method='FRACTION',shape_method='CONVEX',rotate=True);bpy.ops.object.mode_set(mode='OBJECT');return O
A_=finish(done[0],'A',.0022);B_=finish(done[1],'B',.0040);X_=finish(done[2],'X',.0022);G_=finish(done[3],'G',.0040);W_=finish(done[4],'W',0)
if 'count' in sys.argv:sys.exit()
# ---- light: the same sun and sky as the view ----
sd=Vector((sin(rad(-74))*cos(rad(31)),cos(rad(-74))*cos(rad(31)),sin(rad(31))));su=bpy.data.lights.new('sun','SUN');su.energy=5.4;su.color=(1,.81,.57);su.angle=.03;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=sd.to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links
pn=np.load('/tmp/bld/out/pano_env.npy').astype(np.float32);h_,w_=pn.shape[:2];im=bpy.data.images.new('pano',w_,h_,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.concatenate([pn[::-1],np.ones((h_,w_,1),np.float32)],-1).ravel());ev=N.new('ShaderNodeTexEnvironment');ev.image=im;mp=N.new('ShaderNodeMapping');tc=N.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value=(0,0,-pi/2);L.new(tc.outputs['Generated'],mp.inputs[0]);L.new(mp.outputs[0],ev.inputs[0]);L.new(ev.outputs[0],N['Background'].inputs[0]);N['Background'].inputs[1].default_value=1.05
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.sample_clamp_indirect=2.;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False;S.cycles.use_light_tree=True;S.cycles.diffuse_bounces=5;S.cycles.use_denoising=True
bl=bpy.data.lights.new('bulb','POINT');bl.energy=26;bl.color=(1,.79,.56);bl.shadow_soft_size=.045;bo=bpy.data.objects.new('bulb',bl);C.objects.link(bo);bo.location=(*TXY,BZ-.11)
for nm,p,e,c,q in(('lamp',(QX-.55,QY-2.05,1.62),9,(1,.72,.45),.06),('fire',(FX,FY,.78),14,(1,.55,.25),.16),('candles',(QX+1.75,QY+1.2,.95),5,(1,.70,.42),.10),('bathglow',(QX,QY,.35),16,(.30,.95,.90),.5),('tubglow',(JX,JY,JZ+.75),14,(.35,.9,1),.5)):
    l=bpy.data.lights.new(nm,'POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new(nm,l);C.objects.link(o);o.location=p
if MODE=='view':
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;S.render.resolution_x,S.render.resolution_y=1280,720;S.cycles.samples=20;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.75
    for i,(e,a,f) in enumerate((((.6,-5.4,1.75),(-.35,1.5,1.05),76),((3.9,-3.0,1.7),(-2.2,.6,1.1),76),((0,-2.9,1.68),(0,1.2,.9),72),((-3.2,2.9,1.7),(1.6,-3.2,1.35),78),((-.2,-4.3,1.7),(.5,-9,1.25),60),((WX,YF+.85,1.66),(WX+.05,-10.0,1.02),58),((CX+.9,-10.5,1.6),(CX-.5,-8.3,1.15),80),((-1.2,-8.6,1.6),(1.1,-10.6,1.2),80),((2.1,-4.6,1.85),(.2,1.4,1.2),90),((5.9,-.6,1.7),(14.5,.6,1.5),84),((12.6,-3.2,1.7),(7.6,8,1.4),84),((13.95,.95,1.66),(18.6,.1,.6),60),((QX+1.6,QY-1.6,1.6),(15,.6,1.2),90),((JX-.6,JY+1.4,JZ+1.5),(7,2,.6),90),(tuple(JP(5.2))+(JZ+1.7,),(JX,JY,JZ+.6),76),((9.6,3.5,1.7),(6.9,12,1.9),70))):
        if len(sys.argv)>2 and str(i) not in sys.argv[2].split(','):continue
        co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(a)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.render.filepath='/tmp/bld/out/n%d.png'%i;bpy.ops.render.render(write_still=True)
else:
    SZ,SPP,NM=int(sys.argv[2]),int(sys.argv[3]),(sys.argv[4] if len(sys.argv)>4 else 'ABTXG');import time
    S.render.bake.use_pass_direct=True;S.render.bake.use_pass_indirect=True;S.render.bake.use_pass_color=False
    def bake(O,sz,spp,out,mar):
        t0=time.time();S.cycles.samples=spp;im=bpy.data.images.new(out,sz,sz,float_buffer=True);im.colorspace_settings.name='Linear Rec.709'
        for m in O.data.materials:
            t=m.node_tree.nodes.get('BK') or m.node_tree.nodes.new('ShaderNodeTexImage');t.name='BK';t.image=im;m.node_tree.nodes.active=t
        bpy.ops.object.select_all(action='DESELECT');O.select_set(True);bpy.context.view_layer.objects.active=O;S.render.bake.margin=mar;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=mar)
        a=np.empty(sz*sz*4,np.float32);im.pixels.foreach_get(a);np.save('/tmp/bld/out/%s.npy'%out,a.reshape(sz,sz,4)[::-1,:,:3]);print('bake',out,time.time()-t0,flush=True)
    if 'X' in NM:bake(X_,SZ,SPP,'lightx',6)
    if 'G' in NM:bake(G_,SZ//2,SPP*2,'lightg',6)
    if 'B' in NM:bake(B_,SZ//2,SPP*2,'lightr',6)
    if 'A' in NM:bake(A_,SZ,SPP,'light',6)
    if 'T' in NM:
        pb=new('bp',[(-BW/2,-BD/2,.858),(BW/2,-BD/2,.858),(BW/2,BD/2,.858),(-BW/2,BD/2,.858)],[(0,1,2,3)]);u=pb.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))];mb=bpy.data.materials.new('mb');mb.use_nodes=True;mb.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.45,.42,.36,1);pb.data.materials.append(mb);bake(pb,512,SPP*2,'lightb',2);bpy.data.objects.remove(pb)
# ---- one object per part, so the page can hide the inside and move the door ----
bpy.ops.object.select_all(action='DESELECT');parts=[]
for O in(A_,B_,X_,G_,W_):
    ids=np.empty(len(O.data.polygons),np.int32);O.data.attributes['pc'].data.foreach_get('value',ids)
    for k in sorted(set(ids.tolist())):
        m=O.data.copy();bm=bmesh.new();bm.from_mesh(m);lay=bm.faces.layers.int['pc'];bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[lay]!=k],context='FACES');bm.to_mesh(m);bm.free();m.uv_layers[0].active_render=True
        for nm in('pc','lt'):
            if nm in m.attributes:m.attributes.remove(m.attributes[nm])
        o=bpy.data.objects.new(NAMES[k],m);C.objects.link(o);parts.append(o)
for m in bpy.data.materials:
    if m.node_tree:
        for t in [t for t in m.node_tree.nodes if t.type=='TEX_IMAGE']:m.node_tree.nodes.remove(t)
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]
bpy.ops.export_scene.gltf(filepath='/tmp/bld/out/near.glb',use_selection=True,export_format='GLB',export_apply=False,export_yup=True,export_normals=True,export_texcoords=True,export_materials='EXPORT')
import os;print('glb',os.path.getsize('/tmp/bld/out/near.glb'))
