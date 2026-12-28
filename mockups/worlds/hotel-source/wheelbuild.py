# The Iron Wheel built properly: the model of wheelworld.py under a low orbit (earthview.py), with the light worked out and baked.
# LOOK=dusk|day CAM=hall|gallery|garden|dinner|prow [SPP=32] [SIZE=1280] python wheelbuild.py still   -> /tmp/bld/out/w_<CAM>_<LOOK>.png, a check of the light
# LOOK=dusk python wheelbuild.py ring  -> the rest of the wheel as a picture with see-through sky, for the painted distance
# LOOK=dusk python wheelbuild.py bake <4096> <64>  -> /tmp/bld/out/wheel_<zone>.npy and wheel.glb
import os,sys,json,time
import numpy as np
OB=os.environ.get('OB','/tmp/bld/out');JOB=sys.argv[1];LOOK=os.environ.get('LOOK','dusk');CAM=os.environ.get('CAM','hall');os.environ['TAKE']='hall';HERE=os.path.dirname(os.path.abspath(__file__));sys.argv=[sys.argv[0],'view']+sys.argv[2:]
_w=open(os.path.join(HERE,'wheelworld.py')).read();_w=_w[:_w.index("EYE,AT,FV,EL,XP=V_[TA]")]
_w=_w.replace("open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'periods.py'))","open(os.path.join(%r,'periods.py'))"%HERE).replace("M=Tr(0,-1,0)@Rx(4)@Tr(0,R0,0)","M=Tr(0,-1,0)@Rx(-6)@Tr(0,R0,0)") # the far side of the wheel dips, so that it hides the sea and not the war
exec(compile(_w,'wheelworld.py','exec'))
PEOPLE=JOB=='still' and not os.environ.get('EMPTY')
if not PEOPLE:
    def folk(*a,**k):pass
MENAT=[]
if JOB=='bake':  # what the page draws by itself: the pieces, the old men
    def ps_(z):pass
    def man(k,M,look=None,tilt=0):p=M.translation;MENAT.append([k,[round(v,3) for v in p],round(math.degrees(math.atan2(M[1][0],M[0][0])),1)])
if JOB!='ring':
    for f,n in((hall,'hall'),(gallery,'gallery'),(west,'garden'),(tub,'tub'),(bath,'bath'),(dining,'dining'),(shell,'shell'),(vault,'vault'),(skins,'skins'),(prow,'prow')):
        with part(n):TA=n if n in('bath','shell') else 'hall';EYE=tuple(WP(-20.9,-.5,1.75));f() # their outer hulls are left out, so that the windows look out
TA='hall'
if JOB!='bake':ring()
# ---------------------------------------------------------------- light: the last sun from the left, the Earth's own shine, lamps
z=json.load(open(f'/tmp/bld/fires_{LOOK}.json'));a=np.load(f'/tmp/bld/pano_{LOOK}.npy').astype(np.float32);h,w=a.shape[:2];XE=dict(dusk=1.5,day=1.)[LOOK]
r=np.random.default_rng(1);st=np.zeros((h,w),np.float32);n=2600;v=np.arcsin(r.uniform(-1,1,n));st[((.5-v/np.pi)*(h-1)).astype(int),r.integers(0,w,n)]=np.minimum(2.5,.10*(1/r.uniform(.02,1,n))**.8);dark=a.max(-1)<.004;a=a*XE+(st*dark)[...,None]*np.array([1,.97,.92],np.float32)+.0006
im=bpy.data.images.new('pano',w,h,float_buffer=True,alpha=False);im.colorspace_settings.name='Linear Rec.709';b=np.ones((h,w,4),np.float32);b[...,:3]=np.roll(a,-w//4,1)[::-1];im.pixels.foreach_set(b.ravel());im.update()
W_=bpy.data.worlds.new('w');S.world=W_;W_.use_nodes=True;N=W_.node_tree.nodes;L=W_.node_tree.links;t=N.new('ShaderNodeTexEnvironment');t.image=im;L.new(t.outputs[0],N['Background'].inputs[0]);N['Background'].inputs[1].default_value=1.
lp=N.new('ShaderNodeLightPath');mx=N.new('ShaderNodeMix');mx.inputs[2].default_value=dict(dusk=3.2,day=1.2)[LOOK];mx.inputs[3].default_value=1.;L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);L.new(mx.outputs[0],N['Background'].inputs[1]) # the Earth's shine is helped along, as a long exposure would
su=bpy.data.lights.new('sun','SUN');su.energy=dict(dusk=3.4,day=4.6)[LOOK];su.color=dict(dusk=(1,.56,.27),day=(1,.94,.84))[LOOK];su.angle=.02;so=bpy.data.objects.new('sun',su);C.objects.link(so);SUN=Vector(z['sun']) if LOOK=='dusk' else Vector((-.55,-.10,.62));so.rotation_euler=SUN.to_track_quat('Z','Y').to_euler()
LK=dict(dusk=2.6,day=1.)[LOOK]
if JOB!='ring':
    for p,e,c,q in LIGHTS:l=bpy.data.lights.new('l','POINT');l.energy=e*LK;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p;o.visible_camera=False
for n_,k_ in(('pooll',.16),('water2',.3)):
    if n_ in MATS and LOOK=='dusk':MATS[n_].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value*=k_ # lit from below, softly
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.sample_clamp_indirect=3.;S.cycles.use_denoising=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
if JOB=='still':
    V3=dict(hall=((-1.6,-5.6,1.95),(.35,4,2.35),90),wide=((-.6,-8.6,4.95),(0,4,3.2),84),gallery=((1.9,-7.0,5.05),(-.35,3,2.3),88),prow=((-1.35,13.9,1.85),(.75,20,2.1),88),garden=(tuple(WP(-8.2,-.9,1.8)),tuple(WP(-14,1.5,1.9)),88),dinner=(tuple(WP(12.4,.1,1.95)),tuple(WP(14.0,6,1.9)),84))
    E_,A_,F_=V3[CAM];X=int(os.environ.get('SIZE',1280));S.cycles.samples=int(os.environ.get('SPP',24));S.render.resolution_x,S.render.resolution_y=X,X*9//16;S.view_settings.exposure=.55 if LOOK=='dusk' else .35
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_end=5000;co.location=E_;c.angle=rad(F_);co.rotation_euler=(Vector(A_)-Vector(E_)).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/tmp/bld/out/w_{CAM}_{LOOK}.png';bpy.ops.render.render(write_still=True);raise SystemExit
if JOB=='ring':  # seen from the middle of the hall; everything near is left out
    S.cycles.samples=int(os.environ.get('SPP',24));S.render.film_transparent=True;c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.type='PANO';c.panorama_type='EQUIRECTANGULAR';c.clip_end=5000;AZ,E0_,E1_=100,-40,50;c.longitude_min,c.longitude_max=-rad(AZ),rad(AZ);c.latitude_min,c.latitude_max=rad(E0_),rad(E1_)
    co.location=(0,0,1.9);co.rotation_euler=(pi/2,0,0);S.render.resolution_x=int(os.environ.get('SIZE',6667));S.render.resolution_y=round(S.render.resolution_x*(E1_-E0_)/(2*AZ));S.view_settings.view_transform='Raw';S.view_settings.look='None';S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_mode='RGBA';S.render.filepath=f'/tmp/bld/out/ring_{LOOK}.exr';bpy.ops.render.render(write_still=True);raise SystemExit
if JOB=='env':  # what polished things mirror
    S.cycles.samples=48;c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.type='PANO';c.panorama_type='EQUIRECTANGULAR';co.location=(0,0,1.9);co.rotation_euler=(pi/2,0,0);S.render.resolution_x,S.render.resolution_y=1024,512
    S.view_settings.view_transform='Raw';S.view_settings.look='None';S.render.image_settings.file_format='OPEN_EXR';S.render.filepath=f'/tmp/bld/out/env_{LOOK}.exr';bpy.ops.render.render(write_still=True);raise SystemExit
# ---------------------------------------------------------------- bake: every zone becomes one mesh with one picture that holds colour and light together
SZ,SPP=int(sys.argv[2]),int(sys.argv[3]);ONLY=sys.argv[4] if len(sys.argv)>4 else 'HPGDKRM'
RF=set(o.name for o in ROOF);SIZES['iron']=[o for o in SIZES['hall'] if o.name in RF];SIZES['hall']=[o for o in SIZES['hall'] if o.name not in RF];ZONE=dict(H=('hall',),K=('iron','skins'),P=('gallery','prow'),G=('garden','tub'),D=('dining',),R=('bath','shell','vault'))
S.cycles.caustics_reflective=S.cycles.caustics_refractive=False;S.cycles.use_light_tree=True;S.cycles.use_denoising=False
for m in bpy.data.materials:  # metals are baked matt; their shine comes from the page
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
        b=m.node_tree.nodes['Principled BSDF'];m['metal']=float(b.inputs['Metallic'].default_value);m['rough']=float(b.inputs['Roughness'].default_value);b.inputs['Metallic'].default_value=0;b.inputs['Specular IOR Level'].default_value=0
def join(objs,name):
    dg=bpy.context.evaluated_depsgraph_get();ms=[];V=[];F=[];MI=[];SM=[];mats=[];UVs=[];COL=[];DO=[];cn=None;nv=0
    for o in objs:
        e=o.evaluated_get(dg);m=e.to_mesh();M=np.array(o.matrix_world);n=len(m.vertices);v=np.empty(n*3,np.float64);m.vertices.foreach_get('co',v);V.append((np.c_[v.reshape(-1,3),np.ones(n)]@M.T)[:,:3]);flip=np.linalg.det(M[:3,:3])<0;loc=[]
        for t in o.data.materials:
            if t not in mats:mats.append(t)
            loc.append(mats.index(t))
        uv=m.uv_layers.active.data if m.uv_layers.active else None
        ca=m.color_attributes[0] if len(m.color_attributes) else None;cc=np.ones(len(m.loops)*4,np.float32).reshape(-1,4)
        if ca:
            cn=ca.name;q=np.empty(len(ca.data)*4,np.float32);ca.data.foreach_get('color',q);q=q.reshape(-1,4);vi=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',vi);cc=q[vi] if ca.domain=='POINT' else q
        for p in m.polygons:
            idx=list(p.vertices);l=list(p.loop_indices)
            if flip:idx.reverse();l.reverse()
            F.append([i+nv for i in idx]);MI.append(loc[min(p.material_index,len(loc)-1)] if loc else 0);DO.append(1+list(DOORS).index(o['door']) if 'door' in o else 0);SM.append(p.use_smooth);UVs+=[tuple(uv[k].uv) if uv else (0,0) for k in l];COL.append(cc[l])
        nv+=n;e.to_mesh_clear()
    me=bpy.data.meshes.new(name);me.from_pydata(np.concatenate(V).tolist(),[],F);[me.materials.append(t) for t in mats];me.polygons.foreach_set('material_index',MI);me.polygons.foreach_set('use_smooth',SM);me.attributes.new('door','INT','FACE').data.foreach_set('value',DO);u=me.uv_layers.new(name='u');u.data.foreach_set('uv',np.array(UVs,np.float32).ravel());
    if cn:c_=me.color_attributes.new(cn,'FLOAT_COLOR','CORNER');c_.data.foreach_set('color',np.concatenate(COL).ravel())
    me.update();bm=bmesh.new();bm.from_mesh(me);bm.normal_update();dl=[f for f in bm.faces if f.normal.z<-.9 and f.calc_center_median().z<-.05 and f.calc_area()>.02];bmesh.ops.delete(bm,geom=dl,context='FACES');bm.to_mesh(me);bm.free();me.set_sharp_from_angle(angle=rad(42));o=bpy.data.objects.new(name,me);C.objects.link(o);return o
isboard=lambda o:any(m and m.name.startswith('board') for m in o.data.materials)
bpy.context.view_layer.update();G_={}
for z_,ps in ZONE.items():G_[z_]=join([o for p in ps for o in SIZES[p] if not isboard(o)],'wheel_'+z_)
bd=[o for o in C.objects if o.type=='MESH' and isboard(o)];easel=[o for o in bd if (o.matrix_world@o.data.vertices[0].co).z>.89 or (o.matrix_world@o.data.vertices[2].co).z>.89];[bpy.data.objects.remove(o) for o in easel];bd=[o for o in bd if o not in easel];G_['M']=join(bd,'wheel_M')
for o in OBJ+bd:o.hide_render=True;o.hide_viewport=True
print('left out',[o.name for o in C.objects if o.type=='MESH' and not o.hide_render and o not in G_.values()][:20])
SMALL={'leaf','leaf2','leaf3','win','ink','bark'}
def unwrap(o,margin):
    M=o.data;bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);M.uv_layers.active=M.uv_layers.new(name='bake');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=rad(66),island_margin=0,area_weight=.2,correct_aspect=True,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale()
    bm=bmesh.from_edit_mesh(M);uvl=bm.loops.layers.uv['bake'];k={i:(.45 if m.name in SMALL else .5 if m.name in('hull','iron','white2') else 2.2 if m.name in('scope','scopec') else 1.25 if m.name in('enc','smoked','velvet','teak') else 1.) for i,m in enumerate(M.materials)}
    for f in bm.faces:
        q=k[f.material_index]
        if q!=1:
            for lp in f.loops:lp[uvl].uv*=q
    bmesh.update_edit_mesh(M);bpy.ops.uv.pack_islands(margin=margin,margin_method='FRACTION',shape_method='AABB',rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
    a=np.empty(len(M.loops)*2,np.float32);M.uv_layers['bake'].data.foreach_get('uv',a);a=a.reshape(-1,2);s=0.
    for p in M.polygons:q=a[p.loop_start:p.loop_start+p.loop_total];s+=abs(np.dot(q[:,0],np.roll(q[:,1],1))-np.dot(q[:,1],np.roll(q[:,0],1)))/2
    print(o.name,'triangles',sum(len(p.vertices)-2 for p in M.polygons),'area',round(sum(p.area for p in M.polygons)),'m2, picture used',round(s,3),flush=True)
def bake(z_,sz,spp):
    o=G_[z_];t0=time.time();im=bpy.data.images.new('b'+z_,sz,sz,float_buffer=True,alpha=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.zeros(sz*sz*4,np.float32))
    for m in o.data.materials:
        N=m.node_tree.nodes;t=N.get('BK') or N.new('ShaderNodeTexImage');t.name='BK';t.image=im;N.active=t
        q=N.get('BI')
        if q and not q.inputs[0].is_linked:u=N.new('ShaderNodeUVMap');u.uv_map='u';m.node_tree.links.new(u.outputs[0],q.inputs[0])
        for n in N:  # patterns that follow the first map keep doing so
            if n.type=='TEX_COORD':
                for l in list(n.outputs['UV'].links):u=N.new('ShaderNodeUVMap');u.uv_map='u';m.node_tree.links.new(u.outputs[0],l.to_socket)
    S.cycles.samples=spp;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;S.render.bake.margin=0
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=0) if z_=='M' else bpy.ops.object.bake(type='COMBINED',pass_filter={'DIRECT','INDIRECT','COLOR','DIFFUSE','EMIT'},margin=0);a=np.empty(sz*sz*4,np.float32);im.pixels.foreach_get(a);np.save(f'{OB}/wheel_{z_}_{LOOK}.npy',a.reshape(sz,sz,4)[::-1].astype(np.float16));print('BAKED',z_,round(time.time()-t0),'s',flush=True)
for z_ in G_:
    if z_!='M':unwrap(G_[z_],.0008)
    else:
        o=G_[z_];M=o.data;u=M.uv_layers.new(name='bake');M.uv_layers.active=u;n=len(M.polygons)
        for i,p in enumerate(M.polygons):
            for l in p.loop_indices:q=M.uv_layers['u'].data[l].uv;u.data[l].uv=((i+.004+.992*q[0])/n,q[1]) 
        print('boards',n)
    M=G_[z_].data;at=M.color_attributes.new('shine','BYTE_COLOR','CORNER');M.color_attributes.active_color=at;sh=np.array([(m.get('metal',0.),m.get('rough',.6),1. if m.name in('enc','teak','smoked','oak2','ebony','trav') else 0.,1.) for m in M.materials],np.float32);mi=np.empty(len(M.polygons),np.int32);M.polygons.foreach_get('material_index',mi);lt=np.empty(len(M.polygons),np.int32);M.polygons.foreach_get('loop_total',lt);at.data.foreach_set('color_srgb',np.repeat(sh[mi],lt,0).ravel())
if 'glb' in ONLY or len(ONLY)>3:
    for o in G_.values():o.hide_render=False
    bpy.ops.object.select_all(action='DESELECT')
    k=bpy.data.materials.new('plain');keep={}
    for o in G_.values():
        o.select_set(True);keep[o.name]=[list(o.data.materials),np.empty(len(o.data.polygons),np.int32)];o.data.polygons.foreach_get('material_index',keep[o.name][1])
    for o in G_.values():
        d=o.data.copy();o['full']=d.name;full=o.data;keep[o.name].append(full);o.data=d;d.materials.clear();d.materials.append(k);d.polygons.foreach_set('material_index',np.zeros(len(d.polygons),np.int32));d.uv_layers.remove(d.uv_layers['u']);[d.color_attributes.remove(d.color_attributes[n]) for n in [c.name for c in d.color_attributes if c.name!='shine']]
    for o in list(G_.values()):  # the doors leave as shapes of their own, on the same picture
        a=o.data.attributes.get('door');v=np.zeros(len(o.data.polygons),np.int32);a and a.data.foreach_get('value',v)
        for k_ in sorted(set(v.tolist())-{0}):
            q=o.data.copy();bm=bmesh.new();bm.from_mesh(q);y=bm.faces.layers.int['door'];bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[y]!=k_],context='FACES');bm.to_mesh(q);bm.free();n_='door_'+o.name[-1]+'_'+list(DOORS)[k_-1];e=bpy.data.objects.new(n_,q);C.objects.link(e);e.select_set(True)
        if v.any():bm=bmesh.new();bm.from_mesh(o.data);y=bm.faces.layers.int['door'];bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[y]],context='FACES');bm.to_mesh(o.data);bm.free()
    for o in C.objects:
        if o.type=='MESH' and o.select_get() and o.data.attributes.get('door'):o.data.attributes.remove(o.data.attributes['door'])
    bpy.ops.export_scene.gltf(filepath=OB+'/wheel.glb',use_selection=True,export_format='GLB',export_materials='NONE',export_normals=True,export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_yup=True,export_apply=False)
    for o in G_.values():o.data=keep[o.name][2]
json.dump(dict(lights=[(list(p),e*LK,list(c)) for p,e,c,q in LIGHTS],sun=list(SUN),doors=DOORS,men=MENAT),open('/tmp/bld/out/wheel.json','w'))
if 'count' in sys.argv:raise SystemExit
for z_ in ONLY:
    if z_ in G_:bake(z_,dict(M=SZ//4).get(z_,SZ),SPP)
