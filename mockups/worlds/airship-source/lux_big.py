# The larger ship (the owner, 2027-01-02): the map room at the bow keeps its size, because the ship looks most of a piece so from in front; behind the partition (y = -6.5) everything is a quarter longer
# and a fifth wider, with the upper ceiling 60 cm higher, and the balloon grows with it. Furniture, columns, lamps and the war table keep their size and only move along; rails keep their height.
# BIG=1 leaves everything as it was. Run by lux_build.py on the finished shapes. The same mapping, for the page: web/Parley.Web/wwwroot/villa/liner_size.js. Whoever changes one changes the other.
import numpy as np
from scipy.sparse import coo_matrix as _coo
from scipy.sparse.csgraph import connected_components as _cc
BG=float(os.environ.get('BIG','1.25'));BX=1.20 if BG!=1 else 1.;PW=-6.5;UF,UC,LIFT9=3.97,6.37,.60;HY=-28.1;HY_=PW+(HY-PW)*BG   # where the partition stands; upstairs floor and ceiling, how much higher; the middle of the sidecar's hatch
_st=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
def plan9(x,y):  # round the hatch everything keeps its size, because the sidecar does
    k=_st((np.hypot(x,y-HY)-1.95)/1.45);return x*(1+(BX-1)*k),HY_+(y-HY)*(1+(BG-1)*k)
def high9(x,y,z):
    a=np.abs(x);wall=UF+(z-UF)*(UC+LIFT9-UF)/(UC-UF);open_=np.where(z<5.10,z,np.where(z<5.50,5.10+(z-5.10)*(.40+LIFT9)/.40,z+LIFT9))
    w=np.where((y<1.75)&(y>-18.2),1-_st((a-5.16)/.34),0.)   # near rails and columns their feet stay as they are; walls are stretched as a whole
    q=np.where(z<=UF,z,np.where(z<UC,wall*(1-w)+open_*w,UC+LIFT9+(z-UC)*BX));top=UC+LIFT9+(17.9-UC)*BX
    return np.where(z>17.9,top+z-17.9,q)
front9=lambda P:(P[:,1].min()+P[:,1].max())/2>PW-(.03 if P[:,2].max()>6.3 and P[:,2].min()<0 else 0)   # the cage's last ribs stand in the partition's plane and belong to the bow
def big9(P,part='lower'):
    x,y,z=P.T
    if part in('hull','props'):return np.stack([x*BX,np.where(y<PW,PW+(y-PW)*BG,PW+(y-PW)*BX),np.where(z<UC,z+LIFT9,np.where(z>17.9,UC+LIFT9+(17.9-UC)*BX+z-17.9,UC+LIFT9+(z-UC)*BX))],1)
    if front9(P):return np.stack([x,y,np.where((z>6.6)&(part=='roof'),6.6+(z-6.6)*1.63,z)],1)   # the bow stays as it is; only its silk roof reaches up to the balloon
    x_,y_=plan9(x,y);return np.stack([x_,y_,high9(x,y,z)],1)
one9=lambda p,part='lower':big9(np.array([p],float),part)[0]
# furniture: what lies wholly inside the box moves as one, by as much as its anchor does (the spot where it touches a wall, or its middle)
BOX=[((2.5,-11.6,.02),(5.42,-9.3,1.9),(3.9,-10.6)),((4.15,-14.15,.02),(5.35,-11.9,1.9),(5.5,-13.05)),((3.1,-18.24,.02),(5.35,-16.75,2.2),(4.3,-18.25)),
     ((4.35,-26.15,.02),(6.45,-25.2,2.4),(5.35,-25.25)),((2.55,-20.65,.02),(3.05,-20.1,1.2),(2.8,-20.38)),((2.55,-23.35,.02),(3.05,-22.85,1.2),(2.8,-23.1)),
     ((-.75,-16.95,18.12),(.45,-15.95,19.4),(-.15,-16.45)),((-1.45,-21.2,18.12),(-.5,-20.3,19.6),(-.95,-20.75))]
for x,y in((-5.0,-7.1),(5.1,-7.15),(-3.66,-17.9),(-2.15,-17.9),(2.2,-17.9)):BOX.append(((x-.62,y-.6,.02),(x+.62,y+.6,2.6),(x,y)))
for x,y in((-5.4,-5.9),(5.4,-5.9),(-5.05,-6.95),(5.05,-6.95)):BOX.append(((x-.62,y-.62,3.9),(x+.62,y+.62,6.0),(x,y)))
for s in(-1,1):BOX.append(((s*3.93-.85,-1.4,4.0),(s*3.93+.85,.35,6.45),(s*3.93,-.53)))   # the two lamps of the map room hang from the ceiling
for i in range(8):y=-(17.5-8.9*(i+.5)/8);BOX.append(((-5.25,y-.56,.02),(-3.5,y+.56,1.9),(-5.5,y)))
BOX+=[((-3.85,-18.75,1.15),(-2.45,-18.45,2.9),(-3.15,-18.55)),((1.20,-24.80,1.05),(1.35,-23.10,2.65),(1.25,-23.95))]   # the frames of the maps in the bath and the bar
DINE=((-5.3,-17.6,.02),(-3.5,-8.3,1.9))
n9=collections.Counter()
def grow(o,part):
    if o.data.users>1:o.data=o.data.copy()
    me=o.data;nv=len(me.vertices)
    if not nv:return
    co=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',co);W=np.array(o.matrix_world);p=co.reshape(-1,3).astype(float)@W[:3,:3].T+W[:3,3];q=big9(p,part) if part in('hull','props') else p.copy()
    if part=='table':q=p.copy()
    elif part not in('hull','props','top') :
        e=np.empty(len(me.edges)*2,np.int32);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);k,lab=_cc(_coo((np.ones(len(e)),(e[:,0],e[:,1])),shape=(nv,nv)),directed=False);od=np.argsort(lab,kind='stable');cut=np.searchsorted(lab[od],np.arange(k+1))
        for i in range(k):
            v=od[cut[i]:cut[i+1]];P=p[v];q[v]=big9(P,part);lo,hi=P.min(0),P.max(0);c=(lo+hi)/2;w=hi-lo
            if front9(P):n9['bow']+=1;continue
            for a,b,at in BOX:
                if (lo>=np.array(a)).all() and (hi<=np.array(b)).all():
                    z=c[2] if b[2]<6.2 or a[2]>10 else UC;m=one9((*at,z));t=m-np.array((*at,z))
                    if a[2]<1 or 3.8<a[2]<3.95:t[2]=0
                    q[v]=P+t;n9['box']+=1;break
            else:
                if (lo>=np.array(DINE[0])).all() and (hi<=np.array(DINE[1])).all():q[v,0]=P[:,0]+one9((-5.5,-13,0))[0]+5.5;n9['dine']+=1
                elif max(w[0],w[1])<.5 and abs(w[0]-w[1])<.04 and not(hi[2]-lo[2]>.3 and w[2]<.02):
                    m=one9(c);q[v,:2]=P[:,:2]+m[:2]-c[:2];n9['round']+=1
                    if part in('deck','terrace','roof') or w[2]<.45 and lo[2]>5.3:q[v,2]=P[:,2]+m[2]-c[2]
                else:n9['stretched']+=1
    I=np.linalg.inv(W);me.vertices.foreach_set('co',(q@I[:3,:3].T+I[:3,3]).astype(np.float32).ravel());me.update()
if BG!=1:
    for k in('upper','lower','lceil'):   # the hanging cloth, its rod, cords and fringe
        for o in list(GRP[k]):
            lo,hi=bb(o)
            if o.type=='MESH' and lo[0]>-2.9 and hi[0]<2.9 and lo[1]>-18.32 and hi[1]<-17.95 and lo[2]>2.3:GRP[k].remove(o);OBJ.remove(o) if o in OBJ else 0;bpy.data.objects.remove(o);n9['cloth']+=1
    for k in('upper','lower','lceil'):   # everything that stands between the map room and the saloon: partition9.py makes that anew
        for o in list(GRP[k]):
            lo,hi=bb(o)
            if o.type=='MESH' and mat0(o)!='alu' and lo[1]>-6.9 and hi[1]<-6.1 and not mat0(o).startswith('leaf'):GRP[k].remove(o);OBJ.remove(o) if o in OBJ else 0;bpy.data.objects.remove(o);n9['partition']+=1
    dg=bpy.context.evaluated_depsgraph_get();ALL9=[(o,k) for k,L in GRP.items() for o in L if o.type=='MESH']
    for o,me in [(o,bpy.data.meshes.new_from_object(o.evaluated_get(dg))) for o,_ in ALL9 if o.modifiers]:o.modifiers.clear();o.data=me
    done9=set()
    for o,k in ALL9:
        if o.name not in done9:done9.add(o.name);grow(o,k)
    for k,(M,L) in list(MOVE.items()):
        for o in L:
            if o.type!='MESH':continue
            if o.modifiers:me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
            if o.name not in done9:done9.add(o.name);grow(o,'door')
        M=Matrix(M);M.translation=Vector(one9(M.translation)) if k!='dside' else Vector(one9(M.translation));MOVE[k]=(M,L)
    for i,(M,L) in enumerate(PROPS):   # the airscrews keep their size
        M=Matrix(M);at=M.translation.copy() if M.translation.length>.01 else sum((o.matrix_world@Vector(c) for o in L for c in o.bound_box),Vector())/(8*len(L));t=Vector(one9(at,'hull'))-at;M.translation+=t;PROPS[i]=(M,L)
        for o in L:o.matrix_world=Matrix.Translation(t)@o.matrix_world
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type!='SUN' and max(abs(c) for c in o.location)<60:o.location=Vector(one9(o.location));o.data.energy*=BG**1.7
    bpy.context.view_layer.update();print('BIGGER',BG,dict(n9),flush=True)
def cam9(c):
    e,t,*r=c;f=lambda p:(*one9(p)[:2],p[2] if p[2]<6.2 else one9(p)[2]);return (f(e),f(t),*r)
# ---- the map in the saloon: a large flat board in a mahogany and gilt frame, in place of the hanging cloth; the page lays the live sheet on it
if BG!=1:
    part('upper');BH9=4.70;BW9=BH9*2280/2115;BZ9=2.74;BY9=one9((0,-18.36,5))[1]+.03   # the wall behind it
    def slab9(x0,x1,z0,z1,d,m):box((x0,BY9,z0),(x1,BY9+d,z1),m) if 0 else reg(new('board9',[(x0,BY9,z0),(x1,BY9,z0),(x1,BY9+d,z0),(x0,BY9+d,z0),(x0,BY9,z1),(x1,BY9,z1),(x1,BY9+d,z1),(x0,BY9+d,z1)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),m,smooth=False)
    a,b,z0,z1=-BW9/2,BW9/2,BZ9,BZ9+BH9;F=.17;slab9(a-.01,b+.01,z0-.01,z1+.01,.05,'mahog')
    for q in((a-F,b+F,z0-F,z0),(a-F,b+F,z1,z1+F),(a-F,a,z0,z1),(b,b+F,z0,z1)):slab9(*q,.12,'mahog')
    for o_,r_,d_ in((.012,.014,.125),(F-.03,.022,.125),(F+.01,.012,.02)):
        p=[(a-o_,BY9+d_,z0-o_),(b+o_,BY9+d_,z0-o_),(b+o_,BY9+d_,z1+o_),(a-o_,BY9+d_,z1+o_)]
        for i in range(4):tube([p[i],p[(i+1)%4]],r_,'gilt',6)
    if os.environ.get('LOOK'):quad([(x,BY9+.056,z) for x,z in((b-.04,z0+.06),(a+.04,z0+.06),(a+.04,z1-.06),(b-.04,z1-.06))],'tap_',[(0,0),(1,0),(1,1),(0,1)])   # a map for the picture's sake
    for s in(-1,1):light((s*1.5,BY9+1.6,7.2),22,(1,.90,.74),.3)
    part(None)
    # the silk over the bow goes up into the balloon all round, so that one never sees under its edge
    from mathutils.bvhtree import BVHTree as _BV;_dg=bpy.context.evaluated_depsgraph_get();_ba=[(o,_BV.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])) for o in GRP['hull'] if o.type=='MESH' and len(o.data.polygons)>200]
    for o in GRP['roof']:
        if o.name.startswith('roof_bow') and 'cornice' not in o.name and 'gilt' not in o.name:
            I=o.matrix_world.inverted();V9=[o.matrix_world@v.co for v in o.data.vertices];z1=max(v.z for v in V9);z0=min(v.z for v in V9)
            for v,p in zip(o.data.vertices,V9):
                h=[q[0].z for _,t in _ba for q in[t.ray_cast(Vector((p.x,p.y,6.2)),Vector((0,0,1)))] if q[0]];t=min(h) if h else None
                if t is None or p.z<z0+.25:continue
                k=min(1,(p.z-z0)/max(.1,z1-z0)*1.35);v.co=I@Vector((p.x,p.y,max(p.z,z0+(t+.25-z0)*k)))
            n9['silk up']=round(max((o.matrix_world@v.co).z for v in o.data.vertices),2)
    exec(compile(open(os.path.join(HERE,'room_port9.py')).read(),'room_port9','exec'))
    if os.path.exists(os.path.join(HERE,'partition9.py')):exec(compile(open(os.path.join(HERE,'partition9.py')).read(),'partition9','exec'))
# floors are lit from the side they face: some of them lay face down, which the light calculation shows as black
n_=0
for o in {o for k in GRP for o in GRP[k] if o.type=='MESH'}:
    if any(m and m.name.split('.')[0] in('plainf','woodf','floor_') for m in o.data.materials) and len(o.data.polygons)<400:
        R9=o.matrix_world.to_3x3();F=[f for f in o.data.polygons if (R9@f.normal).z<-.9]
        if F and not any((R9@f.normal).z>.9 for f in o.data.polygons):
            for f in F:f.flip()
            o.data.update();n_+=len(F)
print('FLOORS TURNED',n_,flush=True)
