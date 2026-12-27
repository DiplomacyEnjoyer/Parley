# The grotto: a round hollow of honey-coloured flowstone. Natural terraces step up round a milky hot pool, with candles on every ledge.
# It is a shell seen only from inside, so it may be bigger than the cliff it sits in. Colour and candlelight are painted into one picture.
# Units are metres from the middle of the pool; +Y looks down the valley and the way in is at -X. python grotto.py <light map size> <samples> [triangles]
import bpy,bmesh,sys,math,json,numpy as np,time
from math import pi,sin,cos,radians as rad
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from skimage.measure import marching_cubes
from scipy import ndimage as nd
SZ,SPP=int(sys.argv[1]),int(sys.argv[2]);TRI=int(sys.argv[3]) if len(sys.argv)>3 else 12500
MID=(24.9,-1.3)   # where the middle of the pool lies in the villa
OUT='/tmp/bldc/out/';H=.055;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection;rng=np.random.default_rng(9)
box=((-6.6,6.3),(-6.3,6.3),(-1.3,5.4));ax=[np.arange(a,b+H,H,dtype=np.float32) for a,b in box];X,Y,Z=np.meshgrid(*ax,indexing='ij',sparse=True);sh=tuple(len(a) for a in ax)
def noise(sx,sy,sz,seed):  # smooth noise with features of the given size in metres, -1..1
    r=np.random.default_rng(seed);g=nd.spline_filter(r.uniform(-1,1,[int((b-a)/s)+5 for (a,b),s in zip(box,(sx,sy,sz))]).astype(np.float32));out=np.empty(sh,np.float32);yy,zz=np.meshgrid((ax[1]-box[1][0])/sy+1.5,(ax[2]-box[2][0])/sz+1.5,indexing='ij')
    for i,x in enumerate(ax[0]):out[i]=nd.map_coordinates(g,[np.full_like(yy,(x-box[0][0])/sx+1.5),yy,zz],order=3,prefilter=False)
    return out*1.6
def n2(s,seed):  # the same over the floor plan only
    r=np.random.default_rng(seed);g=nd.spline_filter(r.uniform(-1,1,(int((box[0][1]-box[0][0])/s)+5,int((box[1][1]-box[1][0])/s)+5)));a,b=np.meshgrid((ax[0]-box[0][0])/s+1.5,(ax[1]-box[1][0])/s+1.5,indexing='ij');return (nd.map_coordinates(g,[a,b],order=3,prefilter=False)*1.6).astype(np.float32)
def smn(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def ell(c,r):r=np.array(r,np.float32);return (np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2)-1)*r.min()
def spike(rock,x,y,tip,length,r,k=.22,p=.75):  # a stalactite
    t=(Z-tip)/length;R=r*np.clip(t,0,2.2)**p*(1+.12*np.sin(Z*9+x*5));d=np.sqrt((X-x)**2+(Y-y)**2);d=np.where(t<0,np.sqrt(d*d+(Z-tip)**2),(d-R)*.8);return smn(rock,d.astype(np.float32),k)
def step(v,at,w=.10):t=np.clip((v-at)/w+.5,0,1);return t*t*(3-2*t)
def niche(rock,p,nx,ny,w,h):  # a flat patch of wall for the sign, and nothing in front of it
    L=math.hypot(nx,ny);nx/=L;ny/=L;d=(X-p[0])*nx+(Y-p[1])*ny;u=-(X-p[0])*ny+(Y-p[1])*nx;v=Z-p[2];bx=lambda c,hd,hu,hv:np.maximum(np.maximum(np.abs(d-c)-hd,np.abs(u)-hu),np.abs(v)-hv).astype(np.float32)
    rock=smn(rock,bx(-.45,.32,w/2+.02,h/2+.10),.30);return -smn(-rock,bx(.95,.97,w/2+.02,h/2+.03),.22)
px,py=np.meshgrid(ax[0],ax[1],indexing='ij')
# ---- the shape ----
air=ell((0,0,.75),(5.35,5.5,3.85));air=smn(air,ell((0,0,3.5),(2.2,2.2,1.6)),.9);air=smn(air,ell((2.7,-4.0,1.3),(1.9,1.7,1.7)),.5);air=smn(air,ell((1.6,4.3,1.4),(2.3,1.5,1.7)),.5)
air=air+.20*noise(1.6,1.6,1.8,21)+.11*noise(.45,.45,2.6,22)+.035*noise(.22,.22,.9,23)
way=(np.sqrt((np.abs(Y)/1.24)**2+(np.maximum(Z-1.22,0)/1.38)**2)-1)*1.2+.03*noise(.6,.6,.8,24);way=np.maximum(way,X+4.2);air=smn(air,way.astype(np.float32),.30)
ang=np.arctan2(px,py);rr=np.hypot(px,py*1.05)+.17*n2(1.5,4)+.10*n2(.55,5)-.09*np.abs(np.sin(ang*9+n2(1.,6)*2))
path=np.clip((1.75-np.abs(py))/.7,0,1)*np.clip((-1.6-px)/.8,0,1);path=path*path*(3-2*path)*6  # the terraces draw back where you come in
F_=np.full(rr.shape,-1.07,np.float32)+1.07*step(rr,2.52,.12)  # the pool; the first ledge is its rim, so whoever sits there has their feet in the water
for r_,h_ in((2.50,.22),(3.52,.40),(4.38,.42)):e=r_+path;F_=F_+h_*step(rr,e,.13)+.05*np.exp(-((rr-e-.10)/.07)**2)
F_=F_+.05*step(-px,4.75,.25)
rock=smn(-air,(Z-F_[:,:,None])*.75+.014*noise(.3,.3,.25,29),.15)
for i in range(34):
    a=rng.uniform(0,6.28);r=rng.uniform(1.2,4.1);x,y=r*sin(a),r*cos(a)
    if x<-1.8 and abs(y)<1.6 or x>1.9 and abs(y+.4)<1.3:continue
    rock=spike(rock,x,y,4.15-.42*r+rng.uniform(-.25,.5),rng.uniform(.6,1.2),rng.uniform(.08,.17),k=.25)
for y,q,l in((-1.75,2.15,.9),(-1.25,2.42,.8),(-.75,2.5,.6),(-.2,2.36,.75),(.35,2.52,.6),(.9,2.40,.8),(1.45,2.25,.9)):rock=spike(rock,-3.95+.25*abs(y)*(y>0),y,q,l,.17,k=.30)  # a fringe over the way in
for a,r in((40,4.35),(128,4.3),(-52,4.35),(-132,4.3)):x,y=r*sin(rad(a)),r*cos(rad(a));rock=smn(rock,(np.sqrt((X-x)**2+(Y-y)**2)-.25*(1+.8*np.abs((Z-1.8)/1.6)**2)-.03*np.sin(Z*11)).astype(np.float32)*.8,.35)
SG=(4.55,-.45,2.12);SN=(-1,.10);rock=niche(rock,SG,*SN,1.95,.50)
R_=np.pad(rock,1,constant_values=-1.);V,F,_,_=marching_cubes(-R_.astype(np.float32),0,spacing=(H,)*3);V=V-H+np.array([b[0] for b in box])
me=bpy.data.meshes.new('cave');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32));me.update();me.validate()
bvh=BVHTree.FromPolygons([Vector(v) for v in V],[tuple(map(int,f)) for f in F])
def down(x,y,z=2.0):h=bvh.ray_cast(Vector((x,y,z)),Vector((0,0,-1)));return (h[0].z,h[1]) if h[0] else (9,Vector())
# ---- clip away the box, everything under water that nobody sees, and thin it out ----
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(-6.22,0,0),plane_no=(1,0,0),clear_inner=True);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
seen=set();best=[]
for f in bm.faces:  # keep the largest connected piece
    if f in seen:continue
    q=[f];seen.add(f);k=[]
    while q:
        g=q.pop();k.append(g)
        for e in g.edges:
            for n in e.link_faces:
                if n not in seen:seen.add(n);q.append(n)
    if len(k)>len(best):best=k
B=set(best);wet=lambda f:f.calc_center_median().z<-.40 or f.calc_center_median().z<-.9
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f not in B or wet(f)],context='FACES');mid=Vector((0,0,1.4));f=min(bm.faces,key=lambda f:(f.calc_center_median()-Vector((0,4.8,1.6))).length)
if f.normal.dot(mid-f.calc_center_median())<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
bm.to_mesh(me);bm.free();cave=bpy.data.objects.new('cave',me);C.objects.link(cave);md=cave.modifiers.new('d','DECIMATE');md.ratio=TRI/len(me.polygons);m=bpy.data.meshes.new_from_object(cave.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(cave);cave=bpy.data.objects.new('cave',m);C.objects.link(cave);m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));print('cave',len(m.polygons))
# ---- colours ----
def N(t,k,_in=None,**p):
    n=t.nodes.new(k)
    for a,b in p.items():setattr(n,a,b)
    for a,b in (_in or {}).items():
        if isinstance(b,bpy.types.NodeSocket):t.links.new(b,n.inputs[a])
        else:n.inputs[a].default_value=b
    return n
def mat(name,q):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(N(t,'ShaderNodeBsdfPrincipled',q(t) if callable(q) else q).outputs[0],o.inputs[0]);return m
def stone(t):  # bands of flowstone, streaked where the water ran, darker towards the roof
    P=N(t,'ShaderNodeNewGeometry').outputs['Position'];z=N(t,'ShaderNodeSeparateXYZ',{0:P}).outputs[2]
    a=N(t,'ShaderNodeTexNoise',{'Vector':P,'Scale':.75,'Detail':7,'Roughness':.6}).outputs[0];st=N(t,'ShaderNodeTexNoise',{'Vector':N(t,'ShaderNodeMapping',{'Vector':P,'Scale':(5,5,.45)}).outputs[0],'Scale':1.,'Detail':6,'Roughness':.62}).outputs[0]
    band=N(t,'ShaderNodeTexNoise',{'Vector':N(t,'ShaderNodeMapping',{'Vector':P,'Scale':(.35,.35,3.2),'Rotation':(.12,.08,0)}).outputs[0],'Scale':1.3,'Detail':5,'Distortion':.6}).outputs[0]
    r=N(t,'ShaderNodeValToRGB',{'Fac':N(t,'ShaderNodeMath',{0:N(t,'ShaderNodeMath',{0:a,1:band},operation='ADD').outputs[0],1:.5},operation='MULTIPLY').outputs[0]});e=r.color_ramp.elements;e[0].position=.38;e[0].color=(.15,.075,.04,1);e[1].position=.62;e[1].color=(.70,.55,.38,1);m=e.new(.5);m.color=(.40,.25,.14,1)
    k=N(t,'ShaderNodeMixRGB',{'Fac':.42,'Color1':r.outputs[0],'Color2':N(t,'ShaderNodeValToRGB',{'Fac':st}).outputs[0]},blend_type='OVERLAY').outputs[0];k=N(t,'ShaderNodeMixRGB',{'Fac':N(t,'ShaderNodeMapRange',{0:z,1:1.8,2:4.4,3:0,4:.62}).outputs[0],'Color1':k,'Color2':(.10,.062,.05,1)}).outputs[0]
    fine=N(t,'ShaderNodeTexNoise',{'Vector':P,'Scale':9.,'Detail':8,'Roughness':.62}).outputs[0];b1=N(t,'ShaderNodeBump',{'Height':st,'Strength':.40,'Distance':.10});return {'Base Color':k,'Roughness':.8,'Normal':N(t,'ShaderNodeBump',{'Height':fine,'Strength':.40,'Distance':.045,'Normal':b1.outputs[0]}).outputs[0]}
ROCK=mat('cave',stone);WAX=mat('wax',{'Base Color':(.86,.74,.55,1),'Emission Color':(1,.62,.30,1),'Emission Strength':.25});WICK=mat('wick',{'Base Color':(0,0,0,1)});m.materials.append(ROCK)
# ---- candles ----
MEN=[('suit',46),('bench',112),('wise',-140)];FREE=[(-52,14),(60,0)];KEEP=[(m[1],11) for m in MEN]+[(-42,11)];cl=[];cv=[];cf=[];cm=[]
def candle(x,y,z,h,r):
    q=5;b=len(cv);a0=rng.uniform(0,6.28);cv.extend([(x+r*sin(a0+i/q*6.283),y+r*cos(a0+i/q*6.283),z+k) for k in(-.03,h) for i in range(q)]);cf.extend([(b+i,b+i+q,b+(i+1)%q+q,b+(i+1)%q) for i in range(q)]+[tuple(b+q+i for i in range(q))[::-1]]);cm.extend([0]*(q+1))
    b=len(cv);cv.extend([(x,y,z+h+.004)]+[(x+.012*sin(i),y+.012*cos(i),z+h+.026) for i in(0,2.09,4.19)]+[(x,y,z+h+.074)]);cf.extend([f for i in range(3) for f in((b,b+1+i,b+1+(i+1)%3),(b+4,b+1+(i+1)%3,b+1+i))]);cm.extend([1]*6)
nc=0;tries=0
while len(cl)<46 and tries<9000:
    tries+=1;a=rng.uniform(0,6.28);r=rng.uniform(3.22,5.0) if tries%5 else rng.uniform(2.75,3.3);x,y=r*sin(a),r*cos(a);d=math.degrees(a)
    if any(abs((d-k+180)%360-180)<w and r<4.15 for k,w in KEEP) or x<-1.5 and abs(y)<1.75 or any(math.hypot(x-c[0],y-c[1])<.56 for c in cl):continue
    z,n=down(x,y);
    if abs(n.z)<.88 or z<.15 or z>1.5:continue
    hh=.1
    for j in range(rng.integers(2,6)):
        u,v=x+(rng.normal(0,.12) if j else 0),y+(rng.normal(0,.12) if j else 0);z2,n2_=down(u,v)
        if abs(n2_.z)<.88 or abs(z2-z)>.12 or any(math.hypot(u-c[0],v-c[1])<.075 for c in cv[-90:]):continue
        q=rng.uniform(.06,.25);hh=max(hh,q);candle(u,v,z2,q,rng.uniform(.022,.040));nc+=1
    cl.append((x,y,z+hh+.10))
me=bpy.data.meshes.new('candles');me.from_pydata(cv,[],cf);me.materials.append(WAX);me.materials.append(WICK);me.polygons.foreach_set('material_index',cm);cd=bpy.data.objects.new('candles',me);C.objects.link(cd);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();print('candles',nc,'groups',len(cl))
# ---- where the men can sit: the edge of the first ledge at each angle ----
def lip(deg):
    a=rad(deg);r=2.0
    while r<4.6:
        z,_=down(r*sin(a),r*cos(a),1.6);z1,_=down((r+.22)*sin(a),(r+.22)*cos(a),1.6)
        if z>.15 and abs(z1-z)<.10:return round(r+.10,3),round(down((r+.10)*sin(a),(r+.10)*cos(a),1.6)[0],3)
        r+=.03
places={k+str(d):lip(d) for k,d in MEN};top=lambda x,y:round((bvh.ray_cast(Vector((x,y,1.5)),Vector((0,0,1)))[0] or Vector((0,0,9))).z,2);places['roof']=top(3.27*sin(rad(-42)),3.27*cos(rad(-42)));places['shower']=(3.25,round(down(3.25*sin(rad(-42)),3.25*cos(rad(-42)))[0],3))
fl=[(d,[round(down(r*sin(rad(d)),r*cos(rad(d)))[0],2) for r in(2.2,2.6,2.9,3.2,3.6,4.0,4.5)]) for d in range(-180,180,30)];wall=[bvh.ray_cast(Vector((2,SG[1]+u,SG[2]+v)),Vector((1,0,0)))[0].x for u in(-.9,0,.9) for v in(-.2,.2)]
print('places',places,'\nfloor',*fl,sep='\n ');print('wall at sign',[round(w,2) for w in wall]);json.dump(dict(mid=MID,men=places,sign=[max(-9,min(wall)),SG[1],SG[2]],candles=[[round(v,2) for v in c] for c in cl]),open(OUT+'places.json','w'))
# ---- light ----
def point(p,col,w,r=.05):l=bpy.data.lights.new('p','POINT');l.energy=w;l.color=col;l.shadow_soft_size=r;o=bpy.data.objects.new('p',l);C.objects.link(o);o.location=p
for c in cl:point(c,(1,.56,.24),4.6,.05)
def area(p,at,size,col,w):l=bpy.data.lights.new('a','AREA');l.energy=w;l.color=col;l.shape='DISK';l.size=size;o=bpy.data.objects.new('a',l);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(at)-Vector(p)).to_track_quat('-Z','Y').to_euler()
area((-5.6,0,1.4),(0,0,.4),2.0,(.62,.76,1),42);area((0,0,-.16),(0,0,3),3.6,(.42,.85,.80),16);area((3.0,-.2,3.2),(4.5,-.45,2.1),.4,(1,.80,.55),7)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.6,.35,1);w.node_tree.nodes['Background'].inputs[1].default_value=.0
# ---- one object, one light map ----
bpy.ops.object.select_all(action='DESELECT');cave.select_set(True);cd.select_set(True);bpy.context.view_layer.objects.active=cave;bpy.ops.object.join();O=cave;O.name='grotto';M=O.data;bm=bmesh.new();bm.from_mesh(M);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(M);bm.free();print('TRIS',len(M.polygons))
u0=M.uv_layers.new(name='UVMap')
for p in M.polygons:
    a=max(range(3),key=lambda i:abs(p.normal[i]))
    for li in p.loop_indices:c=M.vertices[M.loops[li].vertex_index].co;u0.data[li].uv=(c.x,c.y) if a==2 else ((c.y if a==0 else c.x),c.z)
l2=M.uv_layers.new(name='Light');M.uv_layers.active=l2;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=rad(74),island_margin=.0022,area_weight=.2,correct_aspect=True,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.003,margin_method='FRACTION',shape_method='CONVEX',rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SPP;S.cycles.max_bounces=6;S.cycles.diffuse_bounces=5;S.cycles.sample_clamp_indirect=3.;S.cycles.caustics_reflective=S.cycles.caustics_refractive=False;S.cycles.use_light_tree=True
im=bpy.data.images.new('g',SZ,SZ,float_buffer=True);im.colorspace_settings.name='Linear Rec.709'
for q in M.materials:t=q.node_tree.nodes.new('ShaderNodeTexImage');t.name='BK';t.image=im;q.node_tree.nodes.active=t
t0=time.time();S.render.bake.use_pass_color=True;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT','COLOR'},margin=5);a=np.empty(SZ*SZ*4,np.float32);im.pixels.foreach_get(a);np.save(OUT+(sys.argv[4] if len(sys.argv)>4 else 'grotto')+'.npy',a.reshape(SZ,SZ,4)[::-1,:,:3]);print('bake',time.time()-t0)
for q in M.materials:q.node_tree.nodes.remove(q.node_tree.nodes['BK'])
O.location=(*MID,0);M.uv_layers[0].active_render=True;bpy.ops.object.select_all(action='DESELECT');O.select_set(True);bpy.ops.object.transform_apply(location=True)
bpy.ops.export_scene.gltf(filepath=OUT+(sys.argv[4] if len(sys.argv)>4 else 'grotto')+'.glb',use_selection=True,export_format='GLB',export_yup=True,export_normals=True,export_texcoords=True,export_materials='EXPORT')
