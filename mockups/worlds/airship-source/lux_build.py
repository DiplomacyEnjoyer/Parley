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
        if b=='tube' and m=='steel' and lo[1]<-28 and hi[1]>-28.2 and hi[2]>3.8 and hi[0]-lo[0]<.1:drop(o)   # the sidecar's pole: the page draws a cable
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
for o in [o for o in bpy.data.objects if o.type=='FONT']:bpy.data.objects.remove(o)   # signs are drawn by the page
for o in MOVE['car'][1]:
    if mat0(o)=='sail':drop(o)   # no roof over the sidecar: from below one looks up at the ship, and the visitors' cage comes down there
for k,(M,L) in list(MOVE.items()):MOVE[k]=(M,[o for o in L if o.name not in DROP])
GONE=[o for L in GRP.values() for o in L if o.name in DROP]
for k in GRP:GRP[k]=[o for o in GRP[k] if o.name not in DROP]
OBJ[:]=[o for o in OBJ if o.name not in DROP]
for o in set(GONE):bpy.data.objects.remove(o)
# ---- made lighter: folds, vaults and small machines that nobody looks at from a hand away
SLIM=[(('drape',),None,.36),(('ceiling',),None,.45),(('oval',),None,.55),(None,('icopper','ibrass','iblack'),.5),(('leaf',),None,.75),(('tap',),None,.02),(('lathe',),('gilt',),.5),(('lathe',),('dimglow',),.5),(('lathe',),('wglass','gas'),.62)]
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
def light(p,e,c=(1,.90,.76),q=.4):   # the ship's own lamps are already lit; these are the ones that come with the added parts
    l=bpy.data.lights.new('l9','POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new('l9',l);C.objects.link(o);o.location=p
part('lower')   # the sidecar's gate, and two lamps in the passage
def gate_(M):[put(tube([(0,0,z),(1.02,0,z)],r_,m,6),M) for z,r_,m in((.98,.035,'mahog2'),(.10,.022,'gilt'))];B_(M,.05,.97,-.012,.012,.14,.90,'wicker',bev=0);[put(tube([(x,0,.06),(x,0,1.0)],.02,'gilt',5),M) for x in(.03,.99)]
_sy=-28.1+1.5*cos(rad(19.9));moving('dside',Tr(-.51,_sy,0),gate_)
for y in(-19.6,-22.0,-24.2):L_(Tr(0,y,CZS-.16),[(0,0),(.09,.01),(.17,.07),(.19,.15)],'dimglow',14);light((0,y,CZS-.45),26,(1,.84,.62),.25)
for y0,y1 in((-25.16,-22.42),(-21.18,-18.44)):   # the passage wears the same panels as the rest
    face(Tr(1.14,y1,0)@Rz(-90),y1-y0,[(0,.95,'mahog'),(.95,3.5,'white')],1.35);face(Tr(-1.14,y0,0)@Rz(90),y1-y0,[(0,.95,'mahog'),(.95,3.5,'white')],1.35)
mat('silkglow',(.86,.70,.44),.6,1.1);reg(new('glowc',[(-3.6,-21.2,6.55),(.7,-21.2,6.55),(.7,-18.9,6.55),(-3.6,-18.9,6.55)],[(0,1,2,3)]),'silkglow',smooth=False)   # daylight through the balloon's silk, over the skylight
part(None)
if os.path.exists(os.path.join(HERE,'light_rooms_load.py')):exec(compile(open(os.path.join(HERE,'lux_rooms.py')).read(),'lux_rooms','exec'))
bpy.context.view_layer.update()
for k in('upper','loft','lower'):   # no loft behind the painting any more (the owner, 2027-01-02)
    for o in list(GRP.get(k,[])):
        lo,hi=bb(o)
        if o.type=='MESH' and lo[0]>-2.6 and hi[0]<2.6 and lo[1]>-25.4 and hi[1]<-21.84 and lo[2]>ZG-.35 and hi[2]<6.6 and not any(o in L for _,L in MOVE.values()):GRP[k].remove(o);OBJ.remove(o) if o in OBJ else 0;bpy.data.objects.remove(o)
if 'dloft' in MOVE:   # the painting that hid its door is an ordinary painting now and stays on the wall
    _l=MOVE.pop('dloft')[1]
    for o in _l:
        for L in GRP.values():
            while o in L:L.remove(o)
        GRP['upper'].append(o)
for o in list(GRP.get('loft',[])):   # what was left of it: bags and boards behind the painting
    bpy.data.objects.remove(o)
GRP['loft']=[]
for o in list(MOVE['car'][1]):   # the round basket of before: the page draws the sidecar
    bpy.data.objects.remove(o)
MOVE.pop('car')
part('upper');reg(new('sill9',[(-4.16,-21.80,3.962),(-2.84,-21.80,3.962),(-2.84,-21.56,3.962),(-4.16,-21.56,3.962)],[(0,1,2,3)]),'mahog2',smooth=False);part(None)   # a threshold where two floors overlap
def alive(o):
    try:return bool(o.name)
    except ReferenceError:return False
for k in GRP:GRP[k]=[o for o in GRP[k] if alive(o)]
OBJ[:]=[o for o in OBJ if alive(o)]
for k,(M,L) in list(MOVE.items()):
    L=[o for o in L if alive(o)];MOVE[k]=(M,L)
    if not L:MOVE.pop(k)
TH=[]   # small rings and coils of wire with more corners than anybody sees
for L in GRP.values():
    for o in L:
        if o.type=='MESH' and base(o)=='tube' and len(o.data.polygons)>40:
            lo,hi=bb(o);d_=max(h-l for l,h in zip(lo,hi));n_=etri(o)
            if d_>=1.2 and mat0(o) in('gilt','alu','linen','mahog2','upper2') and n_>=(76 if mat0(o)=='alu' else 190):TH.append((o,.6))
            if d_<.5 and n_>=90:TH.append((o,.22 if n_>1000 else .34 if mat0(o)=='isteel' and n_==90 else .55))
thin(TH)
GRP['table']=[]   # the war table is a part of its own, so that the page can leave it out and draw another
for o in list(GRP['lower']):
    lo,hi=bb(o)
    if o.type=='MESH' and max(abs(lo[0]),abs(hi[0]))<2.4 and max(abs(lo[1]),abs(hi[1]))<2.3 and hi[2]<1.1 and hi[2]>.05 and mat0(o)!='rugg':GRP['lower'].remove(o);GRP['table'].append(o)
if os.environ.get('DUMP'):   # everything as it stands here in one file, so that lux_big.py can be tried without making the whole ship again
    import pickle
    for o in GRP['lower']+GRP['upper']:pass
    pickle.dump(dict(GRP={k:[o.name for o in L] for k,L in GRP.items()},MOVE={k:([list(r) for r in M],[o.name for o in L]) for k,(M,L) in MOVE.items()},PROPS=[([list(r) for r in M],[o.name for o in L]) for M,L in PROPS],OBJ=[o.name for o in OBJ],ZG=ZG,CZS=CZS),open('/tmp/bld/dump.pkl','wb'));bpy.ops.wm.save_as_mainfile(filepath='/tmp/bld/dump.blend');raise SystemExit
exec(compile(open(os.path.join(HERE,'lux_big.py')).read(),'lux_big','exec'))   # the larger ship; BIG=1 for the size of before
for o in GRP['ceil']:   # the round carpet of the map room, without corners
    if o.type=='MESH' and mat0(o)=='rugg' and len(o.data.vertices)<400:
        lo,hi=bb(o);r_=(hi[0]-lo[0])/2;z_=hi[2];nx_=96;V_=[(r_*cos(2*pi*i/nx_),r_*sin(2*pi*i/nx_),z_) for i in range(nx_)];me=bpy.data.meshes.new('round9');I_=o.matrix_world.inverted();me.from_pydata([I_@Vector(v) for v in V_],[],[tuple(range(nx_))]);me.materials.append(o.data.materials[0]);o.data=me;print('CARPET',r_,z_)
print('TABLE',[(base(o),mat0(o)) for o in GRP['table']])
COUNT_={k:sum(etri(o) for o in L if o.type=='MESH') for k,L in GRP.items()};COUNT_['props']=sum(etri(o) for _,L in PROPS for o in L);print('BUILT',COUNT_,'ALL',sum(COUNT_.values()),flush=True)
if os.environ.get('COUNT'):
    for k,L in GRP.items():
        K_=collections.Counter()
        for o in L:K_[(base(o),mat0(o))]+=etri(o)
        print('GROUP',k,sum(K_.values()),K_.most_common(16))
        H_=collections.Counter()
        for o in L:
            if o.type=='MESH' and base(o)=='tube':lo,hi=bb(o);H_[(mat0(o),etri(o),tuple(round(h-l,1) for l,h in zip(lo,hi)))]+=1
        print('TUBES',k,sorted(((n*q[1],n,q) for q,n in H_.items()),reverse=True)[:22])
    raise SystemExit
CULL=True
INNER={'car','lower','table','ceil','lceil','upper','loft','bar','bath','pigeon'}
if os.environ.get('LOOK'):   # a quick look at the finished shapes with the ordinary camera: LOOK=saloon,three
    exec(ONEX.replace('FOLK=[','FOLK_=[')) if 0 else None
    CAMS.update(ONE);CAMS.update(three=((-80,50,3),(0,-20,9.4),50,.0),aft=((-72,-82,17),(0,-24,9.4),50,.0),near=((-31,20,5.0),(0,-13,6.0),62,.05),below=((-25,22,-12),(0,-10,7),62,.1),hole=((-9,-8,27),(0,-18,18),60,0),bath=((-1.75,-21.9,1.8),(-4.9,-21.7,1.3),105,.5),bathb=((-5.0,-20.6,1.8),(-1.6,-22.3,1.25),105,.6),bar=((2.0,-23.3,1.75),(4.4,-21.2,1.45),102,.4),barb=((2.6,-20.0,1.70),(3.1,-25.1,1.45),95,.45),barc=((2.3,-23.6,1.70),(3.0,-18.5,1.5),95,.45),landl=((-4.4,-19.2,5.62),(.3,-22.0,5.1),95,.4),pig=((1.9,-28.6,1.7),(3.9,-26.0,1.2),96,.5),side=((0,-25.4,1.7),(0,-28.3,1.2),90,.5),loft9=((-.9,-22.4,5.55),(1.1,-24.4,5.1),92,.3),pic9=((-.8,-19.0,5.6),(-.75,-21.7,5.0),60,.3),lift=((-.6,-20.2,5.6),(1.6,-20.2,5.3),84,.4),roof=((1.2,-19.0,19.7),(-.2,-13,18.9),92,.1))
    if BG!=1:CAMS.update({k:cam9(v) for k,v in CAMS.items()});CAMS.update(pd=((-1.9,-22.3,5.6),(.9,-25.5,5.0),84,0),pf=((.9,4.6,1.74),(0,-12,3.3),88,0),pw=((1.3,-3.4,1.72),(-.5,-14,3.0),86,0),pu=((-2.6,-4.9,5.62),(1.0,-13.5,5.0),90,0),pb=((1.4,-15.2,1.72),(0,-4,3.4),88,0),pe=((-26,17,5.5),(0,-10,5.5),62,0),ps=((0,62,7),(0,0,7.5),34,0),ph=((0,5.9,2.55),(0,-9,3.9),78,0),pt=((-2.9,-9.0,1.72),(2.1,-21,3.1),80,0),pq=((-62,-16,9),(0,-16,8.5),62,0));print('CAMS',list(CAMS))
    VIEWS=os.environ['LOOK'].split(',');i=_L0.index("S.render.engine='CYCLES';S.cycles.max_bounces=6",_L0.index("TRIANGLES"));exec(compile("import time\n"+_L0[i:],'render','exec'));raise SystemExit
exec(compile(open(os.path.join(HERE,'bake.py')).read(),'bake.py','exec'))
