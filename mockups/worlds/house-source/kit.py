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
