# The ocean liner airship as a playable world. Run by plan_lux.py when BUILD=1: takes out what others made lighter, puts their parts in, slims the rest, and hands over to bake.py.
#   BUILD=1 VIEW=bake HULL=santos LM=2048 SPP=48 python3 plan_lux.py view -> /tmp/bld/out/liner.npz, liner_lm_*.npy      COUNT=1: only counts triangles
import collections
part(None);NAME='liner'
def etri(o):
    m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;return sum(len(p.vertices)-2 for p in m.polygons)
base=lambda o:o.name.split('.')[0]
mat0=lambda o:o.data.materials[0].name.split('.')[0] if o.type=='MESH' and o.data.materials else ''
def bb(o):q=[o.matrix_world@Vector(k) for k in o.bound_box];return [min(v[i] for v in q) for i in range(3)],[max(v[i] for v in q) for i in range(3)]
DROP=set()
def drop(o):DROP.add(o.name)
bpy.context.view_layer.update()
for k,L in GRP.items():
    for o in L:
        b,m=base(o),mat0(o);lo,hi=bb(o)
        if k in('hull','top') or m=='pane' or b in('cell','fair','panes','panes2','smap','tm','bigmap') or m=='canvas' and k=='upper':drop(o)   # the balloon and the terrace come made; panes are left out in every world; maps are drawn by the game
        if k=='lower' and b=='tube' and m=='alu' and lo[1]>-25.0 and hi[1]<-18.55 and min(abs(lo[0]),abs(hi[0]))>5:drop(o)                       # the ribs before the bar and the bath, which bring their own
for M,L in PROPS:[drop(o) for o in L]
PROPS.clear()
def cutaway(o,test):  # takes the faces out of one shape whose middle passes the test
    b=bmesh.new();b.from_mesh(o.data);W_=o.matrix_world;bmesh.ops.delete(b,geom=[f for f in b.faces if test(W_@f.calc_center_median())],context='FACES');b.to_mesh(o.data);b.free()
def freeze(o):  # bevels and the like become plain shape
    if o.modifiers:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
def thin(L):  # L: (shape, share of its faces to keep); all at once, because looking at the finished shapes again and again is slow
    for o,r_ in L:m=o.modifiers.new('d','DECIMATE');m.ratio=r_
    dg=bpy.context.evaluated_depsgraph_get();N_=[(o,bpy.data.meshes.new_from_object(o.evaluated_get(dg))) for o,_ in L]
    for o,me in N_:o.modifiers.clear();o.data=me
ROOMSIDE=lambda p:-25.05<p.y<-18.5 and abs(p.x)>5.3 and -.3<p.z<3.5
for o in GRP['lower']:
    if o.name in DROP:continue
    lo,hi=bb(o)
    if base(o) in('tube','sill') and hi[1]-lo[1]>12:cutaway(o,ROOMSIDE)
GRP['signs']=[]
for o in [o for o in bpy.data.objects if o.type=='FONT' and o.name.startswith('nm')]:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));q=bpy.data.objects.new('sign',me);q.matrix_world=o.matrix_world;C.objects.link(q);OBJ.append(q);GRP['signs'].append(q);me.materials.clear();me.materials.append(MATS['gilt']);bpy.data.objects.remove(o)
GONE=[o for L in GRP.values() for o in L if o.name in DROP]
for k in GRP:GRP[k]=[o for o in GRP[k] if o.name not in DROP]
OBJ[:]=[o for o in OBJ if o.name not in DROP]
for o in set(GONE):bpy.data.objects.remove(o)
# ---- made lighter: folds, vaults and small machines that nobody looks at from a hand away
SLIM=[(('drape',),None,.42),(('ceiling',),None,.45),(('oval',),None,.55),(None,('icopper','ibrass','iblack'),.5),(('leaf',),None,.75),(('tap',),None,.02)]
TH=[]
for L in GRP.values():
    for o in L:
        for n_,m_,r_ in SLIM:
            if (n_ is None or base(o) in n_) and (m_ is None or mat0(o) in m_) and len(o.data.polygons)>11:TH.append((o,r_));break
thin(TH)
# ---- what the other threads made
def append(f,skip=()):
    with bpy.data.libraries.load(os.path.join(HERE,f)) as (a,b):b.collections=[c for c in a.collections if c not in skip]
    return {c.name.split('.')[0]:list(c.objects) for c in b.collections if c}
def adopt(o,g):
    for i,m in enumerate(o.data.materials):
        n=m.name.split('.')[0] if m else 'upper'
        if n in MATS:o.data.materials[i]=MATS[n]
        else:MATS[n]=m
    o.name not in C.objects and C.objects.link(o);OBJ.append(o);GRP.setdefault(g,[]).append(o)
MATKEEP={k:MATS[k] for k in('cloth','cloth2') if k in MATS};[MATS.pop(k,None) for k in('cloth','cloth2','creamw')]
BAL=append('balloon_light.blend')
for k,L in BAL.items():
    for o in L:
        if k=='props':
            adopt(o,'hull');GRP['hull'].remove(o);PROPS.append((o.matrix_world.copy(),[o]))
        else:adopt(o,{'deck':'deck','roof':'roof'}.get(k,'hull'))
TD=18.11
if os.path.exists(os.path.join(HERE,'light_room.py')):exec(compile(open(os.path.join(HERE,'lux_rooms.py')).read(),'lux_rooms','exec'))
bpy.context.view_layer.update()
COUNT_={k:sum(etri(o) for o in L if o.type=='MESH') for k,L in GRP.items()};COUNT_['props']=sum(etri(o) for _,L in PROPS for o in L);print('BUILT',COUNT_,'ALL',sum(COUNT_.values()),flush=True)
if os.environ.get('COUNT'):
    for k,L in GRP.items():
        K_=collections.Counter()
        for o in L:K_[(base(o),mat0(o))]+=etri(o)
        print('GROUP',k,sum(K_.values()),K_.most_common(16))
    raise SystemExit
INNER={'lower','ceil','lceil','upper','loft','signs','bar','bath','pigeon'}
if os.environ.get('LOOK'):   # a quick look at the finished shapes with the ordinary camera: LOOK=saloon,three
    exec(ONEX.replace('FOLK=[','FOLK_=[')) if 0 else None
    CAMS.update(ONE);CAMS.update(three=((-80,50,3),(0,-20,9.4),50,.0),aft=((-72,-82,17),(0,-24,9.4),50,.0),near=((-31,20,5.0),(0,-13,6.0),62,.05),below=((-25,22,-12),(0,-10,7),62,.1),hole=((-9,-8,27),(0,-18,18),60,0))
    VIEWS=os.environ['LOOK'].split(',');i=_L0.index("S.render.engine='CYCLES';S.cycles.max_bounces=6",_L0.index("TRIANGLES"));exec(compile("import time\n"+_L0[i:],'render','exec'));raise SystemExit
exec(compile(open(os.path.join(HERE,'bake.py')).read(),'bake.py','exec'))
