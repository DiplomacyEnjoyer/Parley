# Run by bake.py for a world that says so (CULL=True in lux_build.py): open sheets are turned towards where people are, and faces nobody can ever see are taken out.
# Both save light picture: a sheet baked on its back comes out black, and hidden faces use up room in the picture.
# A face counts as seen if any of a few points on it has a free line to any place where somebody can stand, sit, lean, or look at the ship from far off.
import mathutils,random
from mathutils.bvhtree import BVHTree
random.seed(1)
EYES=[]
def eyes(xs,ys,zs,test=lambda x,y:True):EYES.extend((x,y,z) for x in xs for y in ys for z in zs if test(x,y))
_r=np.arange
eyes(_r(-5.4,5.5,1.8),_r(-6,5.6,1.9),(.5,1.25,1.8),lambda x,y:math.hypot(x/5.9,max(0,y-.4)/5.6)<1 and not(abs(x)<2 and abs(y)<1.9))      # the map room
eyes((-5.7,5.7),_r(-3.8,1.6,.9),(3.2,4.4,5.6));eyes(_r(-6,6.1,1.5),(-6.1,-5,-4.3),(4.5,5.7));eyes((-3.5,-1.2,1.2,3.5),(-6.8,-7.6),(4.5,5.7))            # its stairs and balcony
eyes(_r(-5,5.1,1.65),_r(-17.8,-6.6,1.6),(.5,1.25,1.8));eyes((-5,-4,4,5),_r(-18,-7,1.5),(4.5,5.7));eyes((-4.6,4.6),(-18.4,),(5.6,))               # the saloon
eyes(_r(-5,5.1,1.4),(-19,-20.1,-21.3),(4.5,5.7));eyes((1.3,1.8),(-20.2,),(5.5,));eyes((-4,-3.5,-3),_r(-25,-21.5,.8),(4.5,5.7))                 # the landing, the lift, the corridor
eyes(_r(-2.1,2.2,.85),_r(-24.8,-22,.7),(4.5,5.7));eyes((-.8,0,.8),_r(-25,-18,.9),(.6,1.7))                                                  # the loft, the passage
for s in(-1,1):eyes([s*v for v in(1.5,2.3,3.1,3.9,4.7,5.3)],_r(-24.8,-18.6,.85),(.5,1.2,1.75))                                          # bar and bath
eyes(_r(-5,5.1,1.1),_r(-30.6,-25.3,.85),(.5,1.25,1.8),lambda x,y:math.hypot(x/5.3,max(0,-26.4-y)/4.3)<1);eyes((-3.5,),(-25.4,-26.4),(5.5,4.8));EYES+=[(-3.3,-27.6,4.4),(-2.7,-28.8,3.3),(-1.8,-29.6,2.2)]   # the stern and its stair
eyes(_r(-2.4,2.5,.8),_r(-21.6,-13.5,.9),(18.7,19.8),lambda x,y:(abs(x)/2.6)**2.3+(abs(y+17.6)/4.3)**2.3<1)                                # the terrace
CAR_=[(x,y,z) for z in(-1,-4,-9,-15) for x in(-1,0,1) for y in(-29,-28.1,-27.2)]   # on the way down in the sidecar one sees the ship from below
FAR=[(r*cos(a),-14+r*1.2*sin(a),z) for r,z in((30,-14),(34,4),(32,22),(75,8),(16,-16),(17,34)) for a in np.linspace(0,2*pi,13)[:-1]]+CAR_
if globals().get('BG',1)!=1:EYES[:]=[cam9((e,e))[0] for e in EYES];FAR=[cam9((e,e))[0] for e in FAR]   # the larger ship (lux_big.py)
print('EYES',len(EYES),len(FAR),flush=True)
E_=np.array(EYES,np.float32);F_9=np.array(FAR,np.float32)
def cull(J):
    V=[];F=[];moving_=set(i for i,p in enumerate(PART) if p in MOVE or p.startswith('prop'))
    for k,O in J.items():
        M=O.data;co=np.empty(len(M.vertices)*3);M.vertices.foreach_get('co',co);b0=len(V);V+=[tuple(v) for v in co.reshape(-1,3)];pc=np.empty(len(M.polygons),np.int32);M.attributes['pc'].data.foreach_get('value',pc);ms=[m.name.split('.')[0] for m in M.materials]
        F+=[tuple(b0+i for i in p.vertices) for p in M.polygons if pc[p.index] not in moving_ and ms[p.material_index] not in('pane','g_clear','glass9','iglass','wglass')]
    T=BVHTree.FromPolygons(V,F);ray=T.ray_cast;Vec=Vector
    def sees(q,n,far=True,most=None):  # how many places see this point from this side
        c=0;o=q+n*.006;oa=np.array(o,np.float32);nn=np.array(n,np.float32)
        for S_,R in((E_,17.),(F_9,1e9)) if far else((E_,17.),):
            d=S_-oa;L=np.einsum('ij,ij->i',d,d)**.5;ok=np.nonzero((d@nn>.02*L)&(L<R))[0]
            if len(ok)>70:ok=ok[np.argsort(L[ok])][np.r_[0:40,40:len(ok):max(1,len(ok)//60)]]
            else:ok=ok[np.argsort(L[ok])]
            for i in ok:
                l=float(L[i]);h=ray(o,Vec(d[i].tolist())/l,l-.02)
                if h[0] is None:
                    c+=1
                    if most and c>=most:return c
        return c
    for k,O in J.items():
        b=bmesh.new();b.from_mesh(O.data);b.faces.ensure_lookup_table();pl=b.faces.layers.int['pc'];b.normal_update();seen=set();kill=[];turn=0;ms=[m.name.split('.')[0] for m in O.data.materials];nf=len(b.faces)
        def pts(f,n):
            v=[l.vert.co for l in f.loops];c=f.calc_center_median();out=[c]
            for _ in range(n-1):
                i=random.randrange(len(v));x,y=random.random(),random.random()
                if x+y>1:x,y=1-x,1-y
                out.append(c+(v[i]-c)*x+(v[i-1]-c)*y)
            return out
        for f0 in b.faces:
            if f0.index in seen:continue
            isl=[f0];seen.add(f0.index);opened=False
            for f in isl:
                for e in f.edges:
                    if len(e.link_faces)==1:opened=True
                    for g in e.link_faces:
                        if g.index not in seen:seen.add(g.index);isl.append(g)
            if f0[pl] in moving_ or ms[f0.material_index].startswith(('leaf','bark','barman','ipig','rugg')):continue
            if opened:   # a sheet: which side do people see?
                big=sorted(isl,key=lambda f:-f.calc_area())[:10];a=z_=0
                for f in big:
                    for q in pts(f,3):a+=min(sees(q,f.normal,True,12),12);z_+=min(sees(q,-f.normal,True,12),12)
                if z_>a:
                    bmesh.ops.reverse_faces(b,faces=isl);turn+=1
                    for f in isl:f.normal_update()
                both=min(a,z_)>0
            else:both=False
            for f in isl:
                n=min(80 if f.calc_area()>1.5 else 10,max(3,math.ceil(f.calc_area()/.12)));N=f.normal
                if N.length<.5:kill.append(f);continue
                if not any(sees(q,N,True,1) or both and sees(q,-N,True,1) for q in pts(f,n)):kill.append(f)
        g=sum(len(f.verts)-2 for f in kill);bmesh.ops.delete(b,geom=kill,context='FACES');b.to_mesh(O.data);b.free();say('cull',k,nf,'faces; turned',turn,'sheets; gone',len(kill),'faces',g,'triangles; left',sum(len(p.vertices)-2 for p in O.data.polygons))
