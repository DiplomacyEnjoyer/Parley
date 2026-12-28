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
QX,QY=19.75,.2;MY=.2;FALLX=15.05 # middle of the cliff; middle of the way in; where the water comes down
r=np.random.default_rng(21);B0=[]
for i in range(46):
    a=r.uniform(rad(95),rad(265));u=r.uniform(-.5,1);B0.append(((19.8+4.3*cos(a)*(1-.25*max(u,0)),.2+8.2*sin(a)*(1-.35*max(u,0)),1.2+4.2*u),r.uniform(.9,1.9)*np.array((1,1.15,r.uniform(.55,.9)))))
def cliff(X,Y,Z):
    wx=X+.55*vnoise(X,Y,Z,1.7,3);wy=Y+.55*vnoise(X,Y,Z,1.7,4);wz=Z+.35*vnoise(X,Y,Z,1.4,5)
    d=smin(ell(wx,wy,wz,(20.4,.2,.6),(5.0,8.4,5.2)),ell(wx,wy,wz,(22.0,-2.6,2.6),(4.2,5.2,5.0)),1.2)
    d=smin(d,ell(wx,wy,wz,(21.6,-3.6,1.2),(4.0,5.0,4.6)),1.)
    for s_ in(-1,1):d=smin(d,ell(wx,wy,wz,(17.45,MY+s_*3.75,1.0),(1.75,1.7,3.1)),.7)                       # shoulders either side of the fall
    for c,q in B0:d=smin(d,ell(wx,wy,wz,c,q),.32)
    st=np.abs(((wz+.10*vnoise(X,Y,Z,3.,8)*6)/.92)%1-.5)*2;d=d+.15*np.clip((st-.66)/.34,0,1)+.12*vnoise(X,Y,Z,.55,6)+.05*vnoise(X,Y,Z,.27,7)  # soft beds of rock
    d=smax(d,-(np.maximum(np.maximum(np.abs(Y-MY)-1.45,15.2-X),np.maximum(3.45-Z,X-17.6))),.25)         # the channel the stream runs in
    d=smin(d,ell(wx,wy,wz,(16.0,MY,3.12),(1.05,2.3,.42)),.18)                                             # the lip it falls from
    m=np.maximum(np.sqrt(((Y-MY)/1.36)**2+(np.maximum(Z-1.25,0)/1.42)**2)-1,np.maximum(13.-X,X-16.6));cut=m+.05*vnoise(X,Y,Z,.6,2)
    d=smax(d,-cut,.12);front=np.maximum(X-15.25,-(ell(X,Y,Z,(13.7,.1,0),(1.5,2.75,2.6))));return smax(d,-ell(X,Y,Z,(13.6,.15,1.2),(1.7,2.35,2.2)),.3)
K_=solid(cliff,(12.6,-9.8,-3.2),(25.6,10.2,8.6),.115,.105)
bm=bmesh.new();bm.from_mesh(K_.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(15.5,0,0),plane_no=(1,0,0));bm.to_mesh(K_.data);bm.free();K_.data.polygons.foreach_set('use_smooth',[True]*len(K_.data.polygons)) # a clean cut where the two light maps meet
# the walls of the way in, and the cave behind it, come from grotto.py
bm=bmesh.new();bm.from_mesh(K_.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if 15.5<f.calc_center_median().x<17.1 and abs(f.calc_center_median().y-MY)<1.62 and f.calc_center_median().z<2.95 and Vector((min(16.4,f.calc_center_median().x),MY,1.1)).__sub__(f.calc_center_median()).dot(f.normal)>0],context='FACES');bm.to_mesh(K_.data);bm.free()
def under(x,y):return Vector((x,y,0))
# the pool below the fall, its rim, and three slabs to walk in on
pool=outline(14.45,MY-.02,1.45,2.35,2.4,40);PC=10;reg(new('water',[(x,y,-.13) for x,y in pool],[tuple(range(len(pool)))]),'pool',smooth=False)
PC=6;slab(outline(14.45,MY-.02,1.62,2.52,2.4,40),-.9,-.05,'stone',.05,2,hole=pool)
for i,(x,a,b,t) in enumerate(((13.72,.36,.80,.05),(14.50,.33,.92,-.04),(15.36,.42,.86,.02))):moved(slab(sq(a,b,5,24),-.42,.012,'stone',.03,1),x,MY+.12,0,t)
for x,y,s,sd in((13.25,2.75,.62,3),(13.4,-2.55,.66,6),(14.6,3.05,.95,8),(14.7,-2.9,.9,9),(13.1,3.6,.40,10)):rock(x,y,-.12,s,sd,.72)
for i,(x,y) in enumerate(((13.05,2.35),(13.2,-2.05),(12.9,-2.35),(13.55,3.35),(12.75,3.0))):tuft(x,y,-.05,12,.42,50+i)
for x,y,z,h,sd in((18.2,4.4,4.7,3.0,21),(17.4,-3.9,4.6,3.5,22),(20.2,-1.9,6.5,3.2,23),(15.9,5.8,2.6,3.2,24),(20.4,2.2,5.6,2.6,25),(15.6,-6.0,2.5,3.6,26)):pine(x,y,z,h,sd)
# ---- inside: only the water; the rest of the cave is made by grotto.py ----
BX,BY=QX+1.45,QY;PC=10;reg(new('water',[(BX+3.15*cos(2*pi*i/36),BY+3.15*sin(2*pi*i/36),-.13) for i in range(36)],[tuple(range(36))]),'bath',smooth=False)
def candle(x,y,z,h):lathe([(0,0),(.034,0),(.034,h),(0,h)],'linen',(x,y,z),n=10);lathe([(0,0),(.010,.012),(.007,.035),(0,.055)],'glow',(x,y,z+h),n=6)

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

