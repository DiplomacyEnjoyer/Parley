import sys,importlib,numpy as np,shapefile,json,re,heapq
from PIL import Image,ImageDraw
from pyproj import Transformer
from shapely.geometry import shape
from scipy import ndimage as nd
C=importlib.import_module(sys.argv[1]); N=int(sys.argv[2]) if len(sys.argv)>2 else 2048
T=Transformer.from_crs(4326,f"+proj=laea +lat_0={C.CENTER[0]} +lon_0={C.CENTER[1]} +units=km +ellps=WGS84",always_xy=True)
x0,x1,y0,y1=C.BOX; W=N; H=int(round(N*(y1-y0)/(x1-x0)/4))*4; k=W/(x1-x0)
def px(lon,lat):
    x,y=T.transform(lon,lat); return (np.asarray(x)-x0)*k,(y1-np.asarray(y))*k
def dens(r):
    r=np.asarray(r,float)
    if len(r)<2:return r
    out=[r[:1]]
    d=np.hypot(*(r[1:]-r[:-1]).T)
    for a,b,q in zip(r[:-1],r[1:],d):
        n=max(1,int(q/0.5)); out.append(a+(b-a)*np.linspace(0,1,n+1)[1:,None])
    return np.vstack(out)
def polys(sh):
    g=shape(sh); return list(g.geoms) if g.geom_type=='MultiPolygon' else [g]
codes=[c for c in C.FULL]; idx={c:i+1 for i,c in enumerate(codes)}
NONE=255
idm=Image.new('L',(W,H),0); D=ImageDraw.Draw(idm)
c2g={c:g for g,(cs,_) in C.G.items() for c in cs}
r=shapefile.Reader('ne_10m_admin_1_states_provinces/ne_10m_admin_1_states_provinces',encoding='utf8')
for sr in r.iterShapeRecords():
    a3=sr.record['adm0_a3']; g=c2g.get(a3)
    bb=sr.shape.bbox
    if bb[2]<-62 or bb[0]>82 or bb[1]<18 : continue
    for p in polys(sr.shape.__geo_interface__):
        c=p.representative_point(); v=NONE
        if g:
            cx,cy=T.transform(c.x,c.y); best=1e9
            for pr,ss in C.G[g][1].items():
                for s in ss:
                    q=T.transform(*s); d=(q[0]-cx)**2+(q[1]-cy)**2
                    if d<best*1.0: best=d;v=NONE if pr=='_' else idx[pr]
        e=dens(p.exterior.coords); X,Y=px(e[:,0],e[:,1])
        if not np.isfinite(X).all() or X.max()<-50 or X.min()>W+50 or Y.max()<-50 or Y.min()>H+50: continue
        D.polygon(list(zip(X.tolist(),Y.tolist())),fill=int(v))
A=np.array(idm)
# close pinholes between districts
land=A>0
# geodesic sea split
import scipy.sparse as sp, scipy.sparse.csgraph as cg
f=4; sm=~land; h,w=H//f,W//f
s=sm[:h*f,:w*f].reshape(h,f,w,f).mean((1,3))>0.3
lab=np.zeros((h,w),int);dist=np.full((h,w),1e9);pq=[]
for c,ss in C.SEA.items():
    for lo,la in ss:
        X,Y=px(lo,la);i,j=int(np.clip(Y/f,0,h-1)),int(np.clip(X/f,0,w-1))
        if not s[i,j]:
            d,(ii,jj)=nd.distance_transform_edt(~s,return_indices=True);
            if d[i,j]>6 and 0<X<W and 0<Y<H: print('seed on land',c,lo,la)
            i,j=ii[i,j],jj[i,j]
        dist[i,j]=0;lab[i,j]=idx[c];heapq.heappush(pq,(0,i,j))
nb=[(a,b,np.hypot(a,b)) for a in(-2,-1,0,1,2) for b in(-2,-1,0,1,2) if (a or b) and np.gcd(a,b)==1]
while pq:
    d,i,j=heapq.heappop(pq)
    if d>dist[i,j]:continue
    for a,b,q in nb:
        u,v=i+a,j+b
        if 0<=u<h and 0<=v<w and s[u,v] and d+q<dist[u,v]-1e-9 and s[i+a//2,j+b//2]:
            dist[u,v]=d+q;lab[u,v]=lab[i,j];heapq.heappush(pq,(d+q,u,v))
# smooth & upsample labels
best=None;L=np.zeros((H,W),'u1');bv=np.zeros((H,W),'f4')
fill=lab.copy();ii=nd.distance_transform_edt(lab==0,return_distances=False,return_indices=True);fill=lab[tuple(ii)]
yy=(np.arange(H)+.5)/f-.5;xx=(np.arange(W)+.5)/f-.5
for c in C.SEA:
    m=nd.gaussian_filter((fill==idx[c]).astype('f4'),2.2)
    M=nd.map_coordinates(nd.map_coordinates(m,[np.clip(yy,0,h-1)[:,None]*np.ones((1,w)),np.ones((H,1))*np.arange(w)[None]],order=1),[np.arange(H)[:,None]*np.ones((1,W)),np.clip(xx,0,w-1)[None]*np.ones((H,1))],order=1)
    q=M>bv;L[q]=idx[c];bv[q]=M[q]
A[~land]=L[~land]
np.save(C.NAME+'_ids.npy',A); json.dump(dict(codes=codes,W=W,H=H),open(C.NAME+'_ids.json','w'))
rng=np.random.RandomState(4);pal=rng.randint(60,240,(256,3)).astype('u1');pal[255]=(40,40,40)
for c in C.SEA:pal[idx[c]]=(rng.randint(10,70),rng.randint(60,130),rng.randint(130,220))
Image.fromarray(pal[A]).resize((W//2,H//2)).save(C.NAME+'_ids.png')
adj={}
for a,b in((A[1:],A[:-1]),(A[:,1:],A[:,:-1])):
    m=a!=b; ab=np.stack([a[m],b[m]],1);ab.sort(1);u,n=np.unique(ab,axis=0,return_counts=True)
    for (p,q),c in zip(u,n): adj[(p,q)]=adj.get((p,q),0)+int(c)
have={frozenset((codes[p-1],codes[q-1])) for (p,q),c in adj.items() if q<=len(codes) and p>0 and c>=(3 if N>1500 else 2)}
print('missing provs',[c for i,c in enumerate(codes) if not (A==i+1).any()])
if hasattr(C,'want') or C.NAME=='europe':
    want=set()
    for l in open('../../../third_party/maps/dpjudge/standard.map'):
        m=re.match(r'^(WATER|COAST|LAND)\s+(\S+)\s+ABUTS\s+(.*)',l)
        if m:
            for z in m[3].split(): want.add(frozenset((m[2][:3].lower(),z[:3].lower())))
    want={w for w in want if 'swi' not in w and len(w)==2}
    print('MISSING',sorted('-'.join(sorted(x)) for x in want-have));print('EXTRA',sorted('-'.join(sorted(x)) for x in have-want))
