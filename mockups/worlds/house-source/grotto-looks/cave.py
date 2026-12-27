# rough grotto looks. python cave.py <1|2|3> <a|b> <width> <samples> [grid step]
import sys;exec(open('/tmp/bldl/men_src.py').read())
from scipy import ndimage as nd
LOOK,VIEW,RW,SPP=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);H=float(sys.argv[5]) if len(sys.argv)>5 else .06
S=bpy.context.scene;rng=np.random.default_rng(7+LOOK)
COL['grey']=(.30,.30,.29)
MEN['stand']=dict(neck=(0,.03,1.47),body=[fig([('e',(0,.05,.98),(.205,.215,.24)),('e',(0,0,1.24),(.20,.13,.16)),('c',(-.17,0,1.34),(.17,0,1.34),.065),('c',(0,0,1.34),(0,.03,1.46),.055)]+[q for s in(1,-1) for q in(('c',(s*.21,0,1.32),(s*.29,.0,1.04),.05,.042),('c',(s*.29,.0,1.04),(s*.265,.09,.78),.040,.032),('e',(s*.262,.11,.72),(.035,.045,.06)),('c',(s*.10,0,.80),(s*.12,0,.08),.085,.045),('c',(s*.12,0,.045),(s*.13,.15,.035),.04,.034))],'skin',620,.05,.016)]+[fig([('c',(0,.02,.93),(0,.01,.52),.225,.205)],'white',160,.05)],head=head('skin','white'))
b0=[('e',(0,.0,.590),(.222,.186,.088))]+[('c',(s*.09,.05,.565),(s*.122,.19,.556),.104,.094) for s in(1,-1)]
MEN['bench']['body'][-1]=fig(b0,'blue',130,.05)
MEN['suit']=dict(neck=(0,.05,1.27),body=[fig(trunk+legs(1)+legs(-1),'skin3',540,.045)]+[fig([('c',(s*.185,-.01,1.115),(s*.30,.06,.90),.056,.042),('c',(s*.30,.06,.90),(s*-.05,.315,.93),.040,.032),('e',(s*-.09,.32,.935),(.05,.035,.035))],'skin3',110,.02,.012) for s in(1,-1)]+[fig(b0,'cap',130,.05)],head=head('skin3','grey',cap='blue'))
def mat(name,build):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');build(t,o);return m
def N(t,k,_in=None,**p):
    n=t.nodes.new(k)
    for a,b in p.items():setattr(n,a,b)
    for a,b in (_in or {}).items():
        if isinstance(b,bpy.types.NodeSocket):t.links.new(b,n.inputs[a])
        else:n.inputs[a].default_value=b
    return n
def plain(c,rough=.6,em=None,sss=0):
    def f(t,o):
        q={'Base Color':(*c,1),'Roughness':rough}
        if sss:q.update({'Subsurface Weight':sss,'Subsurface Radius':(.05,.02,.01),'Subsurface Scale':.5})
        if em:q.update({'Emission Color':(*em[0],1),'Emission Strength':em[1]})
        t.links.new(N(t,'ShaderNodeBsdfPrincipled',q).outputs[0],o.inputs[0])
    return mat('p',f)
MM={k:plain(c,.55,sss=.25 if 'skin' in k else 0) for k,c in COL.items()}
def man(k,p,yaw,look):  # yaw: he faces +Y turned by yaw; look: the point his head turns to
    B=Matrix.Translation(p)@Matrix.Rotation(yaw,4,'Z');nk=Vector(MEN[k]['neck']);d=B.inverted()@Vector(look)-nk;hy=max(-1.4,min(1.4,math.atan2(-d.x,d.y)));hp=max(-.5,min(.5,math.atan2(d.z-.15,math.hypot(d.x,d.y))))
    for part in('body','head'):
        for e,m in MEN[k][part]:
            e.materials.clear();e.materials.append(MM[m]);o=bpy.data.objects.new(k,e);C.objects.link(o);o.matrix_world=B if part=='body' else B@Matrix.Translation(nk)@Matrix.Rotation(hy,4,'Z')@Matrix.Rotation(hp,4,'X')
            s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=1
import math
# ---- noise and shapes on a grid
box=dict([(1,((-8,8),(-6.5,7),(-1.2,5.2))),(2,((-6.8,6.8),(-6.8,6.8),(-1.2,5.4))),(3,((-6,6),(-6.5,9.5),(-1.2,8.6)))])[LOOK]
ax=[np.arange(a,b+H,H,dtype=np.float32) for a,b in box];X,Y,Z=np.meshgrid(*ax,indexing='ij',sparse=True);sh=tuple(len(a) for a in ax)
def noise(sx,sy,sz,seed):  # smooth noise with features of the given size in metres, -1..1
    r=np.random.default_rng(seed);g=r.uniform(-1,1,[int((b-a)/s)+5 for (a,b),s in zip(box,(sx,sy,sz))]).astype(np.float32);g=nd.spline_filter(g)
    out=np.empty(sh,np.float32);yy,zz=np.meshgrid((ax[1]-box[1][0])/sy+1.5,(ax[2]-box[2][0])/sz+1.5,indexing='ij')
    for i,x in enumerate(ax[0]):out[i]=nd.map_coordinates(g,[np.full_like(yy,(x-box[0][0])/sx+1.5),yy,zz],order=3,prefilter=False)
    return out*1.6
def n2(s,seed):  # the same over the floor plan only
    r=np.random.default_rng(seed);g=nd.spline_filter(r.uniform(-1,1,(int((box[0][1]-box[0][0])/s)+5,int((box[1][1]-box[1][0])/s)+5)));a,b=np.meshgrid((ax[0]-box[0][0])/s+1.5,(ax[1]-box[1][0])/s+1.5,indexing='ij');return (nd.map_coordinates(g,[a,b],order=3,prefilter=False)*1.6).astype(np.float32)
def smn(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def ell(c,r):r=np.array(r,np.float32);return (np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2)-1)*r.min()
def spike(rock,x,y,tip,length,r,up=True,k=.22,p=.75):  # a stalactite (up) or stalagmite
    t=((Z-tip) if up else (tip-Z))/length;R=r*np.clip(t,0,2.2)**p;R=R*(1+.12*np.sin(Z*9+x*5));d=np.sqrt((X-x)**2+(Y-y)**2)-R;d=np.where(t<0,np.sqrt((X-x)**2+(Y-y)**2+(Z-tip)**2),d*.8);return smn(rock,d.astype(np.float32),k)
def step(v,at,w=.10):t=np.clip((v-at)/w+.5,0,1);return t*t*(3-2*t)
def niche(rock,p,nx,ny,w):  # a flattened patch of wall for the sign, and nothing in front of it
    L=math.hypot(nx,ny);nx/=L;ny/=L;d=(X-p[0])*nx+(Y-p[1])*ny;u=-(X-p[0])*ny+(Y-p[1])*nx;v=Z-p[2];h=w*.24;bx=lambda c,hd,hu,hv:np.maximum(np.maximum(np.abs(d-c)-hd,np.abs(u)-hu),np.abs(v)-hv).astype(np.float32)
    rock=smn(rock,bx(-.45,.32,w/2+.02,h/2+.10),.30);return -smn(-rock,bx(.95,.97,w/2+.02,h/2+.03),.22)
px,py=np.meshgrid(ax[0],ax[1],indexing='ij');J=lambda x,y:(int(round((x-box[0][0])/H)),int(round((y-box[1][0])/H)))
exec(open(f'/tmp/bldl/look{LOOK}.py').read().split('#--SCENE--')[0])   # gives rock (sdf, negative inside rock)
rock=np.pad(rock,1,constant_values=-1.);V,F,_,_=marching_cubes(-rock.astype(np.float32),0,spacing=(H,)*3);V=V-H+np.array([b[0] for b in box])
me=bpy.data.meshes.new('cave');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update();me.validate();cave=bpy.data.objects.new('cave',me);C.objects.link(cave);print('cave',len(F))
bvh=BVHTree.FromPolygons([Vector(v) for v in V[::1]],[tuple(map(int,f)) for f in F]) 
def down(x,y,z=2.2):h=bvh.ray_cast(Vector((x,y,z)),Vector((0,0,-1)));return h[0].z if h[0] else 0
def hit(a,b):a,b=Vector(a),Vector(b);h=bvh.ray_cast(a,(b-a).normalized());return h[0],h[1]
def area(p,at,size,col,w,shape='DISK',size_y=None,cam=False):
    l=bpy.data.lights.new('a','AREA');l.energy=w;l.color=col;l.shape=shape;l.size=size
    if size_y:l.size_y=size_y
    o=bpy.data.objects.new('a',l);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(at)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=cam;o.visible_glossy=cam;return o
def point(p,col,w,r=.05):l=bpy.data.lights.new('p','POINT');l.energy=w;l.color=col;l.shadow_soft_size=r;o=bpy.data.objects.new('p',l);C.objects.link(o);o.location=p;o.visible_glossy=False;return o
def obj(verts,faces,m,smooth=False):me=bpy.data.meshes.new('o');me.from_pydata(verts,[],faces);me.materials.append(m);o=bpy.data.objects.new('o',me);C.objects.link(o);me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons));return o
def plane(z,m,b=box):return obj([(b[0][0],b[1][0],z),(b[0][1],b[1][0],z),(b[0][1],b[1][1],z),(b[0][0],b[1][1],z)],[(0,1,2,3)],m)
def fall(x,y,yaw,w,h,z0,col=(.62,.86,.95),em=1.6,bow=.25):  # a sheet of water across the way in; it looks towards yaw
    n=40;vs=[];fs=[]
    for j in range(13):
        for i in range(n+1):
            u=i/n*2-1;a=j/12;vs.append((u*w/2,bow*(1-u*u)-.35*(1-a)**2*0+.10*math.sin(u*9)*.3,z0+h*a))
    for j in range(12):
        for i in range(n):b=j*(n+1)+i;fs.append((b,b+1,b+n+2,b+n+1))
    def f(t,o):
        co=N(t,'ShaderNodeTexCoord').outputs['Object'];mp=N(t,'ShaderNodeMapping',{'Vector':co,'Scale':(9,9,.55)});q=N(t,'ShaderNodeTexNoise',{'Vector':mp.outputs[0],'Scale':1.6,'Detail':5,'Roughness':.65});r=N(t,'ShaderNodeValToRGB',{'Fac':q.outputs[0]});r.color_ramp.elements[0].position=.36;r.color_ramp.elements[0].color=(col[0]*.10,col[1]*.16,col[2]*.22,1);r.color_ramp.elements[1].position=.68;r.color_ramp.elements[1].color=(*col,1)
        e=N(t,'ShaderNodeEmission',{'Color':r.outputs[0],'Strength':em});g=N(t,'ShaderNodeBsdfGlossy',{'Color':(.5,.5,.5,1),'Roughness':.25});t.links.new(N(t,'ShaderNodeAddShader',{0:e.outputs[0],1:g.outputs[0]}).outputs[0],o.inputs[0])
    o=obj(vs,fs,mat('fall',f),True);o.location=(x,y,0);o.rotation_euler=(0,0,yaw);return o
def sign(p,nrm,w=1.5,tilt=.0):  # a plain enamel notice, screwed to the rock
    from PIL import Image,ImageDraw,ImageFont
    fn='/tmp/bldl/sign.png';im=Image.new('RGB',(1500,360),(232,230,220));d=ImageDraw.Draw(im);ft=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',118);d.rectangle((26,26,1473,333),outline=(20,20,22),width=7);d.text((750,184),'THESE MEN ARE DEAF',font=ft,fill=(20,20,22),anchor='mm')
    for x in(58,1442):
        for y in(58,302):d.ellipse((x-13,y-13,x+13,y+13),fill=(120,118,112),outline=(50,50,50),width=3)
    im.save(fn);h=w*.24;me=bpy.data.meshes.new('s');me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)]+[(-w/2,.03,-h/2),(w/2,.03,-h/2),(w/2,.03,h/2),(-w/2,.03,h/2)],[],[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]);uv=me.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[i].uv=q
    for i in range(4,20):uv.data[i].uv=(.01,.5)
    def f(t,o):t.links.new(N(t,'ShaderNodeBsdfPrincipled',{'Base Color':N(t,'ShaderNodeTexImage',image=bpy.data.images.load(fn,check_existing=True)).outputs[0],'Roughness':.28,'Emission Color':(1,.97,.88,1),'Emission Strength':SIGN}).outputs[0],o.inputs[0])
    me.materials.append(mat('sign',f));o=bpy.data.objects.new('s',me);C.objects.link(o);n=Vector(nrm);n.z=0;n.normalize();o.location=Vector(p)+n*.05;o.rotation_euler=(0,tilt,math.atan2(n.x,-n.y));return o
def rockmat(c1,c2,c3,scale=1.,wet=.35,bump=.5,streak=1.,extra=None,veins=None):
    def f(t,o):
        g=N(t,'ShaderNodeNewGeometry');P=g.outputs['Position'];a=N(t,'ShaderNodeTexNoise',{'Vector':P,'Scale':.75*scale,'Detail':7,'Roughness':.6}).outputs[0];st=N(t,'ShaderNodeTexNoise',{'Vector':N(t,'ShaderNodeMapping',{'Vector':P,'Scale':(5,5,.45)}).outputs[0],'Scale':1.*scale,'Detail':6,'Roughness':.62}).outputs[0]
        band=N(t,'ShaderNodeTexNoise',{'Vector':N(t,'ShaderNodeMapping',{'Vector':P,'Scale':(.35,.35,3.2),'Rotation':(.12,.08,0)}).outputs[0],'Scale':1.3,'Detail':5,'Distortion':.6}).outputs[0]
        r=N(t,'ShaderNodeValToRGB',{'Fac':N(t,'ShaderNodeMath',{0:N(t,'ShaderNodeMath',{0:a,1:band},operation='ADD').outputs[0],1:.5},operation='MULTIPLY').outputs[0]});e=r.color_ramp.elements;e[0].position=.38;e[0].color=(*c1,1);e[1].position=.62;e[1].color=(*c3,1);m=e.new(.5);m.color=(*c2,1)
        k=N(t,'ShaderNodeMixRGB',{'Fac':.55*streak,'Color1':r.outputs[0],'Color2':N(t,'ShaderNodeValToRGB',{'Fac':st}).outputs[0]},blend_type='OVERLAY').outputs[0]
        fine=N(t,'ShaderNodeTexNoise',{'Vector':P,'Scale':9.*scale,'Detail':8,'Roughness':.62}).outputs[0];b1=N(t,'ShaderNodeBump',{'Height':st,'Strength':bump*streak,'Distance':.10});b2=N(t,'ShaderNodeBump',{'Height':fine,'Strength':bump*.8,'Distance':.045,'Normal':b1.outputs[0]})
        ro=N(t,'ShaderNodeMapRange',{0:a,1:.35,2:.65,3:max(.08,wet-.18),4:min(1,wet+.25)}).outputs[0];q=N(t,'ShaderNodeBsdfPrincipled',{'Base Color':k,'Roughness':ro,'Normal':b2.outputs[0],'Coat Weight':.25,'Coat Roughness':.12});s=q.outputs[0]
        if extra:s=extra(t,P,s,g)
        t.links.new(s,o.inputs[0])
    return mat('rock',f)
def mist(den,col=(1,1,1),b=box):
    o=obj([(b[0][i],b[1][j],b[2][k]) for i in(0,1) for j in(0,1) for k in(0,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat('m',lambda t,o:t.links.new(N(t,'ShaderNodeVolumeScatter',{'Color':(*col,1),'Density':den,'Anisotropy':.35}).outputs[0],o.inputs['Volume'])));return o
def seatlip(cx,cy,ang,r0=.3,lo=.30):  # going out from the pool, the first ledge you could sit on: where its edge is and how high
    dx,dy=math.sin(ang),math.cos(ang);prev=None;r=r0
    while r<8:
        z=down(cx+dx*r,cy+dy*r,1.6)
        if prev is not None and z-prev[-6 if len(prev)>5 else 0]>lo and prev[0] is not None:
            z=down(cx+dx*(r+.12),cy+dy*(r+.12),1.6)
            if z<.1:r+=.04;prev=[z];continue
            return cx+dx*(r+.10),cy+dy*(r+.10),z,r
        prev=(prev or [])+[z];r+=.04
    return None
def sitter(k,cx,cy,deg_,look,r0=.3,turn=0):
    a=math.radians(deg_);q=seatlip(cx,cy,a,r0)
    if not q:print('no ledge at',deg_);return
    x,y,z,r=q;print('sit',k,deg_,'r',round(r,2),'z',round(z,2));man(k,(x,y,z-.475),math.pi-a+math.radians(turn),look)
CAM=None;SIGN=.02
def camera(eye,at,fov):
    global CAM;c=bpy.data.cameras.new('c');c.angle=math.radians(fov);o=bpy.data.objects.new('c',c);C.objects.link(o);o.location=eye;o.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler();S.camera=o;c.clip_start=.05;CAM=eye
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[1].default_value=0;EXPO=0.;LOOKS='AgX - Medium High Contrast'
exec(open(f'/tmp/bldl/look{LOOK}.py').read().split('#--SCENE--')[1])
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=SPP;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=7;c.diffuse_bounces=4;c.glossy_bounces=3;c.volume_bounces=1;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False;c.use_adaptive_sampling=True
S.render.resolution_x=RW;S.render.resolution_y=int(RW*.625);S.view_settings.view_transform='AgX';S.view_settings.look=LOOKS;S.view_settings.exposure=EXPO;S.render.image_settings.file_format='PNG';S.render.filepath=f'/tmp/bldl/o{LOOK}{VIEW}.png';bpy.ops.render.render(write_still=True)
