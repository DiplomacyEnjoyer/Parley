import bpy,bmesh,math,sys,numpy as np
from mathutils import Vector,Matrix,Euler
from math import pi,sin,cos,radians as rad
MODE=sys.argv[1] # 'view' or 'bake'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
TIN=dict(oak=(.50,.315,.175),walnut=(.200,.115,.066),plaster=(.72,.625,.50),stone=(.50,.475,.43),leaf=(.060,.125,.040),leaf2=(.17,.055,.045),maple=(.20,.24,.055),bark=(.16,.11,.075),fabric=(.055,.150,.215),linen=(.62,.53,.42),brass=(.62,.42,.18),coral=(.70,.20,.115),rock=(.235,.215,.19),moss=(.115,.155,.045),glow=(1,.80,.55),pine=(.035,.075,.036),soil=(.05,.035,.025))
MATS={}
for n,c in TIN.items():
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c+(1,);b.inputs['Roughness'].default_value=.6
    if n=='glow':b.inputs['Emission Color'].default_value=c+(1,);b.inputs['Emission Strength'].default_value=9
    MATS[n]=m
OBJ=[]
def reg(o,mat,bev=0,seg=3,smooth=True,sub=0):
    o.data.materials.clear();o.data.materials.append(MATS[mat])
    if bev:
        md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=seg;md.limit_method='ANGLE';md.angle_limit=rad(35);md.harden_normals=False
    if sub:
        md=o.modifiers.new('s','SUBSURF');md.levels=md.render_levels=sub
    if smooth:o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if bev:
        md=o.modifiers.new('w','WEIGHTED_NORMAL');md.keep_sharp=False
    OBJ.append(o);return o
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
def arc(r0,r1,a0,a1,z0,z1,mat,bev=.03,n=None,cap=True,seg=3):
    n=n or max(6,int(abs(a1-a0)*max(r0,r1)/.16));A=[a0+(a1-a0)*i/n for i in range(n+1)];w=abs(r1-r0)/2;mid=(r0+r1)/2;pts=[P(r1,a) for a in A]
    if cap:
        for e,sg in ((a1,1),(a0,-1)):
            if sg==-1:pts+=[P(r0,a) for a in reversed(A)]
            c=P(mid,e);d=(cos(e)*sg,-sin(e)*sg);r=(sin(e)*sg,cos(e)*sg);pts+=[(c[0]+d[0]*w*sin(q)+r[0]*w*cos(q),c[1]+d[1]*w*sin(q)+r[1]*w*cos(q)) for q in [pi*k/8 for k in range(1,8)]]
    else:pts+=[P(r0,a) for a in reversed(A)]
    return slab(pts[::-1],z0,z1,mat,bev,seg)
def lathe(prof,mat,at=(0,0,0),n=32,sx=1,sy=1):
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
def fillet(p,r=.02,k=3):  # round the corners of a profile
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
def pillow(s,t,mat,n=14):  # a soft stuffed square, standing on its edge, facing Y
    V=[];F=[];g=[-cos(pi*i/n) for i in range(n+1)]
    for sd in(1,-1):
        o=len(V)
        for v in g:
            for u in g:pin=1-.09*(u*u*(1-v*v)+0*v)-.0;pv=1-.09*(v*v*(1-u*u));h=((1-u*u)*(1-v*v))**.42;V.append((u*s*(1-.08*(1-v*v)*u*u),sd*t*h,v*s*(1-.08*(1-u*u)*v*v)))
        for j in range(n):
            for i in range(n):q=(o+j*(n+1)+i,o+j*(n+1)+i+1,o+(j+1)*(n+1)+i+1,o+(j+1)*(n+1)+i);F.append(q if sd<0 else q[::-1])
    o=new('pillow',V,F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(o.data);bm.free();return reg(o,mat)
def spl(p,k=6):  # a flowing curve through the points of a profile
    p=[p[0]]+list(p)+[p[-1]];o=[]
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for i in range(k):t=i/k;o.append(tuple(max(0,.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3)) for q in(0,1)))
    return o+[p[-1]]
# ---- floor ----
n=96;blob=[P(6.15+.55*max(0,-cos(a))+.12*sin(2*a+.5),a) for a in [2*pi*i/n for i in range(n)]][::-1]
D=4.05;ring=[P(D,a) for a in [2*pi*i/n for i in range(n)]][::-1]
slab(blob,-.55,0,'stone',.07,4,hole=ring);slab([P(D-.035,a) for a in [2*pi*i/n for i in range(n)]][::-1],-.3,.0,'oak',.012,2)
arc(D-.03,D+.0,0,2*pi-.001,-.05,.006,'brass',0,n=128,cap=False)
# ---- low wall and seat round the front ----
arc(5.25,5.85,rad(-62),rad(66),0,.36,'plaster',.05);arc(5.18,5.90,rad(-63.5),rad(67.5),.36,.43,'oak',.022)
arc(5.28,5.62,rad(-40),rad(-4),.43,.52,'fabric',.04,seg=4)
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
    w=R.uniform(.028,.05);h=R.uniform(.20,.28);x+=w/5.6*180/pi+.05;o=slab(sq(w/2,.085,12,16),0,h,['coral','linen','fabric','walnut','linen','plaster'][i%6],.004,1);p=on(x,1.385);o.matrix_world=Matrix.Translation(p)@Matrix.Rotation(-rad(x),4,'Z')
o=lathe([(0,.0),(.13,.0),(.13,.03),(0,.03)],'brass',(0,0,0));o.matrix_world=Matrix.Translation(on(-131,.812))@Matrix.Rotation(-rad(-131),4,'Z')@Matrix.Rotation(rad(82),4,'X')
# ---- timber fins, right and behind ----
for i in range(17):
    a=rad(98+i*4.1);x,y=P(5.65,a);o=slab(sq(.045,.17,7,20),.10,3.28,'oak',.012,2);o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(-a+rad(24),4,'Z')
arc(5.44,5.86,rad(95),rad(167),0,.10,'stone',.02)
# ---- the roof: one sweeping slab with a round opening over the table ----
n=120;A=[2*pi*i/n for i in range(n)]
def roofr(a):
    a=(a+pi)%(2*pi)-pi;f=max(0,cos(a+rad(38)));return 6.55-3.2*f**1.2+.3*sin(a-.4)*max(0,-cos(a))
OC=2.15;rf=[P(roofr(a),a) for a in A][::-1];oc=[(x*1.0,y-.0) for x,y in [P(OC,a) for a in A]][::-1]
slab(rf,3.42,3.66,'stone',.06,4,hole=oc);rin=[P(roofr(a)-.16,a) for a in A][::-1];oin=[P(OC+.16,a) for a in A][::-1];slab(rin,3.34,3.42,'oak',.02,2,hole=oin)
def strip(f,z,w=.022):
    for i in range(n):pass
    o=slab([P(f(a)+w,a) for a in A][::-1],z,z+.016,'glow',0,hole=[P(f(a),a) for a in A][::-1]);return o
strip(lambda a:OC+.08,3.395)
for a in(-150,-118,-84,84,118,150,180):lathe([(0,0),(.05,0)],'glow',P(4.4,rad(a))+(3.336,),n=16);lathe([(.05,.0),(.052,-.008),(.068,-.008),(.07,.004)],'brass',P(4.4,rad(a))+(3.34,),n=20)
for a in(72,):x,y=P(4.66,rad(a));lathe(fillet([(0,0),(.20,0),(.20,.05),(.135,.07),(.125,3.27),(.17,3.34)],.03),'oak',(x,y,0),n=28)
# ---- the war table ----
BW,BD=3.40,3.12;E=9
slab(sq(BW/2+.27,BD/2+.27,6,160),.74,.88,'oak',.055,5,hole=sq(BW/2-.008,BD/2-.008,30,160));slab(sq(BW/2+.04,BD/2+.04,30,96),.76,.82,'walnut',0)
o=lathe(fillet([(0,0),(.80,0),(.92,.05),(1.05,.30),(1.42,.62),(1.62,.745)],.12,5),'oak',(0,0,0),n=64,sx=1.06,sy=.97)
arc(1,1.02,0,1,-1,-.99,'brass',0) # keeps the brass slot used
# ---- stools ----
for x,y in((2.75,.75),(2.45,-1.85),(-2.75,-.95),(-1.1,-2.75)):lathe(fillet([(0,.0),(.17,.0),(.21,.06),(.21,.31),(.20,.33)],.05),'oak',(x,y,0));lathe(fillet([(.205,.33),(.215,.36),(.205,.42),(.13,.445),(0,.45)],.03),'fabric',(x,y,0))
# ---- planters and plants ----
def bowl(x,y,r,h):lathe(fillet([(0,0),(r*.62,0),(r*.86,h*.25),(r,h*.78),(r*.97,h),(r*.88,h),(r*.84,h*.86)],.04,4),'plaster',(x,y,0),n=40);lathe([(0,h*.86),(r*.86,h*.86)],'soil',(x,y,0))
def leaf(base,az,tilt,L,W,mat,droop=.9,notch=0):
    V=[];F=[];m=9;q=3
    for i in range(m+1):
        t=i/m;a=tilt-droop*t*t;s=L/m
        if i==0:c=Vector((0,0,0))
        else:c=c+Vector((cos(a)*s,0,sin(a)*s))
        w=W*(sin(pi*min(1,t*.93+.05))**.75)*(1-.25*t)
        for j in range(-q,q+1):
            u=j/q;V.append(c+Vector((-abs(u)*w*.25*(1 if notch else 0)-sin(a)*-abs(u)*w*.0,u*w,(abs(u)**1.3)*w*.42-.02*w*cos(j*2.2)*(t*9%2>1))))
    k=2*q+1
    for i in range(m):
        for j in range(k-1):F.append((i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j))
    M=Matrix.Translation(base)@Matrix.Rotation(az,4,'Z');return reg(new('leaf',[M@v for v in V],F),mat)
def plant(x,y,z,n,L,W,mat,h=.35,seed=1):
    r=np.random.default_rng(seed)
    for i in range(n):
        az=i*2.4+r.uniform(-.3,.3);t=1.25-.85*(i/n);s=r.uniform(.8,1.1);top=Vector((x+cos(az)*(.05+.28*i/n)*L,y+sin(az)*(.05+.28*i/n)*L,z+h*(1.25-.7*i/n)*s));tube([(x+cos(az)*.03,y+sin(az)*.03,z-.05),((x*1.3+top.x*.7)/2,(y*1.3+top.y*.7)/2,z+h*.55*s),top],.010,mat,5);leaf(top,az,t,L*s,W*s,mat,r.uniform(.9,1.5))
x,y=P(4.75,rad(-76));bowl(x,y,.52,.46);TX=(x,y)
x,y=P(4.85,rad(83));bowl(x,y,.44,.50);plant(x,y,.45,15,.72,.15,'leaf',.75,3)
x,y=P(4.75,rad(-101));bowl(x,y,.30,.32);plant(x,y,.29,12,.40,.10,'leaf2',.28,5)
x,y=P(4.98,rad(74));bowl(x,y,.26,.28);plant(x,y,.25,12,.34,.085,'leaf',.2,8)
x,y,_=on(-115,0);plant(x,y,1.40,9,.20,.05,'leaf',.10,9)
# a small maple in the left planter: the sun comes through it
r=np.random.default_rng(12);tips=[];TR=Vector((TX[0],TX[1],.4))
def branch(p,d,L,w,k):
    pts=[p];q=p.copy();v=d.copy()
    for i in range(6):v=(v+Vector((r.normal(0,.17),r.normal(0,.17),r.normal(.03,.10)))).normalized();q=q+v*L/6;pts.append(q.copy())
    tube(pts,lambda t:w*(1-.55*t),'bark',7 if k<2 else 5)
    if k>=2:tips.append((pts[-1],v));tips.append((pts[3],v))
    if k<3:
        for i in range(3 if k else 4):
            a=r.uniform(0,2*pi) if k else i*pi/2+r.uniform(-.3,.3);nd=(v*.62+Vector((cos(a),sin(a),r.uniform(.05,.45)))*.85).normalized();branch(pts[-1] if i%2==0 or k==0 else pts[4],nd,L*r.uniform(.56,.72),w*.52,k+1)
branch(TR,Vector((.10,.12,1)).normalized(),1.75,.058,0)
V=[];F=[]
for p,d in tips:
    for i in range(19):
        c=p+Vector(r.normal(0,1,3))*Vector((.20,.20,.10)).length*.62;a=r.uniform(0,2*pi);s=r.uniform(.060,.098);e=Euler((r.normal(0,.45),r.normal(0,.45),a)).to_matrix();b=len(V)
        V+=[c+e@(Vector(q)*s) for q in((-1,0,0),(-.25,.62,.10),(1.15,0,-.12),(-.25,-.62,.10),(.35,.28,.03),(.35,-.28,.03))];F+=[(b,b+5,b+4,b+1),(b,b+3,b+5),(b+5,b+2,b+4)]
reg(new('maple',V,F),'maple');print('maple tris',len(F)*1.3,len(tips))
# ---- a pendant in coral and a doorway glow at the back ----
x,y=P(3.9,rad(136));lathe(fillet([(.03,.16),(.10,.14),(.27,.03),(.28,0),(.26,0),(.09,.11)],.02),'coral',(x,y,2.25));lathe([(0,.07),(.05,.09)],'glow',(x,y,2.22));tube([(x,y,2.40),(x,y,3.35)],.006,'brass',6)
# ---- rocks, moss and pines just outside the wall ----
from mathutils import noise
def rock(x,y,z,s,seed,sz=.8):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
    for v in bm.verts:
        p=v.co*1.1+Vector((seed*3.1,seed,0));d=noise.fractal(p*.9,1,2,4)*.40+(abs(noise.noise(p*1.7))-.2)*.35;v.co*=1+d;v.co.z*=sz
    m=bpy.data.meshes.new('rock');bm.to_mesh(m);bm.free();o=bpy.data.objects.new('rock',m);C.objects.link(o);o.location=(x,y,z);o.scale=(s,s,s);o.rotation_euler=(0,0,seed*1.7);bpy.context.view_layer.update();reg(o,'rock');m.materials.append(MATS['moss'])
    for f in m.polygons:f.material_index=1 if f.normal.z>.62+.25*noise.noise(f.center*2.+Vector((seed,0,0))) else 0
    dc=o.modifiers.new('d','DECIMATE');dc.ratio=.42
for a,r_,z,s,sz in((-52,6.9,-.95,1.25,.75),(-41,7.6,-1.5,1.5,.8),(58,6.8,-.85,1.2,.8),(47,7.7,-1.5,1.55,.8),(72,7.1,-.6,1.35,.9),(-70,7.2,-.7,1.4,.95),(30,8.0,-2.3,1.5,.7),(-24,8.0,-2.4,1.5,.7),(4,8.3,-2.9,1.7,.6)):x,y=P(r_,rad(a));rock(x,y,z,s,int(a)%17+1,sz)
def pine(x,y,z,h,seed):
    r=np.random.default_rng(seed);tube([(x,y,z),(x+.05,y,z+h*.5),(x,y,z+h*.97)],lambda t:.035*h/2.5*(1-t*.9)+.004,'bark',6);V=[];F=[]
    for l in range(15):
        f=l/15;zc=z+h*(.16+.80*f);R_=h*.235*(1-f)**.8+.03;m=9
        for k in range(m):
            a=2*pi*(k+(l%2)*.5)/m+r.uniform(-.15,.15);L=R_*r.uniform(.82,1.12);w=R_*.42;b=len(V);c=Vector((x,y,zc));u=Vector((cos(a),sin(a),0));t=Vector((-sin(a),cos(a),0))
            V+=[c+Vector((0,0,.10*R_)),c+u*L*.55+t*w*.55-Vector((0,0,.22*R_)),c+u*L*.55-t*w*.55-Vector((0,0,.22*R_)),c+u*L-Vector((0,0,.36*R_)),c+u*L*.55-Vector((0,0,.10*R_))];F+=[(b,b+4,b+1),(b,b+2,b+4),(b+1,b+4,b+3),(b+4,b+2,b+3)]
    reg(new('pine',V,F),'pine',smooth=False)
for a,r_,z,h,sd in((-57,8.6,-2.0,3.7,1),(-47,9.8,-3.2,4.3,2),(54,8.5,-2.1,3.6,3),(64,9.1,-1.8,4.2,4),(43,10.2,-3.8,4.2,5),(-66,9.6,-1.9,4.6,6),(76,9.3,-1.6,4.5,7)):x,y=P(r_,rad(a));pine(x,y,z,h,sd)
# ---- merge into one object with a shared light map ----
for o in OBJ:
    bpy.context.view_layer.objects.active=o
dg=bpy.context.evaluated_depsgraph_get();done=[]
for o in OBJ:
    e=o.evaluated_get(dg);m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=False,depsgraph=dg);m.transform(o.matrix_world);q=bpy.data.objects.new('n',m);done.append(q)
for o in OBJ:bpy.data.objects.remove(o)
for q in done:C.objects.link(q)
bpy.ops.object.select_all(action='DESELECT')
for q in done:q.select_set(True)
bpy.context.view_layer.objects.active=done[0];bpy.ops.object.join();O=bpy.context.view_layer.objects.active;M=O.data
nt=sum(len(p.vertices)-2 for p in M.polygons);print('tris',nt);cnt={}
for p in M.polygons:cnt[M.materials[p.material_index].name]=cnt.get(M.materials[p.material_index].name,0)+len(p.vertices)-2
print(cnt)
# first UV: metres, projected along the main axis (planks run along Y); second: light map
uv=M.uv_layers.new(name='UVMap') if not M.uv_layers else M.uv_layers[0]
for p in M.polygons:
    nn=p.normal;a=max(range(3),key=lambda i:abs(nn[i]));mn=M.materials[p.material_index].name
    for li in p.loop_indices:
        c=M.vertices[M.loops[li].vertex_index].co
        if a==2:t=(c.x,c.y)
        else:
            h=math.atan2(c.x,c.y)*5.5 if math.hypot(c.x,c.y)>3.6 else (c.y if a==0 else c.x)
            t=(c.z,h) if mn=='oak' and c.z<3.3 and c.z>.5 and math.hypot(c.x,c.y)>4 and p.area>.02 and abs(nn.z)<.3 and False else (h,c.z)
        uv.data[li].uv=t
bm=bmesh.new();bm.from_mesh(M);bm.normal_update();dl=[f for f in bm.faces if (f.normal.z<-.9 and f.calc_center_median().z<.01) or (f.normal.z>.9 and f.calc_center_median().z>3.36)];print('never seen',len(dl),sum(f.calc_area() for f in dl));bmesh.ops.delete(bm,geom=dl,context='FACES');bm.to_mesh(M);bm.free()
l2=M.uv_layers.new(name='Light');M.uv_layers.active=l2
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=rad(60),island_margin=.0016,area_weight=.2,correct_aspect=True,scale_to_bounds=False);bpy.ops.mesh.select_all(action='DESELECT')
bm=bmesh.from_edit_mesh(M);lt=bm.faces.layers.int['lt'];ct=0
for f in bm.faces:
    if f[lt]:f.select=True;ct+=1
bmesh.update_edit_mesh(M);print('lathe faces',ct)
bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.002);bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();
bm=bmesh.from_edit_mesh(M);uvl=bm.loops.layers.uv['Light'];small={i for i,m in enumerate(M.materials) if m.name.split('.')[0] in('leaf','leaf2','maple','pine')}
for f in bm.faces:
    if f.material_index in small:
        for lp in f.loops:lp[uvl].uv*=.28
bmesh.update_edit_mesh(M)
bpy.ops.uv.pack_islands(margin=.0022,margin_method='FRACTION',shape_method='CONVEX',rotate=True);bpy.ops.uv.select_all(action='DESELECT');bpy.ops.uv.select_overlap();bm=bmesh.from_edit_mesh(M);ov={}
for f in bm.faces:
    if any(getattr(lp,'uv_select_vert',False) for lp in f.loops):k=(M.materials[f.material_index].name,tuple(round(v) for v in f.calc_center_median()));ov[k]=ov.get(k,0)+1
print('overlap',sum(ov.values()),sorted(ov.items(),key=lambda x:-x[1])[:12])
bpy.ops.object.mode_set(mode='OBJECT')
q=np.empty(len(M.loops)*2,np.float32);M.uv_layers['Light'].uv.foreach_get('vector',q);print('uv',q.min(),q.max())
# ---- light: the same sun and sky as the view ----
sd=Vector((sin(rad(-74))*cos(rad(31)),cos(rad(-74))*cos(rad(31)),sin(rad(31))));su=bpy.data.lights.new('sun','SUN');su.energy=5.4;su.color=(1,.84,.64);su.angle=.03;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=sd.to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links
pn=np.load('/tmp/bld/out/pano_env.npy').astype(np.float32);h_,w_=pn.shape[:2];im=bpy.data.images.new('pano',w_,h_,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.concatenate([pn[::-1],np.ones((h_,w_,1),np.float32)],-1).ravel());ev=N.new('ShaderNodeTexEnvironment');ev.image=im;mp=N.new('ShaderNodeMapping');tc=N.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value=(0,0,-pi/2);L.new(tc.outputs['Generated'],mp.inputs[0]);L.new(mp.outputs[0],ev.inputs[0]);L.new(ev.outputs[0],N['Background'].inputs[0]);N['Background'].inputs[1].default_value=1.05
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.sample_clamp_indirect=2.;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False;S.cycles.use_light_tree=True;S.cycles.diffuse_bounces=5;S.cycles.use_denoising=True
if MODE=='view':
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;S.render.resolution_x,S.render.resolution_y=1280,720;S.cycles.samples=20;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.75
    for i,(e,a,f) in enumerate((((.6,-5.4,1.75),(-.35,1.5,1.05),76),((3.9,-3.0,1.7),(-2.2,.6,1.1),76),((0,-2.9,1.68),(0,1.2,.9),72),((-3.2,2.9,1.7),(1.6,-3.2,1.35),78))):
        if len(sys.argv)>2 and str(i) not in sys.argv[2]:continue
        co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(a)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.render.filepath='/tmp/bld/out/n%d.png'%i;bpy.ops.render.render(write_still=True)
else:
    SZ=int(sys.argv[2]);S.cycles.samples=int(sys.argv[3]);im=bpy.data.images.new('lm',SZ,SZ,float_buffer=True);im.colorspace_settings.name='Linear Rec.709'
    for m in M.materials:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.nodes.active=t
    S.render.bake.use_pass_direct=True;S.render.bake.use_pass_indirect=True;S.render.bake.use_pass_color=False;S.render.bake.margin=6
    import time;t0=time.time();bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6);print('bake',time.time()-t0)
    a=np.empty(SZ*SZ*4,np.float32);im.pixels.foreach_get(a);np.save('/tmp/bld/out/light.npy',a.reshape(SZ,SZ,4)[::-1,:,:3])
    pb=new('bp',[(-BW/2,-BD/2,.858),(BW/2,-BD/2,.858),(BW/2,BD/2,.858),(-BW/2,BD/2,.858)],[(0,1,2,3)]);u=pb.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))];mb=bpy.data.materials.new('mb');mb.use_nodes=True;mb.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.45,.42,.36,1);pb.data.materials.append(mb);ib=bpy.data.images.new('lb',512,512,float_buffer=True);ib.colorspace_settings.name='Linear Rec.709';t=mb.node_tree.nodes.new('ShaderNodeTexImage');t.image=ib;mb.node_tree.nodes.active=t
    bpy.ops.object.select_all(action='DESELECT');pb.select_set(True);bpy.context.view_layer.objects.active=pb;S.cycles.samples=int(sys.argv[3])*2;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=2);a=np.empty(512*512*4,np.float32);ib.pixels.foreach_get(a);np.save('/tmp/bld/out/lightb.npy',a.reshape(512,512,4)[::-1,:,:3]);bpy.data.objects.remove(pb);bpy.context.view_layer.objects.active=O
bpy.ops.object.select_all(action='DESELECT');O.select_set(True);M.uv_layers[0].active_render=True
for m in M.materials:
    for t in [t for t in m.node_tree.nodes if t.type=='TEX_IMAGE']:m.node_tree.nodes.remove(t)
bpy.ops.export_scene.gltf(filepath='/tmp/bld/out/near.glb',use_selection=True,export_format='GLB',export_apply=False,export_yup=True,export_normals=True,export_texcoords=True,export_materials='EXPORT')
import os;print('glb',os.path.getsize('/tmp/bld/out/near.glb'))
