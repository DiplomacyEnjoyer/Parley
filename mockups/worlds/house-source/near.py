# The refined villa: main room, planning shack, garden, grotto and sky jacuzzi. Builds the shapes, paints the light, writes one model.
# python near.py view 0,1,2 | view count | bake 2048 192 [ABTXG]
import bpy,bmesh,math,sys,numpy as np
from mathutils import Vector,Matrix,Euler
from math import pi,sin,cos,radians as rad
MODE=sys.argv[1] # 'view' or 'bake'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
TIN=dict(oak=(.50,.315,.175),walnut=(.200,.115,.066),plaster=(.72,.625,.50),stone=(.50,.475,.43),leaf=(.060,.125,.040),leaf2=(.17,.055,.045),maple=(.20,.24,.055),bark=(.16,.11,.075),fabric=(.055,.150,.215),linen=(.62,.53,.42),brass=(.62,.42,.18),coral=(.70,.20,.115),rock=(.235,.215,.19),moss=(.115,.155,.045),glow=(1,.80,.55),plan=(.62,.55,.42),pine=(.035,.075,.036),soil=(.05,.035,.025),blossom=(.50,.24,.22),flame=(1,.50,.16),pool=(.05,.17,.17),bath=(.05,.42,.42),tub=(.05,.40,.46),ink=(.03,.03,.035),aqua=(.05,.17,.17),wallmap=(.42,.38,.30))
MATS={}
for n,c in TIN.items():
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c+(1,);b.inputs['Roughness'].default_value=.6
    if n in('glow','flame','bath','tub'):b.inputs['Emission Color'].default_value=c+(1,);b.inputs['Emission Strength'].default_value={'glow':9,'flame':14,'bath':1.5,'tub':1.1}[n]
    MATS[n]=m
OBJ=[];PC=0 # which part a shape belongs to: 0 house, 1 cabin shell, 2 cabin inside, 3 door, 4 slot cover, 5 bar
NAMES=['house','shell','inside','door','cover','bar','grounds','ribs','gate','grotto','water','roof','man']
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
# ---- planters, plants, rocks and pines ----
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
from mathutils import noise
def rock(x,y,z,s,seed,sz=.8):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
    for v in bm.verts:
        p=v.co*1.1+Vector((seed*3.1,seed,0));d=noise.fractal(p*.9,1,2,4)*.40+(abs(noise.noise(p*1.7))-.2)*.35;v.co*=1+d;v.co.z*=sz
    m=bpy.data.meshes.new('rock');bm.to_mesh(m);bm.free();o=bpy.data.objects.new('rock',m);C.objects.link(o);o.location=(x,y,z);o.scale=(s,s,s);o.rotation_euler=(0,0,seed*1.7);bpy.context.view_layer.update();reg(o,'rock');m.materials.append(MATS['moss'])
    for f in m.polygons:f.material_index=1 if f.normal.z>.62+.25*noise.noise(f.center*2.+Vector((seed,0,0))) else 0
    dc=o.modifiers.new('d','DECIMATE');dc.ratio=.24
def pine(x,y,z,h,seed,nl=11,nk=8):
    r=np.random.default_rng(seed);tube([(x,y,z),(x+.05,y,z+h*.5),(x,y,z+h*.97)],lambda t:.035*h/2.5*(1-t*.9)+.004,'bark',4);V=[];F=[]
    for l in range(nl):
        f=l/nl;zc=z+h*(.16+.80*f);R_=h*.235*(1-f)**.8+.03;m=nk
        for k in range(m):
            a=2*pi*(k+(l%2)*.5)/m+r.uniform(-.15,.15);L=R_*r.uniform(.82,1.12);w=R_*.42;b=len(V);c=Vector((x,y,zc));u=Vector((cos(a),sin(a),0));t=Vector((-sin(a),cos(a),0))
            V+=[c+Vector((0,0,.10*R_)),c+u*L*.55+t*w*.55-Vector((0,0,.22*R_)),c+u*L*.55-t*w*.55-Vector((0,0,.22*R_)),c+u*L-Vector((0,0,.36*R_)),c+u*L*.55-Vector((0,0,.10*R_))];F+=[(b,b+4,b+1),(b,b+2,b+4),(b+1,b+4,b+3),(b+4,b+2,b+3)]
    reg(new('pine',V,F),'pine',smooth=False)

def box(x0,x1,y0,y1,z0,z1,mat,bev=0,seg=1):
    V=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))];return reg(new('box',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),mat,bev,seg,smooth=bev>0)
def shift(n0,x,y):  # move everything made since n0
    for o in OBJ[n0:]:o.matrix_world=Matrix.Translation((x,y,0))@o.matrix_world
# ================= the main room: open all the way round, on a shoulder of the mountain =================
# One solid piece only, the hearth with the hanging map. +Y looks down the valley; angles run from +Y toward +X.
def leafy(x,y,z,n,L,W,h,seed,mt='leaf'):  # arching blades, light enough to use a lot of
    q=np.random.default_rng(seed)
    for i in range(n):
        a=i*2.4+q.uniform(-.3,.3);V=[];F=[];l=L*q.uniform(.75,1.15);t0=1.40-.95*i/n;m=4
        for j in range(m+1):
            t=j/m;ang=t0-1.25*t*t;c=Vector((0,0,z+h*(1-.7*i/n))) if j==0 else c+Vector((cos(ang),0,sin(ang)))*l/m;w=W*sin(pi*min(1,t*.93+.05))**.7;V+=[c+Vector((0,-w,.25*w)),c,c+Vector((0,w,.25*w))] if j<m else [c]
        for j in range(m-1):F+=[(j*3,j*3+1,j*3+4,j*3+3),(j*3+1,j*3+2,j*3+5,j*3+4)]
        k=(m-1)*3;F+=[(k,k+1,k+3),(k+1,k+2,k+3)];o=reg(new('leaf',V,F),mt);o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')
def tree(TR,d,L,w,seed,leaves,size,mt):
    r=np.random.default_rng(seed);tips=[]
    def br(p,d,L,w,k):
        pts=[p];q=p.copy();v=d.copy()
        for i in range(5):v=(v+Vector((r.normal(0,.15),r.normal(0,.15),r.normal(.03,.10)))).normalized();q=q+v*L/5;pts.append(q.copy())
        tube(pts if k<1 else pts[::2]+[pts[-1]],lambda t:w*(1-.55*t),'bark',7 if k<1 else 4)
        if k>=2:tips.extend(((pts[-1],v),(pts[3],v)))
        else:
            for i in range(4 if k==0 else 3):a=i*2*pi/(4-k)+r.uniform(-.4,.4)+k;br(pts[-1] if i%2==0 or k==0 else pts[3],(v*.55+Vector((cos(a),sin(a),r.uniform(.0,.35)))*.85).normalized(),L*r.uniform(.56,.72),w*.52,k+1)
    br(TR,d.normalized(),L,w,0);V=[];F=[]
    for p,d in tips:
        for i in range(leaves):
            c=p+Vector(r.normal(0,1,3))*.27;a=r.uniform(0,2*pi);s=r.uniform(.085,.135)*size;e=Euler((r.normal(0,.45),r.normal(0,.45),a)).to_matrix();b=len(V);V+=[c+e@(Vector(q)*s) for q in((-1,0,0),(-.1,.58,.12),(1.15,0,-.12),(-.1,-.58,.12))];F+=[(b,b+2,b+1),(b,b+3,b+2)]
    reg(new('leaves',V,F),mt)
def beam(path,w,d,m,a):
    V=[];F=[];n=len(path);t=Vector((cos(a),-sin(a),0))
    for i,(r_,z) in enumerate(path):
        r0,z0=path[max(i-1,0)];r1,z1=path[min(i+1,n-1)];g=Vector((r1-r0,z1-z0)).normalized();D=d/2
        for sr,sw in((-1,-1),(-1,1),(1,1),(1,-1)):rr,zz=r_-g.y*D*sr,z+g.x*D*sr;V.append(Vector((*P(rr,a),zz))+t*w/2*sw)
    for i in range(n-1):
        for k in range(4):F.append((i*4+k,i*4+(k+1)%4,i*4+4+(k+1)%4,i*4+4+k))
    F+=[(3,2,1,0),(4*n-4,4*n-3,4*n-2,4*n-1)];o=new('beam',V,F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    top=[f for f in bm.faces if f.normal.z>.55 and len(f.verts)==4];bmesh.ops.delete(bm,geom=top,context='FACES');bm.to_mesh(o.data);bm.free();return reg(o,m,0,smooth=False)  # the side against the roof is never seen
def mv(o,x,y,z=0,rz=0):o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z');return o
def ND(a,r,f=0):x,y=P(r,rad(a));return Matrix.Translation((x,y,0))@Matrix.Rotation(-rad(a)+f,4,'Z')  # local +y points outwards
def put(o,M):o.matrix_world=M@o.matrix_world;return o
def bx(x0,x1,y0,y1,z0,z1,m,bev=.02,seg=1):return box(x0,x1,y0,y1,z0,z1,m,bev,seg)
def cushion(r0,r1,a0,a1,z,m,c=(0,0),h=.16):return mv(arc(r0,r1,a0,a1,z,z+h,m,.05),*c)
def pil(r,a,m,z=.72,c=(0,0),s=.25,lean=12):o=pillow(s,.13,m,6);x,y=P(r,rad(a));o.matrix_world=Matrix.Translation((c[0]+x,c[1]+y,z))@Euler((rad(lean),0,-rad(a))).to_matrix().to_4x4()
PC=0;HR=9.6;BZ=3.05;RI=6.35;ring=lambda r,c=(0,0),n=72:[(c[0]+r*sin(2*pi*i/n),c[1]+r*cos(2*pi*i/n)) for i in range(n)][::-1]
FL='flame';sp_=lambda p,k=4:spl(p,k)
# ---- floor with the conversation pit in it ----
PI_=(0,6.05);PR=2.35
def ring2(r,c,n=72):  # the same number of points as the floor edge, turned so the two line up
    o=[]
    for i in range(n):
        a=2*pi*i/n;d=(HR*sin(a)-c[0],HR*cos(a)-c[1]);q=math.hypot(*d);o.append((c[0]+r*d[0]/q,c[1]+r*d[1]/q))
    return o[::-1]
slab(ring(HR+.35),-.45,0,'stone',.07,1,hole=ring2(PR,PI_))
slab(ring(PR+.02,PI_,40),-.80,-.72,'oak',0);mv(arc(PR-.02,PR+.12,0,2*pi-.001,-.74,.03,'oak',.02,n=56,cap=False,seg=1),*PI_)
G=(rad(-148),rad(148));mv(arc(1.42,PR-.02,*G,-.72,-.36,'walnut',0),*PI_);cushion(1.38,PR-.30,*G,-.36,'fabric',PI_,.13);cushion(PR-.36,PR-.02,*G,-.36,'fabric',PI_,.40)
for a,m in((-120,'coral'),(-104,'linen'),(-40,'linen'),(38,'coral'),(56,'linen'),(118,'linen')):pil(PR-.52,a,m,.02,PI_,.23,16)
for i,z in enumerate((-.24,-.48)):mv(arc(PR-.38-.34*i,PR+.03,rad(158),rad(202),-.8,z,'oak',.02,seg=1),*PI_)
lathe(fillet([(0,0),(.42,0),(.62,.20),(.66,.34),(.56,.34),(.50,.24),(0,.22)],.04,1),'stone',(*PI_,-.72),n=28)
for i in range(6):a=i*1.1;lathe([(.0,.0),(.11,.09),(.08,.27),(.0,.58+.12*sin(i*2.1))],FL,(PI_[0]+cos(a)*.20*(i>0),PI_[1]+sin(a)*.20*(i>0),-.48),n=7)
arc(3.55,3.62,0,2*pi-.001,-.02,.006,'brass',0,n=56,cap=False);slab(ring(3.56),-.06,.004,'oak',.003,1)
# ---- the war table and stools ----
BW,BD=3.40,3.12
slab(sq(BW/2+.27,BD/2+.27,6,72),.74,.88,'oak',.055,3,hole=sq(BW/2-.008,BD/2-.008,30,72));slab(sq(BW/2+.04,BD/2+.04,30,40),.76,.82,'walnut',0);lathe(fillet([(0,0),(.80,0),(.92,.05),(1.05,.30),(1.42,.62),(1.62,.745)],.12,2),'oak',(0,0,0),n=36)
for a in range(6):x,y=P(2.62,rad(35+a*60+(6 if a%2 else -6)));lathe(fillet([(0,.0),(.17,.0),(.21,.06),(.21,.31),(.20,.33)],.05,1),'oak',(x,y,0),n=16);lathe(fillet([(.205,.33),(.215,.36),(.205,.42),(.13,.445),(0,.45)],.03,1),'fabric',(x,y,0),n=16)
# ---- the balcony: a deep crescent over the back half ----
A0,A1=rad(36),rad(84);BA=(A1,rad(262))
slab([P(HR+.2,a) for a in np.linspace(*BA,45)][::-1]+[P(RI,a) for a in np.linspace(*BA,45)],BZ-.26,BZ,'oak',.02,1);arc(RI-.05,RI+.05,*BA,BZ-.30,BZ+.03,'walnut',.015,n=44,seg=1);arc(RI+.25,RI+.29,rad(88),rad(260),BZ-.275,BZ-.262,'glow',0,n=44,cap=False)
arc(RI+.02,RI+.13,*BA,BZ+1.03,BZ+1.09,'walnut',.015,n=44,seg=1)
def bars(r,a0,a1,step,z,h,m,w=.013,n=4):
    k=max(1,round((a1-a0)*r/step))
    for i in range(k+1):x,y=P(r,a0+(a1-a0)*i/k);tube([(x,y,z),(x,y,z+h)],w,m,n)
bars(RI+.07,BA[0]+.02,BA[1]-.02,.30,BZ,1.04,'oak')
for a in(109,128,149,211,232,256):
    x,y=P(RI+.42,rad(a));lathe([(.13,0),(.115,BZ-.26)],'oak',(x,y,0),n=12);x,y=P(HR-.15,rad(a));lathe([(.12,0),(.10,5.45)],'oak',(x,y,0),n=12)
def rail(a0,a1,r,z=0):arc(r-.055,r+.055,rad(a0),rad(a1),z+1.02,z+1.08,'walnut',0);bars(r,rad(a0),rad(a1),.55,z,1.03,'brass',.011)
rail(107,148,HR+.12);rail(202,262,HR+.12);rail(86,262,HR+.08,BZ)
# the one solid piece: a stone hearth, open on both sides
M=ND(180,HR);put(bx(-1.75,1.75,-1.45,-.35,0,BZ-.25,'stone',.06,2),M)
for s,yy in((1,-.35),(-1,-1.45)):put(bx(-.85,.85,yy-.03,yy+.03,.45,1.25,'ink',0),M)
for i in range(7):put(lathe([(.0,.0),(.08,.07),(.055,.22),(.0,.44+.09*sin(i*2.3))],FL,(-.6+.2*i,-.24,.47),n=7),M)
put(bx(-1.0,1.0,-.36,-.02,.36,.45,'walnut',.02),M);put(bx(-1.0,1.0,-1.78,-1.44,.36,.45,'walnut',.02),M)
for i in range(7):put(lathe([(.0,.0),(.08,.07),(.055,.22),(.0,.44+.09*sin(i*2.9+1))],FL,(-.6+.2*i,-1.57,.47),n=7),M)
# the hanging map: a second board, upright, so nobody has to look down
MW2=2.95;MH2=MW2*BD/BW;MZ2=.34+MH2/2;MY2=-(RI-.12)
bx(-MW2/2-.10,MW2/2+.10,MY2-.05,MY2+.03,.34+MH2,.43+MH2,'walnut',.02);bx(-MW2/2-.05,MW2/2+.05,MY2-.045,MY2+.025,.29,.34,'walnut',.01)
reg(new('wm',[(-MW2/2,MY2,.34),(MW2/2,MY2,.34),(MW2/2,MY2,.34+MH2),(-MW2/2,MY2,.34+MH2)],[(3,2,1,0)]),'wallmap',smooth=False);bx(-MW2/2,MW2/2,MY2-.03,MY2-.005,.34,.34+MH2,'linen',0)
# left: a long bench along the open edge. Right: a counter to lean on
arc(HR-.95,HR-.08,rad(208),rad(250),0,.34,'walnut',.03,seg=1);cushion(HR-.98,HR-.10,rad(208),rad(250),.34,'coral',h=.14)
for q,m in((212,'linen'),(219,'fabric'),(233,'linen'),(241,'coral'),(247,'linen')):pil(HR-.22,q,m)
arc(HR-.52,HR+.02,rad(111),rad(146),1.02,1.10,'stone',.03);arc(HR-.36,HR-.10,rad(112),rad(145),0,1.02,'oak',.02,seg=1)
for i in range(5):x,y=P(HR-.25,rad(115+i*7));lathe([(0,0),(.04,.01),(.045,.16),(.018,.21),(.018,.27),(0,.27)],['fabric','coral','brass','linen'][i%4],(x,y,1.10),n=10)
for a in(117,130,142):x,y=P(HR-.3,rad(a));lathe([(sin(t)*.10,-cos(t)*.13) for t in np.linspace(0,pi,9)],'glow',(x,y,2.15),n=16);tube([(x,y,2.27),(x,y,2.8)],.005,'brass',4)
# ---- the stair, curved along the right edge up to the balcony ----
NS=17
for i in range(NS):
    a=A0+(A1-A0)*i/NS;z=BZ*(i+1)/NS;b=a+(A1-A0)/NS+.018;slab([P(HR+.05,a),P(HR+.05,b),P(7.75,b),P(7.75,a)][::-1],z-.09,z,'oak',.012,1);x,y=P(7.82,a+.02);tube([(x,y,z),(x,y,z+1.0)],.012,'oak',4);x,y=P(HR,a+.02);tube([(x,y,z),(x,y,z+1.0)],.010,'brass',4)
for r_ in(7.82,HR):tube([Vector((*P(r_,A0+(A1-A0)*t),BZ*(t*NS+1)/NS+1.0)) for t in np.linspace(0,1,16)],.030,'walnut',6)
for a in(42,56,70):x,y=P(HR-.02,rad(a));tube([(x,y,-.3),(x,y,BZ*(a-36)/48+.12)],.07,'oak',8)
# ---- the stream: out of the rock at the back left, under a little bridge, and off the edge ----
path=[Vector((x-20,y,0)) for x,y in spl([(P(q,rad(a))[0]+20,P(q,rad(a))[1]) for q,a in((9.85,-97),(8.15,-84),(7.35,-66),(7.75,-48),(10.0,-36))],7)]
def ribbon(o0,o1,z):
    V=[];n=len(path)
    for i,p in enumerate(path):t=(path[min(i+1,n-1)]-path[max(i-1,0)]).normalized();s=Vector((t.y,-t.x,0));V+=[p+s*o0+Vector((0,0,z)),p+s*o1+Vector((0,0,z))]
    F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)];o=new('rib',V,F);bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update();bm.faces.ensure_lookup_table()
    if bm.faces[0].normal.z<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    bm.to_mesh(o.data);bm.free();return o
PC=10;reg(ribbon(-.62,.62,.02),'aqua');PC=0
for s in(-1,1):o=ribbon(s*.60,s*.80,.07);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.09;reg(o,'stone')
r=np.random.default_rng(2)
for i in range(12):p=path[r.integers(2,len(path)-2)];lathe([(sin(t)*1.,-cos(t)*.55) for t in np.linspace(pi*.35,pi,5)],'stone',n=8).matrix_world=Matrix.Translation((p.x+r.uniform(-.42,.42),p.y+r.uniform(-.42,.42),.02))@Matrix.Scale(r.uniform(.08,.17),4)
b=path[len(path)//2]
LK=P(12.3,rad(-66));LKR=3.0
_o=Vector((*P(1,rad(-66)),0));Mb=Matrix.Translation(b)@Matrix.Rotation(math.atan2(_o.y,_o.x),4,'Z')
for i in range(11):t=-1+2*i/10;put(bx(t*1.15-.108,t*1.15+.108,-.65,.65,.10+.22*(1-t*t),.15+.22*(1-t*t),'oak',0),Mb)
for s in(-1,1):put(tube([(t*1.2,s*.62,.10+.22*(1-t*t)+.55*(1-t**4)) for t in np.linspace(-1,1,11)],.028,'walnut',6),Mb)
for i in range(3,len(path)-3,5):leafy(path[i].x-1.05,path[i].y+.15,0,7,.42,.05,.16,300+i,'leaf')
# ---- the lookout across the bridge ----
_lk=ring(LKR,LK,56);slab(_lk,-.45,.012,'stone',.07,1);slab([((x-LK[0])*.93+LK[0],(y-LK[1])*.93+LK[1]) for x,y in _lk],-.06,.026,'oak',.010,1)
_k=P(9.55,rad(-66));put(bx(-1.7,1.7,-1.1,1.1,-.42,-.01,'stone',.05),Matrix.Translation((_k[0],_k[1],0))@Matrix.Rotation(rad(66),4,'Z'))
mv(arc(LKR-1.0,LKR-.12,rad(-150),rad(12),0,.34,'walnut',.03,seg=1),*LK);cushion(LKR-1.02,LKR-.15,rad(-150),rad(12),.34,'fabric',LK,.14)
for q,m in((-140,'linen'),(-118,'coral'),(-70,'linen'),(-48,'linen'),(-8,'coral')):pil(LKR-.28,q,m,.72,LK)
mv(arc(LKR-.10,LKR+.01,rad(-160),rad(60),1.02,1.08,'walnut',0),*LK)
for i in range(20):x,y=P(LKR-.04,rad(-160+i*11.5));tube([(LK[0]+x,LK[1]+y,0),(LK[0]+x,LK[1]+y,1.03)],.011,'brass',4)
lathe(fillet([(0,0),(.30,0),(.22,.06),(.16,.32),(.50,.36),(.52,.40),(0,.42)],.02,1),'walnut',(LK[0]-.3,LK[1]+.1,.01),n=24)
_t=(LK[0]+1.15,LK[1]-2.15);lathe(fillet([(.62,-.02),(.64,.36),(.58,.40),(.46,.40),(.44,.28)],.03,1),'stone',(*_t,0),n=24);lathe([(.45,.30),(0,.36)],'moss',(*_t,0),n=14);tree(Vector((*_t,.32)),Vector((-.22,.16,1)),1.55,.075,11,62,.82,'blossom')
# ---- front edge: planted, with a rail at elbow height ----
arc(HR-.30,HR+.18,rad(-30),rad(33),0,.38,'plaster',.05,seg=1);arc(HR+.02,HR+.13,rad(-30),rad(33),1.02,1.08,'walnut',0)
for i in range(18):a=rad(-28.5+i*3.55);x,y=P(HR-.06,a);leafy(x,y,.34,6,.30,.035,.10,400+i,['leaf','leaf2','leaf'][i%3])
bars(HR+.08,rad(-30),rad(33),.7,.36,.68,'brass',.010)
# ---- branching timber columns that carry the front of the roof ----
RZ=5.35;sh=[(HR+1.5,RZ-.35),(HR-.2,RZ+.30),(7.4,RZ+.95),(5.2,RZ+1.42),(2.75,RZ+1.62)];sh=spl(sh,2)
for a in(-84,-28,26,76):
    x,y=P(HR+.12,rad(a));b=Vector((x,y,0));f=Vector((x,y,2.7));tube([b,b+Vector((0,0,1.4)),f],lambda t:.155-.045*t,'oak',10)
    for da,rr,zz in((-11,HR+.55,RZ+.05),(11,HR+.55,RZ+.05),(-7,HR-2.4,RZ+.72),(7,HR-2.4,RZ+.72)):e=Vector((*P(rr,rad(a+da)),zz));tube([f-Vector((0,0,.15)),f.lerp(e,.45)+Vector((0,0,.22)),e],lambda t:.085-.035*t,'oak',6)
# ---- roof: a shallow timber shell, open to the sky over the table. Only its underside and edge are ever seen ----
PC=11
lathe(sh[::-1],'oak',(0,0,0),n=72);lathe([(HR+1.5,RZ-.35),(HR+1.6,RZ-.25),(HR+1.4,RZ-.10)],'plaster',(0,0,0),n=72);lathe([(2.75,RZ+1.88),(2.75,RZ+1.60)],'plaster',(0,0,0),n=48);arc(2.68,2.92,0,2*pi-.001,RZ+1.50,RZ+1.62,'walnut',.0,n=48,cap=False)
for i in range(30):beam([(q,z-.06) for q,z in sh],.07,.16,'walnut',2*pi*(i+.5)/30)
arc(2.95,3.00,0,2*pi-.001,RZ+1.52,RZ+1.535,'glow',0,n=48,cap=False)
# ---- the hanging bench: a plank on ropes at leaning height, facing the valley ----
HB=ND(33,7.0);SW_=.80
put(bx(-1.05,1.05,-.20,.20,SW_-.06,SW_,'oak',.02,2),HB);put(slab([(x,y) for x,y in sq(.98,.17,8,28)],SW_,SW_+.06,'coral',.03,2),HB)
put(bx(-1.05,1.05,-.235,-.185,SW_+.34,SW_+.50,'oak',.015),HB)
for sx in(-.93,.93):
    top=(sx*.92,0,5.95);put(tube([(sx,.16,SW_-.05),(sx,.02,SW_+1.15)],.013,'linen',5),HB);put(tube([(sx,-.21,SW_-.05),(sx,-.21,SW_+.55),(sx,.02,SW_+1.15),top],.013,'linen',5),HB);put(tube([(sx,-.21,SW_-.07),(sx,.18,SW_-.07)],.022,'walnut',5),HB)
PC=0
# ---- planters and a telescope ----
x,y=P(5.75,rad(-101));bowl(x,y,.52,.50);plant(x,y,.45,16,.85,.17,'leaf',1.0,3)
x,y=P(6.0,rad(150));bowl(x,y,.36,.40);plant(x,y,.35,12,.55,.12,'leaf2',.4,5)
x,y=P(8.75,rad(12));lathe([(.22,0),(.21,.03),(.05,.06),(.04,1.25),(0,1.25)],'walnut',(x,y,0),n=12);tube([(x-.32,y-.42,1.18),(x+.34,y+.45,1.50)],lambda t:.045+.03*t,'brass',10)
x,y=P(8.75,rad(-14));bowl(x,y,.38,.45);leafy(x,y,.38,14,.75,.10,.45,71)
# ---- the planning shack: a small timber cabin behind the house ----
_n0=len(OBJ)
CX,YF,YB=.45,-8.20,-11.10;HW=1.80;CH=2.50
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
shift(_n0,3.05,-3.0);CX+=3.05;DX+=3.05;WX+=3.05;MX+=3.05;YF-=3.0;YB-=3.0;TXY=(TXY[0]+3.05,TXY[1]-3.0)  # built where the first villa had it, then moved out to the bigger room

# The rest of the villa, read in by near.py: a garden terrace to the right, the grotto in its cliff, the sky jacuzzi on its rock,
# and the spur of mountain that everything stands on. Shares near.py's helpers. Units are metres, +Y looks down the fjord.
from skimage.measure import marching_cubes
from mathutils.bvhtree import BVHTree
def moved(o,x,y,z=0,rz=0):o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z');return o
def vnoise(X,Y,Z,s,seed):  # smooth value noise on arrays
    G=np.random.default_rng(seed).random((32,32,32)).astype(np.float32);c=[];w=[]
    for q in(X,Y,Z):
        q=q/s+seed*.37;i=np.floor(q).astype(np.int32);f=(q-i).astype(np.float32);c.append(i);w.append(f*f*(3-2*f))
    r=0
    for a in(0,1):
        for b in(0,1):
            for d in(0,1):r=r+G[(c[0]+a)&31,(c[1]+b)&31,(c[2]+d)&31]*(w[0] if a else 1-w[0])*(w[1] if b else 1-w[1])*(w[2] if d else 1-w[2])
    return r-.5
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def ell(X,Y,Z,c,r):  # near enough to a distance from an ellipsoid
    k=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2);return (k-1)*min(r)
def solid(f,lo,hi,h,ratio,mossy=.62):
    ax=[np.arange(a,b+h,h,dtype=np.float32) for a,b in zip(lo,hi)];X,Y,Z=np.meshgrid(*ax,indexing='ij');D_=f(X,Y,Z);V,F,_,_=marching_cubes(D_,0,spacing=(h,)*3);V=V+np.array(lo)
    o=new('solid',V,[tuple(map(int,t)) for t in F]);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    md=o.modifiers.new('d','DECIMATE');md.ratio=ratio;dg=bpy.context.evaluated_depsgraph_get();m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);o=bpy.data.objects.new('solid',m);C.objects.link(o);reg(o,'rock');m.materials.append(MATS['moss'])
    for p in m.polygons:p.material_index=1 if p.normal.z>mossy+.28*noise.noise(p.center*1.3) else 0
    bm=bmesh.new();bm.from_mesh(m);bm.faces.ensure_lookup_table()  # calm the moss into whole patches
    for _ in range(6):
        k=[sum(g.material_index for e in f.edges for g in e.link_faces if g is not f)+f.material_index*.5 for f in bm.faces]
        for f,q in zip(bm.faces,k):f.material_index=1 if q>1.7 else 0
    bm.to_mesh(m);bm.free();print('solid',len(m.polygons));return o
def split(o,test,pc):  # give the faces that pass the test to another part
    a=o.data;b=a.copy();q=bpy.data.objects.new('split',b);C.objects.link(q);T=[test(f.center,f.normal) for f in a.polygons]
    for m,keep in((a,False),(b,True)):
        bm=bmesh.new();bm.from_mesh(m);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f in bm.faces if T[f.index]!=keep],context='FACES');bm.to_mesh(m);bm.free()
    q['pc']=pc;OBJ.append(q);return q
def outline(cx,cy,a,b,e,n=72,wob=.0):return [(cx+x*(1+wob*sin(3*atan2_(y,x)+1)),cy+y*(1+wob*sin(2*atan2_(y,x)))) for x,y in sq(a,b,e,n)]
atan2_=math.atan2
def band(path,w0,w1,z0,z1,mat,bev=.04,seg=2):  # a wall along an open line; w0,w1: how far it reaches to the left and right
    n=len(path);L=[];Q=[]
    for i,p in enumerate(path):
        a=Vector(path[max(i-1,0)]);b=Vector(path[min(i+1,n-1)]);d=(b-a).normalized();s=Vector((-d.y,d.x));p=Vector(p);L.append(tuple(p+s*w0));Q.append(tuple(p-s*w1))
    e=lambda p,q,d:[tuple((Vector(p)+Vector(q))/2+(Vector(p)-Vector(q))/2*cos(t)+Vector(d)*(w0+w1)/2*sin(t)) for t in [pi*k/6 for k in range(1,6)]]
    d1=(Vector(path[-1])-Vector(path[-2])).normalized();d0=(Vector(path[0])-Vector(path[1])).normalized();pts=Q+e(Q[-1],L[-1],d1)+L[::-1]+e(L[0],Q[0],d0);return slab(pts,z0,z1,mat,bev,seg)

_n1=len(OBJ)
# ================= the garden terrace =================
PC=6
GX,GY,GA,GB=9.45,.15,3.95,4.75;go=outline(GX,GY,GA,GB,2.7,72,.018)
slab(go,-.50,-.012,'stone',.06,2)
gang=lambda a,k=1:(GX+(GA*k)*math.copysign(abs(cos(a))**(2/2.7),cos(a)),GY+(GB*k)*math.copysign(abs(sin(a))**(2/2.7),sin(a)))
slab(outline(9.9,-1.9,1.95,1.95,2,48),-.3,.0,'oak',0);arc(1.93,1.965,0,2*pi-.001,-.05,.005,'brass',0,n=48,cap=False);moved(OBJ[-1],9.9,-1.9)
# the wall along the drop, with a gap on the left where the floating steps start, and another round the south side
fw=[gang(rad(a),.93) for a in np.linspace(24,93,18)];band(fw,.26,.26,-.02,.36,'plaster',.05);band(fw,.31,.31,.36,.43,'oak',.022,1)
sw=[gang(rad(a),.95) for a in np.linspace(-150,-28,24)];band(sw,.22,.22,-.02,.62,'plaster',.05);band(sw,.26,.26,.62,.68,'oak',.02,1)
# fire bowl and a curved bench that looks down the fjord
FX,FY=9.9,-1.9
lathe(fillet([(0,0),(.30,0),(.26,.10),(.34,.22),(.52,.36),(.54,.42),(.47,.42),(.40,.34),(0,.32)],.03),'stone',(FX,FY,0),n=28)
for i in range(7):t=i*2.4;moved(tube([(-.16,0,0),(.0,.01,.03),(.16,0,.0)],.035,'bark',6),FX+cos(t)*.13,FY+sin(t)*.13,.36+.02*(i%3),t)
for i,(x,y,h,w) in enumerate(((0,0,.46,.12),(.14,.05,.30,.085),(-.12,.07,.34,.09),(.02,-.14,.27,.08),(-.10,-.09,.22,.07))):lathe([(0,0),(w*.75,.03),(w,h*.24),(w*.62,h*.58),(w*.2,h*.88),(0,h)],'flame',(FX+x,FY+y,.36),n=8)
moved(arc(1.42,1.92,rad(118),rad(262),0,.34,'plaster',.05),FX,FY);moved(arc(1.38,1.95,rad(117),rad(263),.34,.40,'oak',.02),FX,FY);moved(arc(1.45,1.86,rad(124),rad(256),.40,.49,'fabric',.04,seg=2),FX,FY)
for a,m in((140,'linen'),(238,'coral')):
    o=pillow(.23,.10,m,7);x,y=P(1.74,rad(a));o.matrix_world=Matrix.Translation((FX+x,FY+y,.70))@Euler((rad(-18),rad(4),-rad(a))).to_matrix().to_4x4()
# a tree in a round bed with a sitting edge
TX2,TY2=11.35,2.75
lathe(fillet([(1.02,-.02),(1.04,.38),(.98,.42),(.76,.42),(.72,.38),(.72,.30)],.03),'plaster',(TX2,TY2,0),n=36);lathe([(.73,.32),(.35,.385),(0,.40)],'moss',(TX2,TY2,0),n=24)
def maple(TR,d,L,w,seed,leaves,size,mat):
    r=np.random.default_rng(seed);tips=[]
    def br(p,d,L,w,k):
        pts=[p];q=p.copy();v=d.copy()
        for i in range(5):v=(v+Vector((r.normal(0,.17),r.normal(0,.17),r.normal(.03,.10)))).normalized();q=q+v*L/5;pts.append(q.copy())
        tube(pts if k<1 else pts[::2]+[pts[-1]],lambda t:w*(1-.55*t),'bark',7 if k<1 else 4)
        if k>=2:tips.extend(((pts[-1],v),(pts[3],v)))
        else:
            for i in range(4 if k==0 else 3):a=i*2*pi/(4-k)+r.uniform(-.4,.4)+k;br(pts[-1] if i%2==0 or k==0 else pts[3],(v*.55+Vector((cos(a),sin(a),r.uniform(.05,.45)))*.85).normalized(),L*r.uniform(.56,.72),w*.52,k+1)
    br(TR,d.normalized(),L,w,0);V=[];F=[]
    for p,d in tips:
        for i in range(leaves):
            c=p+Vector(r.normal(0,1,3))*Vector((.25,.25,.13)).length*.72;a=r.uniform(0,2*pi);s=r.uniform(.085,.135)*size;e=Euler((r.normal(0,.45),r.normal(0,.45),a)).to_matrix();b=len(V)
            V+=[c+e@(Vector(q)*s) for q in((-1,0,0),(-.1,.58,.12),(1.15,0,-.12),(-.1,-.58,.12))];F+=[(b,b+2,b+1),(b,b+3,b+2)]
    reg(new('maple',V,F),mat);print('leaves',len(F))
maple(Vector((TX2,TY2,.36)),Vector((-.10,-.08,1)),2.0,.085,5,92,.72,'blossom')
# low planting along the edges
for x,y,rr,h,sd,n,l,wd in((6.75,-3.45,.42,.48,13,13,.66,.14),(12.6,-3.0,.36,.40,14,12,.5,.12)):bowl(x,y,rr,h);plant(x,y,h-.05,n,l,wd,'leaf',.55,sd)
bowl(7.35,-3.95,.26,.27);plant(7.35,-3.95,.25,10,.32,.085,'leaf2',.22,15)
def tuft(x,y,z,n,h,seed,mat='leaf'):  # a clump of blades
    r=np.random.default_rng(seed);V=[];F=[]
    for i in range(n):
        a=i*2.4;d=Vector((cos(a),sin(a),0));t=Vector((-d.y,d.x,0));b=Vector((x,y,z))+d*r.uniform(.01,.05);q=h*r.uniform(.7,1.1);k=len(V);w=.018;V+=[b-t*w,b+t*w,b+d*q*.28+t*w*.9+Vector((0,0,q*.7)),b+d*q*.28-t*w*.9+Vector((0,0,q*.7)),b+d*q*.75+Vector((0,0,q*.92))];F+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    return reg(new('tuft',V,F),mat)
for i in range(8):a=i*.8;tuft(TX2+cos(a)*.5,TY2+sin(a)*.5,.34,9,.30,30+i)

# ================= the cliff and the grotto =================
QX,QY=18.55,.2;MY=.2;FALLX=15.05 # middle of the bath; middle of the mouth; where the water comes down
r=np.random.default_rng(21);B0=[]
for i in range(46):
    a=r.uniform(rad(95),rad(265));u=r.uniform(-.5,1);B0.append(((19.8+4.3*cos(a)*(1-.25*max(u,0)),.2+8.2*sin(a)*(1-.35*max(u,0)),1.2+4.2*u),r.uniform(.9,1.9)*np.array((1,1.15,r.uniform(.55,.9)))))
def cliff(X,Y,Z):
    wx=X+.55*vnoise(X,Y,Z,1.7,3);wy=Y+.55*vnoise(X,Y,Z,1.7,4);wz=Z+.35*vnoise(X,Y,Z,1.4,5)
    d=smin(ell(wx,wy,wz,(20.4,.2,.6),(5.0,8.4,5.2)),ell(wx,wy,wz,(22.0,-2.6,2.6),(4.2,5.2,5.0)),1.2)
    for c,q in B0:d=smin(d,ell(wx,wy,wz,c,q),.32)
    st=np.abs(((wz+.10*vnoise(X,Y,Z,3.,8)*6)/.92)%1-.5)*2;d=d+.15*np.clip((st-.66)/.34,0,1)+.12*vnoise(X,Y,Z,.55,6)+.05*vnoise(X,Y,Z,.27,7)  # soft beds of rock
    d=smax(d,-(np.maximum(np.maximum(np.abs(Y-MY)-1.45,15.2-X),np.maximum(3.45-Z,X-17.6))),.25)         # the channel the stream runs in
    d=smin(d,ell(wx,wy,wz,(16.0,MY,3.12),(1.05,2.3,.42)),.18)                                             # the lip it falls from
    room=ell(X,Y,Z,(QX,QY,-.2),(3.05,3.35,3.15))+.42*vnoise(X,Y,Z,1.5,9)+.22*vnoise(X,Y,Z,.55,10)+.10*np.clip((st-.6)/.4,0,1);m=np.maximum(np.sqrt(((Y-MY)/1.36)**2+(np.maximum(Z-1.25,0)/1.42)**2)-1,np.maximum(13.-X,X-18.));cut=smin(room,m+.05*vnoise(X,Y,Z,.6,2),.25)
    d=smax(d,-cut,.12);front=np.maximum(X-15.25,-(ell(X,Y,Z,(13.7,.1,0),(1.5,2.75,2.6))));return smax(d,-ell(X,Y,Z,(13.6,.15,1.2),(1.7,2.35,2.2)),.3)
K_=solid(cliff,(12.6,-9.8,-3.2),(24,10.2,8.4),.115,.10)
bm=bmesh.new();bm.from_mesh(K_.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(15.5,0,0),plane_no=(1,0,0));bm.to_mesh(K_.data);bm.free();K_.data.polygons.foreach_set('use_smooth',[True]*len(K_.data.polygons)) # a clean cut where the two light maps meet
ins=lambda c,n:15.5<c.x and ((c.x-QX)/3.45)**2+((c.y-QY)/3.75)**2+((c.z+.2)/3.55)**2<1 and (Vector((max(16.,min(QX,c.x+.6)),QY,1.0))-c).dot(n)>-.25
split(K_,ins,9)
def under(x,y):return Vector((x,y,0))
# the pool below the fall, its rim, and three slabs to walk in on
pool=outline(14.45,MY-.02,1.45,2.35,2.4,40);PC=10;reg(new('water',[(x,y,-.13) for x,y in pool],[tuple(range(len(pool)))]),'pool',smooth=False)
PC=6;slab(outline(14.45,MY-.02,1.62,2.52,2.4,40),-.9,-.05,'stone',.05,2,hole=pool)
for i,(x,a,b,t) in enumerate(((13.72,.36,.80,.05),(14.50,.33,.92,-.04),(15.36,.42,.86,.02))):moved(slab(sq(a,b,5,24),-.42,.012,'stone',.03,1),x,MY+.12,0,t)
for x,y,s,sd in((13.25,2.75,.62,3),(13.4,-2.55,.66,6),(14.6,3.05,.95,8),(14.7,-2.9,.9,9),(13.1,3.6,.40,10)):rock(x,y,-.12,s,sd,.72)
for i,(x,y) in enumerate(((13.05,2.35),(13.2,-2.05),(12.9,-2.35),(13.55,3.35),(12.75,3.0))):tuft(x,y,-.05,12,.42,50+i)
for x,y,z,h,sd in((18.2,4.4,4.7,3.0,21),(17.4,-3.9,4.6,3.5,22),(20.2,-1.9,6.5,3.2,23),(15.9,5.8,2.6,3.2,24),(20.4,2.2,5.6,2.6,25),(15.6,-6.0,2.5,3.6,26)):pine(x,y,z,h,sd)
# ---- inside ----
PC=9
fo=outline(QX,QY,3.2,3.5,2.,40);hole=[(QX+1.38*cos(atan2_(y-QY,x-QX)),QY+1.38*sin(atan2_(y-QY,x-QX))) for x,y in fo];slab(fo,-.2,.0,'stone',0,hole=hole)
slab([(15.35,MY-1.4),(17.,MY-1.4),(17.,MY+1.4),(15.35,MY+1.4)],-.2,-.035,'stone',0)
lathe(fillet([(1.66,0),(1.66,.10),(1.62,.13),(1.40,.13),(1.36,.10),(1.36,-.75)],.02),'stone',(QX,QY,0),n=40)
PC=10;reg(new('water',[(QX+1.37*cos(2*pi*i/36),QY+1.37*sin(2*pi*i/36),-.03) for i in range(36)],[tuple(range(36))]),'bath',smooth=False);PC=9
moved(arc(2.10,2.62,rad(35),rad(158),.0,.36,'stone',.04),QX,QY);moved(arc(2.06,2.62,rad(34),rad(159),.36,.42,'oak',.02,seg=1),QX,QY);moved(arc(2.12,2.15,rad(38),rad(155),.012,.03,'glow',0,cap=False),QX,QY)
for a,zs in((100,(.10,.17,.12)),(146,(.09,.14,.19))):
    for j,h in enumerate(zs):x,y=P(2.44+.06*(j%2),rad(a+j*3.0));lathe([(0,0),(.034,0),(.034,h),(0,h)],'linen',(QX+x,QY+y,.42),n=10);lathe([(0,0),(.010,.012),(.007,.035),(0,.055)],'glow',(QX+x,QY+y,.42+h),n=6)
for i,(m,h) in enumerate((('linen',.0),('fabric',.075),('coral',.15))):x,y=P(2.36,rad(80));moved(slab(sq(.20-.008*i,.13,6,16),0,.07,m,.025,1),QX+x,QY+y,.42+h,rad(4+3*i))
for x,y,sd in((QX+.35,QY+2.55,41),(QX+.55,QY-2.62,42)):lathe(fillet([(0,0),(.13,0),(.17,.22),(.15,.22),(0,.19)],.02),'plaster',(x,y,0),n=16);plant(x,y,.2,8,.42,.11,'leaf',.4,sd)
moved(arc(2.05,2.60,rad(188),rad(228),.0,.36,'stone',.04),QX,QY);moved(arc(2.01,2.60,rad(187),rad(229),.36,.42,'oak',.02,seg=1),QX,QY)  # a second bench, for one of the old men
lathe([(0,0)]+spl([(.03,.004),(.066,.035),(.082,.085),(.066,.135),(.03,.166)]),'glow',(QX-.55,QY-2.05,1.72),n=14);tube([(QX-.55,QY-2.05,1.89),(QX-.55,QY-2.05,2.75)],.005,'walnut',4)

# ================= the sky jacuzzi =================
PC=6
JX,JY,JZ=6.35,14.3,1.55;ja=math.atan2(8.3-JX,5.0-JY);JP=lambda q,a=0:(JX+q*sin(ja+a),JY+q*cos(ja+a)) # ja: the way from the tub to the steps
def isle(X,Y,Z):
    x,y,z=X-JX,Y-JY,Z-JZ;q=np.sqrt(x*x+y*y)+.45*vnoise(X,Y,Z,1.5,31)+.22*vnoise(X,Y,Z,.6,32);t=np.clip(-z/3.6,0,1);w=3.45*(1-t)**.62*(1-.25*np.clip(t*3,0,1))+.35*vnoise(X,Y,Z*.3,.8,33);d=np.maximum(q-w,z+.09+.10*vnoise(X,Y,Z,.9,34));return np.maximum(np.maximum(d,-3.5-z),-(np.maximum(np.sqrt(x*x+y*y)-2.6,-.45-z)))
solid(isle,(JX-4.4,JY-4.4,JZ-4),(JX+4.4,JY+4.4,JZ+.5),.10,.075,.55)
disc=lambda q,x=0,y=0,n=48:[(x+q*cos(2*pi*(i+.5)/n),y+q*sin(2*pi*(i+.5)/n)) for i in range(n)]
moved(slab(disc(2.74),-.14,.0,'oak',.03,2,hole=disc(1.5)),JX,JY,JZ);lathe([(2.745,-.10),(2.76,-.09),(2.76,-.06),(2.745,-.05)],'brass',(JX,JY,JZ),n=48)
lathe(fillet([(1.80,0),(1.80,.06),(1.72,.09),(1.70,.38),(1.62,.44),(1.38,.44),(1.32,.40),(1.32,-.30)],.03),'stone',(JX,JY,JZ),n=44);lathe([(1.76,.03),(1.73,.015)],'glow',(JX,JY,JZ+.06),n=44)
PC=10;reg(new('water',[(JX+1.325*cos(2*pi*i/36),JY+1.325*sin(2*pi*i/36),JZ+.30) for i in range(36)],[tuple(range(36))]),'tub',smooth=False);PC=6
moved(slab(sq(.42,.20,4,20),0,.20,'stone',.03,1),*JP(1.98),JZ,-ja)
# stand for visitors, bell, floating steps
def step(x,y,z,q,n=20,drop=.55):lathe(fillet([(q,-.09),(q,-.03),(q*.96,0),(0,0)],.02),'stone',(x,y,z),n=n);lathe([(0,-drop),(q*.45,-drop*.8),(q*.86,-.24),(q*.97,-.08)],'rock',(x,y,z),n=max(9,n//2))
sx,sy=JP(4.45);step(sx,sy,JZ,.98,28,1.3);step(*JP(3.15),JZ,.40,16,.5)
bx,by=JP(4.75,.16);tube([(bx,by,JZ),(bx,by,JZ+1.42),(bx-.05,by+.10,JZ+1.52),(bx-.10,by+.22,JZ+1.52)],.018,'walnut',6)
a0_=Vector((8.35,4.75,-.0));a1_=Vector((*JP(5.55),JZ-.10));NS=9
for i in range(NS):
    t=(i+.35)/(NS-.3);p=a0_.lerp(a1_,t);p.x+=.42*sin(pi*t);step(p.x,p.y,p.z+.10,.36+.03*(i%3),16,.40+.1*(i%2))
pine(*JP(2.95,rad(200)),JZ-.05,2.5,31);pine(*JP(3.05,rad(222)),JZ-.08,1.7,32)
for a,s,sd in((150,.42,4),(118,.34,7),(-128,.46,11),(-60,.30,12)):rock(*JP(3.0,rad(a)),JZ-.08,s,sd,.7)
for a in(160,140,105,-105,-140,-75,80):tuft(*JP(2.98,rad(a)),JZ-.06,10,.30,int(a)+200)
# the ribs that rise round the tub when it is taken: solid, spaced so that everyone can still see who is there
NR=36
def ribs(sel,cover):
    for i in range(NR):
        if sel(i):a=2*pi*(i+.5)/NR;o=slab(sq(.017,.034,5,8),.0,1.06,'oak',0);o.matrix_world=Matrix.Translation((*JP(2.52,a),JZ))@Matrix.Rotation(-(ja+a),4,'Z')
gate=lambda i:i in(0,1,NR-1,NR-2)
PC=7;ribs(lambda i:not gate(i),0);moved(arc(2.485,2.555,ja+2*pi*2.12/NR,ja+2*pi*(NR-2.12)/NR,JZ+1.06,JZ+1.11,'oak',.012,n=52,seg=1),JX,JY)
PC=8;ribs(gate,0);moved(arc(2.485,2.555,ja-2*pi*1.9/NR,ja+2*pi*1.9/NR,JZ+1.06,JZ+1.11,'oak',.012,n=6,seg=1),JX,JY)


shift(_n1,3.70,-1.50);GX+=3.7;GY-=1.5;FX+=3.7;FY-=1.5;QX+=3.7;QY-=1.5;MY-=1.5;JX+=3.7;JY-=1.5  # as above
# ================= the shoulder of the mountain it all stands on =================
PC=6
def land(X,Y):  # how far outside the buildings a point is
    f=np.hypot(X,Y)-HR-.05
    f=np.minimum(f,np.maximum(np.abs(X-GX)-GA+.2,np.abs(Y-GY)-GB+.25));f=np.minimum(f,np.hypot(X-QX-1.6,(Y-QY)/1.7)-4.8);f=np.minimum(f,np.maximum(np.abs(X-CX)-2.5,np.abs(Y-YF+1.0)-3.6));f=np.minimum(f,np.hypot(X-LK[0],Y-LK[1])-LKR+.05);return f
def spur(X,Y,Z):
    f=land(X,Y);back=np.clip((-Y-9.)/9.,0,1)*np.clip(1-np.abs(X-7)/26.,0,1)
    t=-.42-Z;f=smax(f,-np.hypot(X-JX+.6,Y-JY+4.6)+3.3,1.2) # a bite out of the edge under the floating steps
    w=f-.35-.62*np.maximum(t,0)**.86-1.9*vnoise(X,Y,Z*.6,3.8,41)*np.clip(t/1.2,0,1)-.9*vnoise(X,Y,Z*.5,1.4,42)*np.clip(t/.8,0,1)-3.0*vnoise(X,Y,Z*.3,9.,44)*np.clip(t/4.,0,1)
    st=np.abs((Z/2.1+.7*vnoise(X,Y,Z,6.,8))%1-.5)*2;w=w+.7*np.clip((st-.6)/.4,0,1)*np.clip(t/2.,0,1)          # broken into beds, like the cliff of the grotto
    s=smax(w*.8,Z+.50+.30*vnoise(X,Y,Z,1.5,43),.5)
    ridge=Z+.9-(np.clip(-Y-14.,0,30)*.30+2.6*vnoise(X,Y,Z*0,5.,45)+1.2*vnoise(X,Y,Z*0,2.,46))*np.clip((-Y-12.)/5.,0,1);ridge=np.maximum(ridge,np.maximum(np.abs(X-7-3*vnoise(X,Y,Z,7.,47))-15+.45*np.maximum(Z,0)-.62*np.maximum(-Z,0)**.86,Y+13.));ridge=np.maximum(ridge,-Y-34.)
    return np.maximum(smin(s,ridge*.7,1.2),-np.maximum(np.hypot(X-PI_[0],Y-PI_[1])-2.75,-1.25-Z))  # room for the conversation pit
solid(spur,(-30,-36,-20),(44,26,11),.42,.042,.50)
# trees and rocks on the slopes, stood on the ground by dropping a line onto it
bpy.context.view_layer.update();_s=OBJ[-1];_T=BVHTree.FromPolygons([v.co for v in _s.data.vertices],[tuple(p.vertices) for p in _s.data.polygons])
def ground(x,y):h=_T.ray_cast(Vector((x,y,14)),Vector((0,0,-1)));return h[0].z if h[0] else None
def firs(L,h0,h1,seed):
    r=np.random.default_rng(seed)
    for i,(x,y) in enumerate(L):
        z=ground(x,y)
        if z is not None:pine(x,y,z-.15,r.uniform(h0,h1),100+seed+i,8,7)
_o=lambda q,a:P(q,rad(a))
firs([_o(12.2,-104),_o(13.4,-112),_o(12.4,-124),_o(14.5,-133),_o(12.6,-146),_o(15.5,-152),_o(13.5,-165),_o(16.5,-170)],3.4,5.2,1)       # behind on the left
firs([(8.2,-15.2),(11.2,-13.0),(13.8,-15.6),(17.0,-13.2),(6.6,-18.5),(10.4,-19.5),(1.0,-17.6),(-3.4,-18.8),(15.5,-19.5)],4.0,6.4,2)      # on the slope behind
firs([_o(12.8,-24),_o(13.6,-8),_o(13.0,10),_o(14.6,-36),_o(12.8,48),(13.4,6.8),(16.4,6.6),(19.2,7.4),(-14.8,9.4),(-16.0,1.0)],2.6,3.9,3) # below the front edge: their tops stay under the view
for x,y,s,sd in((*_o(10.9,-100),1.15,5),(*_o(11.2,-108),.8,8),(*_o(10.7,-92),.75,3),(*_o(11.3,176),1.2,7),(*_o(11.0,196),1.0,12),(*_o(11.1,-10),1.0,14),(*_o(11.2,20),1.2,16),(13.2,-9.6,1.3,17),(8.8,-10.6,1.1,18)):
    z=ground(x,y);rock(x,y,(z if z is not None else -1)+.05,s,sd,.7)

EYES=[]
def eyes_():
    E=[]
    for h in(1.1,1.75):
        E+=[Vector((*P(q,a),h)) for q in(2.4,5.2,8.6) for a in np.linspace(0,2*pi,10,endpoint=False)]+[Vector((*P(q,rad(a)),BZ+h)) for q in(6.9,9.2) for a in(92,120,150,180,210,240,258)]+[Vector((*P(8.7,A0+(A1-A0)*t),BZ*t+h)) for t in(.2,.5,.8)]
        E+=[Vector((LK[0]+q*cos(a),LK[1]+q*sin(a),h)) for q in(.8,2.4) for a in np.linspace(0,2*pi,6,endpoint=False)]+[Vector((*P(9.6,rad(-66)),h+.3))]
        E+=[Vector((GX+x,GY+y,h)) for x in(-2.85,-.95,1.05,2.95) for y in(-3.5,-1.1,1.15,3.4)]+[Vector((QX-4.35,QY+y,h)) for y in(-.6,.7)]+[Vector((CX+x,YF+1.2,h)) for x in(-1.2,0,1.2)]
        E+=[Vector((*JP(q,a),JZ+h)) for q in(.3,1.1,2.2) for a in np.linspace(0,2*pi,6,endpoint=False)]+[Vector((*JP(4.45),JZ+h)),Vector((*JP(6),JZ+h-.3)),Vector((GX-.85,GY+6.35,h+.5)),Vector((*JP(8),JZ+h-.8))]
        E+=[Vector((QX+q*cos(a),QY+q*sin(a),h)) for q in(.6,2.) for a in np.linspace(0,2*pi,7,endpoint=False)]+[Vector((QX-2.35,MY,h))]
    return E+[Vector((*P(q,a),4.2)) for q in(3.,5.) for a in np.linspace(0,2*pi,6,endpoint=False)]  # the last ones: looking down on the table
def cull(M,name):
    """drop every face that nobody can see from anywhere they can stand: rays from many eyes to each corner, stopped by everything else that is solid"""
    bm=bmesh.new();bm.from_mesh(M);bm.faces.ensure_lookup_table();T=BVHTree.FromBMesh(bm,epsilon=0.);eyes=eyes_();two={i for i,m in enumerate(M.materials) if m.name in('leaf','leaf2','maple','blossom','pine')};vis=set();big={'A':.02,'X':.5,'G':.12}[name]
    for f in bm.faces:
        ar=f.calc_area()
        if f.material_index in two or ar>big and name!='X':vis.add(f.index);continue
        n=f.normal;c=f.calc_center_median();pts=[c]+[c.lerp(v.co,.8) for v in f.verts[:6]]+([c.lerp(v.co,.4) for v in f.verts[:6]] if ar>.1 else [])
        for e in eyes:
            if (e-c).dot(n)<=0:continue
            for p in pts:
                q=p+n*.012;d=e-q;L=d.length
                if T.ray_cast(q,d/L,L-.05)[0] is None:vis.add(f.index);break
            else:continue
            break
    ring={g.index for i in vis for v in bm.faces[i].verts for g in v.link_faces if bm.faces[i].material_index not in two and name!='A'};dead=[f for f in bm.faces if f.index not in vis and f.index not in ring];n0=sum(len(f.verts)-2 for f in bm.faces);nd=sum(len(f.verts)-2 for f in dead);bmesh.ops.delete(bm,geom=dead,context='FACES');bm.to_mesh(M);bm.free();print('cull',n0,'->',n0-nd,flush=True)
PC=0
# ---- merge into one object per light map: house and cabin shell; cabin inside; grounds; grotto inside. Water has none ----
GROUP=[0,0,1,1,1,1,2,2,2,3,4,0]
dg=bpy.context.evaluated_depsgraph_get();done=[[],[],[],[],[]]
for o in OBJ:
    e=o.evaluated_get(dg);m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=False,depsgraph=dg);m.transform(o.matrix_world);pc=o['pc'];at=m.attributes.new('pc','INT','FACE');at.data.foreach_set('value',[pc]*len(m.polygons));q=bpy.data.objects.new('n',m);done[GROUP[pc]].append(q)
for o in OBJ:bpy.data.objects.remove(o)
def finish(done,name,margin):
    for q in done:C.objects.link(q)
    bpy.ops.object.select_all(action='DESELECT')
    for q in done:q.select_set(True)
    bpy.context.view_layer.objects.active=done[0];bpy.ops.object.join();O=bpy.context.view_layer.objects.active;O.name=name;M=O.data
    if name in'AXG':cull(M,name)
    # first UV: metres, projected along the main axis (planks run along Y); second: light map
    uv=M.uv_layers.new(name='UVMap') if not M.uv_layers else M.uv_layers[0]
    for p in M.polygons:
        nn=p.normal;a=max(range(3),key=lambda i:abs(nn[i]));mn=M.materials[p.material_index].name;cab=(p.center.y<YF+.4 and abs(p.center.x-CX)<2.6) or name in'XGW'
        for li in p.loop_indices:
            c=M.vertices[M.loops[li].vertex_index].co
            if mn=='plan':t=(.5-(c.x-MX)/MW,.5+(c.z-MZ)/MH)
            elif mn=='wallmap':t=(.5-c.x/MW2,.5+(c.z-MZ2)/MH2)
            elif mn=='flame':t=(c.x,1-(c.z-(-.48 if math.hypot(c.x-PI_[0],c.y-PI_[1])<1 else .47 if c.x<3 else .36)))
            elif a==2:t=(c.x,c.y)
            else:t=(math.atan2(c.x,c.y)*5.5 if math.hypot(c.x,c.y)>3.6 and not cab else (c.y if a==0 else c.x),c.z)
            uv.data[li].uv=t
    bm=bmesh.new();bm.from_mesh(M);bm.normal_update();dl=[f for f in bm.faces if (f.normal.z<-.9 and f.calc_center_median().z<.0005 and name!='X') or False];bmesh.ops.delete(bm,geom=dl,context='FACES')
    lay=bm.faces.layers.int['pc'];cnt={};BYM={}
    for f in bm.faces:cnt[f[lay]]=cnt.get(f[lay],0)+len(f.verts)-2;q_=(NAMES[f[lay]],M.materials[f.material_index].name);BYM[q_]=BYM.get(q_,0)+len(f.verts)-2
    print('TRIS',{NAMES[k]:v for k,v in cnt.items()},sorted(BYM.items(),key=lambda x:-x[1])[:14]);bm.to_mesh(M);bm.free()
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
for nm,p,e,c,q in(('lamp',(QX-.55,QY-2.05,1.62),9,(1,.72,.45),.06),('fire',(FX,FY,.78),14,(1,.55,.25),.16),('candles',(QX+1.75,QY+1.2,.95),5,(1,.70,.42),.10),('bathglow',(QX,QY,.35),16,(.30,.95,.90),.5),('tubglow',(JX,JY,JZ+.75),14,(.35,.9,1),.5),
    ('porch',(DX-.6,YF+.75,2.25),10,(1,.78,.52),.12),('hall',(0,-1.5,5.6),170,(1,.84,.64),1.2),('hearth',(*P(9.75,pi),.95),34,(1,.5,.2),.25),('hearth2',(*P(7.75,pi),.95),22,(1,.5,.2),.25),('counter',(*P(8.6,rad(130)),2.2),24,(1,.76,.48),.25),('bench',(*P(8.2,rad(228)),2.4),24,(1,.78,.5),.25),('map',(*P(5.3,pi),2.6),30,(1,.84,.64),.4),('upstairs',(*P(8.0,rad(185)),5.0),80,(1,.82,.6),.8),('pit',(PI_[0],PI_[1],.42),20,(1,.48,.18),.3)):
    l=bpy.data.lights.new(nm,'POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new(nm,l);C.objects.link(o);o.location=p
if MODE=='view':
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;S.render.resolution_x,S.render.resolution_y=1280,720;S.cycles.samples=20;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.75
    CAM=[((1.9,-4.9,1.75),(-1.5,3,1.72),100),((2.9,-6.95,BZ+1.72),(-1.6,3.4,.75),98),((.3,9.0,1.80),(-.5,-3.5,1.9),102),((-4.3,2.4,1.75),(LK[0],LK[1]+.3,1.0),92),((-1.2,-5.2,1.70),(8.6,-1.6,1.5),92),((LK[0]-.5,LK[1]+1.1,1.68),(1.4,-1.2,1.7),96),((2.0,4.0,1.72),(*P(7.0,rad(33)),1.45),76),((3.2,-7.6,1.7),(CX+.05,YF,1.3),70),((GX-3.2,GY+.6,1.7),(QX-3,QY,1.5),84),((GX+3,GY-3,1.7),(2,2,2.4),90),(tuple(JP(5.2))+(JZ+1.7,),(JX,JY,JZ+.6),76),((JX-.6,JY+1.4,JZ+1.5),(2,-1,2.2),92),((-34,34,12),(4,0,-1),50),((40,26,10),(6,0,-1),50),((QX+1.6,QY-1.6,1.6),(QX-3.5,QY+.4,1.2),90),((0,-30,9),(3,0,0),64)]
    for i,(e,a,f) in enumerate(CAM):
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
