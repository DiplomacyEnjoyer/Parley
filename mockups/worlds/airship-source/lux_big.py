# The larger ship (the owner, 2027-01-02: "maybe we can just make the airship bigger"): BIG=1.25 stretches the building in plan, lifts the upper ceiling by 60 cm and lets the balloon grow with it.
# Furniture, columns, lamps and the war table keep their size and only move along; rails keep their height. BIG=1 leaves everything as it was. Run by lux_build.py on the finished shapes.
# The same mapping, for the page: mockups/worlds/liner_size.js. Whoever changes one changes the other.
import numpy as np
from scipy.sparse import coo_matrix as _coo
from scipy.sparse.csgraph import connected_components as _cc
BG=float(os.environ.get('BIG','1.25'));UF,UC,LIFT9=3.97,6.37,.60;HY=-28.1   # upstairs floor and ceiling, how much higher; the middle of the sidecar's hatch
_st=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
def plan9(x,y):  # round the hatch everything keeps its size, because the sidecar does
    r=np.hypot(x,y-HY);s=1+(BG-1)*_st((r-1.95)/1.45);return x*s,BG*HY+(y-HY)*s
def high9(x,y,z):
    a=np.abs(x);wall=UF+(z-UF)*(UC+LIFT9-UF)/(UC-UF);open_=np.where(z<5.10,z,np.where(z<5.50,5.10+(z-5.10)*(.40+LIFT9)/.40,z+LIFT9))
    w=np.where((y<1.75)&(y>-18.2),1-_st((a-5.16)/.34),0.)*np.where((y<-6.25)&(y>-6.60),0.,1.)   # near rails and columns their feet stay as they are; walls are stretched as a whole
    q=np.where(z<=UF,z,np.where(z<UC,wall*(1-w)+open_*w,UC+LIFT9+(z-UC)*BG));top=UC+LIFT9+(17.9-UC)*BG
    return np.where(z>17.9,top+z-17.9,q)
def big9(P):
    x,y=plan9(P[:,0],P[:,1]);return np.stack([x,y,high9(P[:,0],P[:,1],P[:,2])],1)
one9=lambda p:big9(np.array([p],float))[0]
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
    co=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',co);W=np.array(o.matrix_world);p=co.reshape(-1,3).astype(float)@W[:3,:3].T+W[:3,3];q=big9(p)
    if part=='table':q=p.copy()
    elif part not in('hull','props','top') :
        e=np.empty(len(me.edges)*2,np.int32);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);k,lab=_cc(_coo((np.ones(len(e)),(e[:,0],e[:,1])),shape=(nv,nv)),directed=False);od=np.argsort(lab,kind='stable');cut=np.searchsorted(lab[od],np.arange(k+1))
        for i in range(k):
            v=od[cut[i]:cut[i+1]];P=p[v];lo,hi=P.min(0),P.max(0);c=(lo+hi)/2;w=hi-lo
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
    dg=bpy.context.evaluated_depsgraph_get();ALL9=[(o,k) for k,L in GRP.items() for o in L if o.type=='MESH']
    for o,me in [(o,bpy.data.meshes.new_from_object(o.evaluated_get(dg))) for o,_ in ALL9 if o.modifiers]:o.modifiers.clear();o.data=me
    done9=set()
    for o,k in ALL9:
        if o.name not in done9:done9.add(o.name);grow(o,k)
    for k,(M,L) in list(MOVE.items()):
        for o in L:
            if o.type!='MESH':continue
            if o.modifiers:me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
            if o.name not in done9:done9.add(o.name);grow(o,'hull')
        M=Matrix(M);M.translation=Vector(one9(M.translation)) if k!='dside' else Vector(one9(M.translation));MOVE[k]=(M,L)
    for i,(M,L) in enumerate(PROPS):   # the airscrews keep their size
        M=Matrix(M);at=M.translation.copy() if M.translation.length>.01 else sum((o.matrix_world@Vector(c) for o in L for c in o.bound_box),Vector())/(8*len(L));t=Vector(one9(at))-at;M.translation+=t;PROPS[i]=(M,L)
        for o in L:o.matrix_world=Matrix.Translation(t)@o.matrix_world
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type!='SUN' and max(abs(c) for c in o.location)<60:o.location=Vector(one9(o.location));o.data.energy*=BG**1.7
    bpy.context.view_layer.update();print('BIGGER',BG,dict(n9),flush=True)
def cam9(c):
    e,t,*r=c;f=lambda p:(*one9(p)[:2],p[2] if p[2]<6.2 else one9(p)[2]);return (f(e),f(t),*r)
# ---- the map in the saloon: a large flat board in a mahogany and gilt frame, in place of the hanging cloth; the page lays the live sheet on it
if BG!=1:
    part('upper');BH9=4.70;BW9=BH9*2280/2115;BZ9=2.74;BY9=BG*-18.35+.03   # the wall behind it
    def slab9(x0,x1,z0,z1,d,m):box((x0,BY9,z0),(x1,BY9+d,z1),m) if 0 else reg(new('board9',[(x0,BY9,z0),(x1,BY9,z0),(x1,BY9+d,z0),(x0,BY9+d,z0),(x0,BY9,z1),(x1,BY9,z1),(x1,BY9+d,z1),(x0,BY9+d,z1)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),m,smooth=False)
    a,b,z0,z1=-BW9/2,BW9/2,BZ9,BZ9+BH9;F=.17;slab9(a-.01,b+.01,z0-.01,z1+.01,.05,'mahog')
    for q in((a-F,b+F,z0-F,z0),(a-F,b+F,z1,z1+F),(a-F,a,z0,z1),(b,b+F,z0,z1)):slab9(*q,.12,'mahog')
    for o_,r_,d_ in((.012,.014,.125),(F-.03,.022,.125),(F+.01,.012,.02)):
        p=[(a-o_,BY9+d_,z0-o_),(b+o_,BY9+d_,z0-o_),(b+o_,BY9+d_,z1+o_),(a-o_,BY9+d_,z1+o_)]
        for i in range(4):tube([p[i],p[(i+1)%4]],r_,'gilt',6)
    for s in(-1,1):light((s*1.5,BY9+1.6,7.2),22,(1,.90,.74),.3)
    part(None)
