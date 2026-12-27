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
pn=np.load('/tmp/bldg/out/pano_env.npy').astype(np.float32);h_,w_=pn.shape[:2];im=bpy.data.images.new('pano',w_,h_,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.concatenate([pn[::-1],np.ones((h_,w_,1),np.float32)],-1).ravel());ev=N.new('ShaderNodeTexEnvironment');ev.image=im;mp=N.new('ShaderNodeMapping');tc=N.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value=(0,0,-pi/2);L.new(tc.outputs['Generated'],mp.inputs[0]);L.new(mp.outputs[0],ev.inputs[0]);L.new(ev.outputs[0],N['Background'].inputs[0]);N['Background'].inputs[1].default_value=1.05
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.sample_clamp_indirect=2.;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False;S.cycles.use_light_tree=True;S.cycles.diffuse_bounces=5;S.cycles.use_denoising=True
bl=bpy.data.lights.new('bulb','POINT');bl.energy=26;bl.color=(1,.79,.56);bl.shadow_soft_size=.045;bo=bpy.data.objects.new('bulb',bl);C.objects.link(bo);bo.location=(*TXY,BZ-.11)
for nm,p,e,c,q in(('lamp',(QX-.75,QY-2.75,1.85),13,(1,.72,.45),.06),('fire',(FX,FY,.78),14,(1,.55,.25),.16),('lamp2',(QX-.35,QY+2.95,1.88),13,(1,.72,.45),.06),('alcove',(NX+.05,NY-.05,1.74),9,(1,.70,.42),.06),('signlamp',(QX+2.7,QY,2.75),7,(1,.76,.48),.08),('candles',(QX+2.7,QY+1.0,.95),5,(1,.70,.42),.10),('bathglow',(QX,QY,.40),26,(.30,.95,.90),.7),('tubglow',(JX,JY,JZ+.75),14,(.35,.9,1),.5),
    ('porch',(DX-.6,YF+.75,2.25),10,(1,.78,.52),.12),('hall',(0,-1.5,5.6),170,(1,.84,.64),1.2),('hearth',(*P(9.75,pi),.95),34,(1,.5,.2),.25),('hearth2',(*P(7.75,pi),.95),22,(1,.5,.2),.25),('counter',(*P(8.6,rad(130)),2.2),24,(1,.76,.48),.25),('bench',(*P(8.2,rad(228)),2.4),24,(1,.78,.5),.25),('map',(*P(5.3,pi),2.6),30,(1,.84,.64),.4),('upstairs',(*P(8.0,rad(185)),5.0),80,(1,.82,.6),.8),('pit',(PI_[0],PI_[1],.42),20,(1,.48,.18),.3)):
    l=bpy.data.lights.new(nm,'POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new(nm,l);C.objects.link(o);o.location=p
l=bpy.data.lights.new('daylight','AREA');l.shape='DISK';l.size=1.2;l.spread=1.8;l.energy=30;l.color=(.80,.93,1);o=bpy.data.objects.new('daylight',l);C.objects.link(o);o.location=(OX,OY,5.35);o.visible_camera=False  # the day through the hole in the roof
if MODE=='view':
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;S.render.resolution_x,S.render.resolution_y=1280,720;S.cycles.samples=20;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.75
    CAM=[((1.9,-4.9,1.75),(-1.5,3,1.72),100),((2.9,-6.95,BZ+1.72),(-1.6,3.4,.75),98),((.3,9.0,1.80),(-.5,-3.5,1.9),102),((-4.3,2.4,1.75),(LK[0],LK[1]+.3,1.0),92),((-1.2,-5.2,1.70),(8.6,-1.6,1.5),92),((LK[0]-.5,LK[1]+1.1,1.68),(1.4,-1.2,1.7),96),((2.0,4.0,1.72),(*P(7.0,rad(33)),1.45),76),((3.2,-7.6,1.7),(CX+.05,YF,1.3),70),((GX-3.2,GY+.6,1.7),(QX-3,QY,1.5),84),((GX+3,GY-3,1.7),(2,2,2.4),90),(tuple(JP(5.2))+(JZ+1.7,),(JX,JY,JZ+.6),76),((JX-.6,JY+1.4,JZ+1.5),(2,-1,2.2),92),((-34,34,12),(4,0,-1),50),((40,26,10),(6,0,-1),50),((QX+2.4,QY-1.7,1.62),(QX-3.5,QY+.6,1.1),92),((0,-30,9),(3,0,0),64),((QX-3.3,QY,1.66),(QX+3,QY-.9,1.35),92),((QX+1.1,QY+2.7,1.62),(NX,NY,1.0),88),((QX-3.0,QY-2.0,1.62),(QX+1.5,QY+1.5,2.2),95),((GX+1.5,GY+1.5,2.1),(QX-3,QY,2.4),84),((QX-1,QY-1.,1.5),(OX,OY,5),70)]
    for i,(e,a,f) in enumerate(CAM):
        if len(sys.argv)>2 and str(i) not in sys.argv[2].split(','):continue
        co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(a)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.render.filepath='/tmp/bldg/out/n%d.png'%i;bpy.ops.render.render(write_still=True)
else:
    SZ,SPP,NM=int(sys.argv[2]),int(sys.argv[3]),(sys.argv[4] if len(sys.argv)>4 else 'ABTXG');import time
    S.render.bake.use_pass_direct=True;S.render.bake.use_pass_indirect=True;S.render.bake.use_pass_color=False
    def bake(O,sz,spp,out,mar):
        t0=time.time();S.cycles.samples=spp;im=bpy.data.images.new(out,sz,sz,float_buffer=True);im.colorspace_settings.name='Linear Rec.709'
        for m in O.data.materials:
            t=m.node_tree.nodes.get('BK') or m.node_tree.nodes.new('ShaderNodeTexImage');t.name='BK';t.image=im;m.node_tree.nodes.active=t
        bpy.ops.object.select_all(action='DESELECT');O.select_set(True);bpy.context.view_layer.objects.active=O;S.render.bake.margin=mar;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=mar)
        a=np.empty(sz*sz*4,np.float32);im.pixels.foreach_get(a);np.save('/tmp/bldg/out/%s.npy'%out,a.reshape(sz,sz,4)[::-1,:,:3]);print('bake',out,time.time()-t0,flush=True)
    if 'X' in NM:bake(X_,SZ,SPP,'lightx',6)
    if 'G' in NM:bake(G_,SZ*3//4,SPP*3//2,'lightg',6)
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
bpy.ops.export_scene.gltf(filepath='/tmp/bldg/out/near.glb',use_selection=True,export_format='GLB',export_apply=False,export_yup=True,export_normals=True,export_texcoords=True,export_materials='EXPORT')
import os;print('glb',os.path.getsize('/tmp/bldg/out/near.glb'))
