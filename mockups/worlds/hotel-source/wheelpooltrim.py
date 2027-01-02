# After wheelpoolbake.py: takes out of ../wheel_pool.json the faces nobody can see (undersides, backs against a wall).
# A face stays if any of its points is seen from any of some 260 eyes in the room, the water, the stair, and outside the window.
#   python3.13 wheelpooltrim.py
import json,base64,bpy,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
F='../wheel_pool.json';m=json.load(open(F));b=bytearray(base64.b64decode(m['bin']));rg=np.random.default_rng(5)
def part(k):
    q=m['parts'][k];return np.frombuffer(bytes(b),np.int16,q['n']*4,q['p']).reshape(-1,4)[:,:3]/1600,np.frombuffer(bytes(b),np.uint16,q['t']*3,q['i']).reshape(-1,3)
P,I=part('room');P2,I2=part('stair');allv=[V(v) for v in np.vstack([P,P2])];bv=BVHTree.FromPolygons(allv,[tuple(map(int,t)) for t in np.vstack([I,I2+len(P)])])
IN=[(x,rg.uniform(-3.3,-1.6),z) for x in np.arange(-6.9,7,1.15) for z in np.arange(-11.2,4.8,1.3)]+[(x,y,z) for x in(-.9,1.75,4.2) for z in(-6,-4,-1.8) for y in(-4.3,-3.4)]+[(-6.5,2.2-.64*i,-4+-.9*i) for i in range(7)]+[(x,y,z) for x in np.arange(-6.9,-3.9,.3) for y in(-3.2,-2.3,-2.0) for z in(-10.8,-10.15,-9.5)]+[(x,y,z) for x in(.2,.9,2.2) for y in(-3.6,-2.6) for z in(-2.5,-.8,.6)]
OUT=[(x,y,z) for x in(-16,-9,-3,.6,4,10,17) for y in(-7,-4,-1,2) for z in(-12.5,-16,-21,-28)]
H,HI=part('hull');DP,DI=part('door')
bh=BVHTree.FromPolygons(allv+[V(v) for v in H],[tuple(map(int,t)) for t in np.vstack([I,I2+len(P),HI+len(P)+len(P2)])]);bd=BVHTree.FromPolygons([V(v) for v in DP],[tuple(map(int,t)) for t in DI]);c=DP.mean(0)
AT=[tuple(c+V((rg.normal(),rg.normal()*.5,rg.normal())).normalized()*r) for r in(.9,1.6,3) for _ in range(40)]
def trim(name,P,I,bv,E):
    E=[V(e) for e in E];keep=[]
    for t in I:
        a=P[t];n=np.cross(a[1]-a[0],a[2]-a[0]);L=np.linalg.norm(n);ok=False
        if L>1e-9:
            for w in((1/3,1/3,1/3),(.9,.05,.05),(.05,.9,.05),(.05,.05,.9),(.48,.48,.04),(.04,.48,.48),(.48,.04,.48)):
                p=V(np.dot(w,a))
                for e in E:
                    d=e-p;D=d.length;d/=D
                    s=1 if d.dot(V(n))>0 else -1
                    h=bv.ray_cast(p+V(n/L)*s*.004,d,D-.01)
                    if h[0] is None:ok=True;break
                if ok:break
        keep.append(ok)
    K=I[np.array(keep)];q=m['parts'][name];print(name,q['t'],'->',len(K));b[q['i']:q['i']+K.size*2]=K.astype(np.uint16).tobytes();q['t']=len(K)
    
trim('room',P,I,bv,IN+OUT);trim('stair',P2,I2,bv,IN+OUT+[(-6.5,1.6,-3),(-8.5,1.7,-6),(-4.5,1.7,-6),(-4.5,1.7,-2),(-8,1.7,-2)]);trim('hull',H,HI,bh,OUT);trim('door',DP,DI,bd,AT)
m['bin']=base64.b64encode(bytes(b)).decode();json.dump(m,open(F,'w'),separators=(',',':'))
