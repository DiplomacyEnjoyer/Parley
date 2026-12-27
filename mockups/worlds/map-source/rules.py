# Renaissance Italy, laid out so that two spaces touch on the picture exactly when a piece may move between them.
# Starts from our own outline (italy.py, ids.py: modern districts gathered round their historic towns), enlarges the crowded north,
# then nudges the borders until the list of neighbours is right. The list itself is only read, never copied into the repository.
# python rules.py [seed]  -> italy_rules.npy, italy_rules.json
import re,json,sys,numpy as np,numba as nb,importlib
from scipy import ndimage as nd
from PIL import Image
sys.path.insert(0,'/tmp/geo');C=importlib.import_module('italy');A=np.load('/tmp/geo/italy_ids.npy');codes=list(json.load(open('/tmp/geo/italy_ids.json'))['codes'])
SEAS=list(C.SEA)+['lag'];codes+=['for','pon','lag','elb'];IX={c:i+1 for i,c in enumerate(codes)};n=len(codes)+1;DEAD=0
sea=np.zeros(256,bool);sea[[IX[c] for c in SEAS]]=True
# the rules' list of neighbours
want=set();al={'las':'low','is':'ion','wme':'wms'}
for l in open('/home/user/Parley/third_party/njudge/map.machiavelli'):
    m=re.match(r'^([a-z]{3})-(mv|xc|nc|sc|cc|xv): (.*)',l)
    if m and m[1]!='xxx':
        for z in m[3].split():
            q=frozenset((al.get(m[1],m[1]),al.get(z.split('/')[0],z.split('/')[0])))
            if len(q)==2:want.add(q)
bad=[w for w in want if not w<=set(codes)];assert not bad,bad
want.discard(frozenset(('pio','wts')));want|={frozenset(('elb','wts')),frozenset(('elb','ets'))}  # Piombino reaches the western sea through its island, Elba, which leaves Pisa its own stretch of the eastern one
# enlarge the north: a smooth stretch along each axis, which also gives the picture the shape of the table
W_,H_=384,352;x0,x1,y0,y1=C.BOX
def laea(lon,lat):  # the map projection of ids.py, close enough for placing towns
    f,l,f0,l0=[np.radians(q) for q in(lat,lon,*C.CENTER)];k=6371*np.sqrt(2/(1+np.sin(f0)*np.sin(f)+np.cos(f0)*np.cos(f)*np.cos(l-l0)));return k*np.cos(f)*np.sin(l-l0),k*(np.cos(f0)*np.sin(f)-np.sin(f0)*np.cos(f)*np.cos(l-l0))
def axis(a,b,c,w,k,m):
    t=np.linspace(a,b,4000);d=1+k*np.exp(-((t-c)/w)**2);s=np.concatenate([[0],np.cumsum((d[1:]+d[:-1])/2)]);s/=s[-1];return np.interp((np.arange(m)+.5)/m,s,t),lambda q:np.interp(q,t,s)*m
xs,fx=axis(x0,x1,-90.,250.,1.25,W_);ys,fy=axis(-y1,-y0,-215.,205.,1.35,H_)
def at(lon,lat):x,y=laea(lon,lat);return float(fx(x)),float(fy(-y))
h,w=A.shape;L=A[np.clip(((ys+y1)/(y1-y0)*h).astype(int),0,h-1)][:,np.clip(((xs-x0)/(x1-x0)*w).astype(int),0,w-1)].astype(np.int32);L[L==255]=DEAD
yy,xx=np.mgrid[:H_,:W_]
def disc(c,lon,lat,r,only=None):
    X,Y=at(lon,lat);k=(xx-X)**2+(yy-Y)**2<r*r
    if only is not None:k&=np.isin(L,[IX[o] for o in only])
    L[k]=IX[c]
def near(a,pts):  # take the part of a that lies nearest to certain towns and give it away
    k=np.isin(L,[IX[c] for c in {p[0] for p in pts}|{a}]);best=np.full(L.shape,1e9)
    for c,lon,lat in pts:
        X,Y=at(lon,lat);d=(xx-X)**2+(yy-Y)**2;q=k&(d<best);L[q]=IX[c];best[q]=d[q]
near('sal',[('sal',15.6,40.5),('sal',16.0,39.9),('otr',16.4,38.8),('otr',16.7,39.4),('otr',17.0,40.4),('otr',18,40.3),('otr',16.1,38.2)])
disc('for',9.85,44.62,9);disc('pon',10.0,44.32,8);disc('elb',9.95,42.55,8);disc('lag',12.62,45.32,11,['uas','ven','fri','tre','pad']);disc('ven',12.60,45.32,5.5)
for c in codes:  # one piece each
    lab,k=nd.label(L==IX[c])
    if k>1:sz=nd.sum(L==IX[c],lab,range(1,k+1));L[(L==IX[c])&(lab!=1+int(np.argmax(sz)))]=-1
if (L==-1).any():i=nd.distance_transform_edt((L==-1)|~sea[np.maximum(L,0)],return_distances=False,return_indices=True);j=nd.distance_transform_edt((L==-1)|sea[np.maximum(L,0)],return_distances=False,return_indices=True);di=nd.distance_transform_edt((L==-1)|~sea[np.maximum(L,0)]);dj=nd.distance_transform_edt((L==-1)|sea[np.maximum(L,0)]);L=np.where(L==-1,np.where(di<dj*1.5,L[tuple(i)],L[tuple(j)]),L)
disc('cro',18.2,45.0,5,['bos','sla','cro']);disc('cro',17.2,45.12,5,['bos','sla','cro']);disc('cro',16.4,45.3,5,['bos','sla','cro']);disc('cro',19.0,45.0,6,['bos','sla','cro'])
disc('pro',4.75,43.55,5,['avi','mar','pro','wgl']);disc('pro',5.3,43.8,6,['avi','mar','pro']);disc('pat',12.3,41.85,6,['rme','pat','ets']);disc('tiv',12.65,41.55,6,['rme','tiv','ets'])
k=(L==DEAD)&(yy<H_*.3)&(xx<W_*.2);lab,m=nd.label(k)
for q in range(1,m+1):
    if not((lab==q)[0].any() or (lab==q)[:,0].any()):L[lab==q]=IX['avi']  # the high Alps go to Avignon
O=L.copy()
WT=np.zeros((n,n),np.int8)
for q in want:a,b=[IX[c] for c in q];WT[a,b]=WT[b,a]=1
OFF=np.array([(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)])
@nb.njit
def contacts(L,n):
    N=np.zeros((n,n),np.int32);H,W=L.shape
    for i in range(H):
        for j in range(W):
            for u,v in((0,1),(1,0),(1,1),(1,-1)):
                y,x=i+u,j+v
                if y<H and 0<=x<W and L[y,x]!=L[i,j]:N[L[i,j],L[y,x]]+=1;N[L[y,x],L[i,j]]+=1
    return N
@nb.njit
def pen(a,b,c,WT,M,lam):
    if a==0 or b==0 or a==b:return 0.
    return lam*max(0,M-c)/2. if WT[a,b] else lam*min(c,40)*1.
@nb.njit
def simple(L,i,j,a,b,OFF):  # changing this cell from a to b tears nothing apart: its a-neighbours stay linked, and its b-neighbours form one group
    H,W=L.shape;q=np.zeros(8,np.int64)
    for k in range(8):y,x=i+OFF[k,0],j+OFF[k,1];q[k]=L[y,x] if 0<=y<H and 0<=x<W else -1
    for t in(a,b):
        if t==0:continue
        r=0;m=0
        for k in range(0,8,2):
            if q[k]==t:
                m+=1
                if not(q[(k+1)%8]==t and q[(k+2)%8]==t):r+=1
        if m==0:return False
        if r>1 :
            return False
    return True
@nb.njit
def anneal(L,O,Oc,N,WT,sea,area,amin,aw,OFF,steps,T0,T1,lam,M,seed):
    np.random.seed(seed);H,W=L.shape;ca=np.zeros(9,np.int64)
    for s in range(steps):
        T=T0*(T1/T0)**(s/steps);i=np.random.randint(H);j=np.random.randint(W);a=L[i,j];k=np.random.randint(4)*2;y,x=i+OFF[k,0],j+OFF[k,1]
        if not(0<=y<H and 0<=x<W):continue
        b=L[y,x]
        if a==b:continue
        if not simple(L,i,j,a,b,OFF):continue
        dE=0.;o=O[i,j]
        for q,sg in((a,-1),(b,1)):
            if q!=o:dE+=sg*(1.6+.25*Oc[i,j] if sea[q]!=sea[o] else .10)
        for q,sg in((a,-1),(b,1)):
            if q>0:c0=area[q];c1=c0+sg;dE+=aw[q]*(max(0,amin[q]-c1)-max(0,amin[q]-c0))
        # border length and who touches whom
        m=0
        for k in range(8):
            y,x=i+OFF[k,0],j+OFF[k,1]
            if 0<=y<H and 0<=x<W:
                c=L[y,x];dE+=((c!=b)*1.-(c!=a)*1.)*(.55 if k%2==0 else .39)
                f=False
                for z in range(m):
                    if ca[z]==c:f=True
                if not f:ca[m]=c;m+=1
        for z in range(m):
            c=ca[z];cnt=0
            for k in range(8):
                y,x=i+OFF[k,0],j+OFF[k,1]
                if 0<=y<H and 0<=x<W and L[y,x]==c:cnt+=1
            if c!=a and c!=b:
                dE+=pen(a,c,N[a,c]-cnt,WT,M,lam)-pen(a,c,N[a,c],WT,M,lam)+pen(b,c,N[b,c]+cnt,WT,M,lam)-pen(b,c,N[b,c],WT,M,lam)
            elif c==b:nab=cnt
        na=0
        for k in range(8):
            y,x=i+OFF[k,0],j+OFF[k,1]
            if 0<=y<H and 0<=x<W and L[y,x]==a:na+=1
        dE+=pen(a,b,N[a,b]-nab+na,WT,M,lam)-pen(a,b,N[a,b],WT,M,lam)
        if dE<=0 or np.random.random()<np.exp(-dE/T):
            L[i,j]=b;area[a]-=1;area[b]+=1
            for k in range(8):
                y,x=i+OFF[k,0],j+OFF[k,1]
                if 0<=y<H and 0<=x<W:
                    c=L[y,x]
                    if c!=a:N[a,c]-=1;N[c,a]-=1
                    if c!=b:N[b,c]+=1;N[c,b]+=1
MC=16
def state(L):
    N=contacts(L,n);mi=[];ex=[]
    for a in range(1,n):
        for b in range(a+1,n):
            if WT[a,b] and N[a,b]<(5 if MC<10 else 9):mi.append((a,b))
            if not WT[a,b] and N[a,b]>0:ex.append((a,b))
    return N,mi,ex
nm=lambda l:' '.join(codes[a-1]+'-'+codes[b-1] for a,b in l)
import heapq
def carve(L,a,b,rng):  # push a narrow arm of a through to b, avoiding what matters to others
    H,W=L.shape;S=sea[L];cl=sea[a] and sea[b];cost=np.where(S==(sea[a] and sea[b]),1.,5.) if (sea[a]==sea[b]) else np.ones(L.shape)*1.6
    ar=np.bincount(L.ravel(),minlength=n);cost=cost*(1+rng.random(L.shape)*.6)*np.where(ar[L]<500,1.8,1.);cost[L==DEAD]=.7
    d=np.full(L.shape,1e9);pr=np.full(L.shape,-1,int);pq=[]
    for i,j in zip(*np.where(L==a)):d[i,j]=0;heapq.heappush(pq,(0.,int(i),int(j)))
    while pq:
        e,i,j=heapq.heappop(pq)
        if e>d[i,j]:continue
        if L[i,j]==b:break
        for u,v in((0,1),(1,0),(0,-1),(-1,0)):
            y,x=i+u,j+v
            if 0<=y<H and 0<=x<W and e+cost[y,x]<d[y,x]:d[y,x]=e+cost[y,x];pr[y,x]=i*W+j;heapq.heappush(pq,(d[y,x],y,x))
    p=[];t=pr[i,j]
    while t>=0 and L[t//W,t%W]!=a:p.append((t//W,t%W));t=pr[t//W,t%W]
    h=len(p)//2;keep=L.copy();ar0=np.bincount(L.ravel(),minlength=n)
    for q,(i,j) in enumerate(p):
        c=b if q<h else a
        for u in(-1,0,1):
            for v in(-1,0,1):
                if 0<=i+u<H and 0<=j+v<W and L[i+u,j+v] not in(a,b):L[i+u,j+v]=c
    for c in range(1,n):
        lab,k=nd.label(L==c)
        if k>1:
            sz=nd.sum(L==c,lab,range(1,k+1));g=(L==c)&(lab!=1+int(np.argmax(sz)));o=nd.distance_transform_edt(g|(L==DEAD),return_distances=False,return_indices=True);L[g]=L[tuple(o)][g]
    if (np.bincount(L.ravel(),minlength=n)[1:]<.5*ar0[1:]).any():L[:]=keep
    return len(p)
def part(L,a,b,rng):  # two spaces that must not touch: slip a neighbour that may touch both in between them
    A_=nd.binary_dilation(L==a,np.ones((3,3)));B_=nd.binary_dilation(L==b,np.ones((3,3)));seam=nd.binary_dilation(A_&B_,np.ones((3,3)),iterations=1)&((L==a)|(L==b));ring=nd.binary_dilation(seam,np.ones((3,3)),iterations=2);cs=[c for c in range(1,n) if c not in(a,b) and WT[a,c] and WT[b,c] and (ring&(L==c)).any()]
    keep=L.copy();ar0=np.bincount(L.ravel(),minlength=n)
    if cs:
        c=cs[rng.integers(len(cs))]
        if len(cs)>1 and 'rme' in(codes[a-1],codes[b-1]):  # Rome lies inland: its two neighbours meet on the coast
            y,x=np.where(seam);q=[np.hypot(y[:,None]-np.where(L==c)[0][None],x[:,None]-np.where(L==c)[1][None]).min(1) for c in cs];L[y,x]=np.array(cs)[np.argmin(q,0)]
        else:L[seam]=c
    ar=np.bincount(L.ravel(),minlength=n)
    if (ar[1:]<.6*ar0[1:]).any():L[:]=keep  # never swallow a small one
if __name__=='__main__':
    ar=np.bincount(L.ravel(),minlength=n);print('small at start',[(codes[i-1],int(ar[i])) for i in range(1,n) if ar[i]<150])
    seed=int(sys.argv[1]) if len(sys.argv)>1 else 1;rng=np.random.default_rng(seed)
    coast=np.where(sea[O],nd.distance_transform_edt(sea[O]),nd.distance_transform_edt(~sea[O]));Oc=np.minimum(coast,12.).astype(np.float64)
    amin=np.where(sea[:n],900.,620.);amin[IX['lag']]=1750;amin[IX['ven']]=1;amin[IX['elb']]=230;amin[IX['nap']]=600;amin[IX['mar']]=560;amin[IX['pon']]=560;aw=np.full(n,.21);aw[[IX[c] for c in('pon','lag','nap','cre','for','pia','cap','ber','rag','luc','pst')]]=.55
    MC=16  # how many cells wide a shared border should at least be, so that a player can see it
    best=None;_,mi,ex=state(L);print('start',len(want),'missing',len(mi),'extra',len(ex))
    for rnd in range(40):
        T0=2.2 if rnd<30 else 1.2;N=contacts(L,n);area=np.bincount(L.ravel(),minlength=n).astype(np.int64)
        anneal(L,O,Oc,N,WT,sea,area,amin,aw,OFF,16_000_000,T0,.25,min(6.,1.5+rnd*.3),MC,seed*100+rnd)
        _,mi,ex=state(L);sc=len(mi)+len(ex)
        if rnd%3==0 or sc<3:print(rnd,'missing',len(mi),nm(mi)[:240],'| extra',len(ex),nm(ex)[:240],flush=True)
        if best is None or sc<best[0]:best=(sc,L.copy(),mi,ex)
        if sc==0:break
        rng.shuffle(mi)
        for a,b in mi[:max(1,len(mi)//2+1)]:carve(L,a,b,rng)
        if rnd>1:
            v=IX['ven']
            if any(v in q for q in ex):g=nd.binary_dilation(L==v,np.ones((3,3)),iterations=2)&(L!=v);L[g]=IX['lag']  # the lagoon closes round Venice
            for a,b in ex:
                if v in(a,b):continue
                if rng.random()<.7:part(L,a,b,rng)
    sc,L,mi,ex=best;v=(L==IX['lag'])|(L==IX['ven']);k=nd.distance_transform_edt(np.pad(v,1))[1:-1,1:-1];y,x=np.unravel_index(k.argmax(),k.shape);L[v]=IX['lag'];L[(yy-y-k.max()*.06)**2+(xx-x+k.max()*.08)**2<(k.max()*.62)**2]=IX['ven'];_,mi,ex=state(L);sc=len(mi)+len(ex);print('best',sc,'missing',nm(mi),'extra',nm(ex))
    np.save(f'/tmp/geo/italy_rules_{seed}.npy',L);ar=np.bincount(L.ravel(),minlength=n);print(sorted((int(ar[i]),codes[i-1]) for i in range(1,n))[:14]);json.dump(dict(codes=codes,seas=SEAS),open('/tmp/geo/italy_rules.json','w'))
    pal=np.random.default_rng(4).integers(70,240,(n,3)).astype('u1');pal[0]=40
    for c in SEAS:pal[IX[c]]=(20,pal[IX[c]][1]//2+30,190)
    im=Image.fromarray(pal[L]).resize((W_*3,H_*3),0);from PIL import ImageDraw;d=ImageDraw.Draw(im)
    for c in codes:
        y,x=np.where(L==IX[c]);
        if len(y):k=nd.distance_transform_edt(L==IX[c]);y,x=np.unravel_index(k.argmax(),k.shape);d.text((x*3-8,y*3-5),c,fill=(0,0,0) if c not in SEAS else (255,255,255))
    im.save(f'/tmp/geo/italy_rules_{seed}.png')
