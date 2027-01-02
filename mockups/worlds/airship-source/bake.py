# Run by ship.py when VIEW=bake: works out all light beforehand and writes the ship for the live page.
# Big flat surfaces get a light picture; rods, ropes and small rounded things carry their light on their corners, which costs no picture at all.
# VIEW=bake IT=1 [LM=2048] [SPP=48] python ship.py   ->  /tmp/bld/out/ship.npz, lm_in.npy, lm_out.npy, lm_board.npy        (then pack.py)
OUT9=os.environ.get('OUT9','/tmp/bld/out/')   # where it is written
import math,time
NAME=globals().get('NAME','ship');T0=time.time();LM=int(os.environ.get('LM',2048));SPP=int(os.environ.get('SPP',48));say=lambda *a:print('BAKE',round(time.time()-T0),*a,flush=True)
for o in folk:bpy.data.objects.remove(o)
of={};PV={}
for k,L in GRP.items():
    for o in L:of[o.name]=k
for i,(M,L) in enumerate(PROPS):
    for o in L:of[o.name]='prop%d'%i
    PV['prop%d'%i]=[list(r) for r in M]
for n_,(M,L) in MOVE.items():
    for o in L:of[o.name]=n_
    PV[n_]=[list(r) for r in M]
PART=list(GRP)+['prop%d'%i for i in range(len(PROPS))]+list(MOVE)
INNER=globals().get('INNER') or {'lower','ceil','lceil'}
def slim(me):  # how wide the faces are, weighing big faces more
    a=w=0.
    for p in me.polygons:
        v=[me.vertices[i].co for i in p.vertices];e=max((v[i]-v[i-1]).length for i in range(len(v)));a+=p.area;w+=p.area*(p.area/max(e,1e-6))
    return w/max(a,1e-9)
dg_=bpy.context.evaluated_depsgraph_get();G_={'in':[],'out':[],'rod':[]}
for o in list(OBJ):
    try:n=o.name
    except ReferenceError:continue
    if n not in of or not o.data.materials or o.data.materials[0].name=='board':continue
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg_),preserve_all_data_layers=False,depsgraph=dg_);me.transform(o.matrix_world)
    if o.matrix_world.determinant()<0:me.flip_normals()
    while me.uv_layers:me.uv_layers.remove(me.uv_layers[0])
    for a in[a.name for a in me.attributes if not a.is_internal and not a.is_required and a.name not in('sharp_face','sharp_edge','custom_normal')]:
        if a in me.attributes and a not in('position','material_index'):me.attributes.remove(me.attributes[a])
    b_=bmesh.new();b_.from_mesh(me)
    if all(e.is_manifold for e in b_.edges) and b_.calc_volume(signed=True)<0:me.flip_normals()  # closed shapes that were built inside out
    b_.free()
    p=of[n];me.attributes.new('pc','INT','FACE').data.foreach_set('value',[PART.index(p)]*len(me.polygons));q=bpy.data.objects.new('n',me);G_['rod' if p.startswith('prop') or p in MOVE and p!='car' or slim(me)<.07 else 'in' if p in INNER or p=='upper' and not n.startswith('cell') else 'out'].append(q)
for o in list(bpy.data.objects):
    if o.name in of:bpy.data.objects.remove(o)
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='board':bpy.data.objects.remove(o)
J={}
for k,L in G_.items():
    for q in L:C.objects.link(q)
    bpy.ops.object.select_all(action='DESELECT');[q.select_set(True) for q in L];bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();O=bpy.context.view_layer.objects.active;O.name=k;J[k]=O;say(k,len(O.data.polygons),'faces',sum(len(p.vertices)-2 for p in O.data.polygons),'triangles')
if globals().get('CULL') and not os.environ.get('NOCULL'):
    exec(compile(open(os.path.join(HERE,'cull.py')).read(),'cull.py','exec'));cull(J)
    if os.environ.get('CULLONLY'):raise SystemExit
for k in('in','out'):
    O=J[k];bpy.ops.object.select_all(action='DESELECT');O.select_set(True);bpy.context.view_layer.objects.active=O;O.data.uv_layers.new(name='Light')
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=rad(50),island_margin=.0008,area_weight=.2,correct_aspect=True,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.0009,margin_method='FRACTION',shape_method='AABB',rotate=True);bpy.ops.object.mode_set(mode='OBJECT');say('unfolded',k)
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.diffuse_bounces=5;S.cycles.sample_clamp_indirect=3.;S.cycles.caustics_reflective=S.cycles.caustics_refractive=False;S.cycles.transparent_max_bounces=8;S.cycles.use_denoising=False;S.render.bake.use_pass_color=False
def bake(O,out,sz,spp,**k):
    S.cycles.samples=spp;bpy.ops.object.select_all(action='DESELECT');O.select_set(True);bpy.context.view_layer.objects.active=O
    if sz:
        im=bpy.data.images.new(out,sz,sz,float_buffer=True);im.colorspace_settings.name='Linear Rec.709'
        for m in O.data.materials:t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.nodes.active=t
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=4 if sz else 0,**k)
    if sz:a=np.empty(sz*sz*4,np.float32);im.pixels.foreach_get(a);np.save(OUT9+'%s%s.npy'%('' if NAME=='ship' else NAME+'_',out),a.reshape(sz,sz,4)[::-1,:,:3])
    say('light',out)
# the light of a thin rod is kept in its corners, and the corners of a plain straight rod mostly lie inside whatever holds it up, in the dark: such rods are lit a little inwards from their ends
RM=J['rod'].data;rb=bmesh.new();rb.from_mesh(RM);rb.verts.ensure_lookup_table();seen=bytearray(len(rb.verts));keep={}
for v in rb.verts:
    if seen[v.index]:continue
    seen[v.index]=1;isl=[v]
    for w in isl:
        for e in w.link_edges:
            u=e.other_vert(w)
            if not seen[u.index]:seen[u.index]=1;isl.append(u)
    if len(isl)>16:continue
    far=lambda q:max(isl,key=lambda w:(w.co-q).length).co.copy()
    a_=far(isl[0].co);b_=far(a_);ln=(b_-a_).length;d_=(b_-a_)/max(ln,1e-6);mid=(a_+b_)/2
    if ln<.25:continue
    for w in isl:t=(w.co-mid).dot(d_);keep[w.index]=-d_*(math.copysign(min(.16*ln,.5),t))
rb.free()
for i,d_ in keep.items():RM.vertices[i].co+=d_
V=J['rod'].data.color_attributes.new('lit','FLOAT_COLOR','POINT');J['rod'].data.color_attributes.active_color=V;bake(J['rod'],'rod',0,SPP*4,target='VERTEX_COLORS')
for i,d_ in keep.items():RM.vertices[i].co-=d_
pb=new('bp',[(-BW/2,-BD/2,.886),(BW/2,-BD/2,.886),(BW/2,BD/2,.886),(-BW/2,BD/2,.886)],[(0,1,2,3)]);u=pb.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))];mb=bpy.data.materials.new('mb');mb.use_nodes=True;pb.data.materials.append(mb);bake(pb,'lm_board',384,SPP*3);bpy.data.objects.remove(pb)
bake(J['in'],'lm_in',LM,SPP);bake(J['out'],'lm_out',int(os.environ.get('LMOUT',LM)),SPP)
# ---- the shapes themselves, one batch for every part and material
D={'pivot':json.dumps(PV)};N_=[]
for k,O in J.items():
    M=O.data;M.calc_loop_triangles();n=len(M.loops);nt=len(M.loop_triangles);vi=np.empty(n,np.int32);M.loops.foreach_get('vertex_index',vi);co=np.empty(len(M.vertices)*3,np.float32);M.vertices.foreach_get('co',co);co=co.reshape(-1,3);nr=np.empty(n*3,np.float32);M.corner_normals.foreach_get('vector',nr);nr=nr.reshape(-1,3);tl=np.empty(nt*3,np.int32);M.loop_triangles.foreach_get('loops',tl);tl=tl.reshape(-1,3);tp_=np.empty(nt,np.int32);M.loop_triangles.foreach_get('polygon_index',tp_);pc=np.empty(len(M.polygons),np.int32);M.attributes['pc'].data.foreach_get('value',pc);mi=np.empty(len(M.polygons),np.int32);M.polygons.foreach_get('material_index',mi)
    if k=='rod':ex=np.empty(len(M.vertices)*4,np.float32);M.color_attributes['lit'].data.foreach_get('color',ex);ex=ex.reshape(-1,4)[vi,:3]
    else:ex=np.empty(n*2,np.float32);M.uv_layers['Light'].data.foreach_get('uv',ex);ex=ex.reshape(-1,2)
    for key in sorted(set(zip(pc[tp_].tolist(),mi[tp_].tolist()))):
        t=tl[(pc[tp_]==key[0])&(mi[tp_]==key[1])];l=t.ravel();row=np.concatenate([co[vi[l]].round(4),nr[l].round(2),ex[l].round(5)],1);u_,inv=np.unique(row,axis=0,return_inverse=True);nm='%s|%s|%s'%(PART[key[0]],M.materials[key[1]].name,k);D['v|'+nm]=u_.astype(np.float32);D['i|'+nm]=inv.ravel().astype(np.uint32);N_.append((nm,len(t)))
np.savez(OUT9+'%s.npz'%NAME,**D);say('done',sum(t for _,t in N_),'triangles',len(N_),'batches')
# what every material looks like, for the page
json.dump({m.name:dict(c=[round(x,3) for x in m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]],r=round(m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value,2),e=round(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value,2),t=[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name.startswith('t_')]) for m in bpy.data.materials if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes},open(OUT9+'%s.json'%('mats' if NAME=='ship' else NAME+'_mats'),'w'))
