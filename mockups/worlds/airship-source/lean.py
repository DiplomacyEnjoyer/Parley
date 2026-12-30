# Takes out points of thin rods, rings and leaves that nobody can miss: a point goes only if the shape moves by less than TOL and no face tips by more than about 25 degrees.
# Works on what bake.py wrote, before pack.py, so the light need not be computed again (rods carry their light in the points).   python lean.py leonardo [TOL in m]
import heapq,os,shutil,sys,numpy as np
N='/tmp/bld/out/%s.npz'%sys.argv[1];TOL=float(sys.argv[2]) if len(sys.argv)>2 else .006;full=N.replace('.npz','_full.npz')
if 'lean' not in np.load(N).files:shutil.copy2(N,full)   # fresh from bake.py
z=dict(np.load(full));before=after=0;z['lean']=np.zeros(1);HIGH=float(os.environ.get('HIGH',.025))   # overhead and outside nobody comes near: more may go
def lean(p,t,tol):
    F=[list(map(int,f)) for f in t];of=[set() for _ in p]
    for i,f in enumerate(F):[of[a].add(i) for a in f]
    def plane(f):n=np.cross(p[f[1]]-p[f[0]],p[f[2]]-p[f[0]]);l=np.linalg.norm(n);return (n/l,l) if l>1e-12 else (None,0)
    P=[plane(f) for f in F];mem=[[(P[i][0],p[f]) for i in of[f] if P[i][0] is not None] for f in range(len(p))];edge={}
    for f in F:
        for a,b in((0,1),(1,2),(2,0)):e=tuple(sorted((f[a],f[b])));edge[e]=edge.get(e,0)+1
    fixed={a for e,n in edge.items() if n!=2 for a in e};gone=set();stamp=[0]*len(p)
    def best(v):
        if v in fixed or v in gone or not of[v]:return None
        r=None;ring={a for i in of[v] for a in F[i]}-{v}
        for u in ring:
            c=max((abs(np.dot(n,p[u]-q)) for n,q in mem[v]),default=0)
            if c>tol[v] or (r and c>=r[0]):continue
            if len({a for i in of[u] for a in F[i]}&ring)!=3:continue   # keeps the skin whole
            good=True
            for i in of[v]:
                if u in F[i]:continue
                n,l=plane([u if a==v else a for a in F[i]])
                if n is None or P[i][0] is None or np.dot(n,P[i][0])<.9:good=False;break
            if good:r=(c,u)
        return r
    H=[]
    def push(v):
        b=best(v)
        if b:heapq.heappush(H,(b[0],v,b[1],stamp[v]))
    for v in range(len(p)):push(v)
    while H:
        c,v,u,s=heapq.heappop(H)
        if s!=stamp[v] or v in gone:continue
        near={a for i in of[v] for a in F[i]}
        for i in list(of[v]):
            if u in F[i]:
                for a in F[i]:of[a].discard(i)
                F[i]=None
            else:F[i]=[u if a==v else a for a in F[i]];of[u].add(i);P[i]=plane(F[i])
        of[v]=set();gone.add(v);mem[u]+=mem[v]
        for a in near-{v}:stamp[a]+=1;push(a)
    return np.array([f for f in F if f],int).reshape(-1,3)
for k in [k for k in z if k[0]=='i' and k.endswith('|rod')]:
    v=z['v'+k[1:]];t=z[k].reshape(-1,3);u,first,inv=np.unique(np.concatenate([v[:,:3].round(5),v[:,3:6].round(1)],1),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();w=inv[t]
    w=w[(w[:,0]!=w[:,1])&(w[:,1]!=w[:,2])&(w[:,2]!=w[:,0])];q=u[:,:3].astype(float);far=(q[:,2]>4.6)|k.startswith(('i|hull','i|prop'));f=lean(q,w,np.where(far,HIGH,TOL));f=first[f];use,g=np.unique(f,return_inverse=True)
    before+=len(t);after+=len(f);z['v'+k[1:]]=v[use];z[k]=g.reshape(-1).astype(z[k].dtype)
    if len(t)>900:print(k,len(t),len(f))
np.savez(N,**z);print('rods',before,'to',after,'triangles')
