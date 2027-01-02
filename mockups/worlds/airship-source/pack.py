# Smooths the baked light and packs the ship for the page: <ship>_model.json (shapes, with the binary part as text) and three light pictures.
# LD_LIBRARY_PATH=<site-packages>/oidn/lib.linux.x64 python pack.py  [airship|leonardo] [site folder]
import base64,ctypes,glob,json,os,sys,numpy as np,oidn
from PIL import Image,ImageDraw
from scipy import ndimage as nd
O=os.environ.get('OUT9','/tmp/bld/out/');NAME=sys.argv[1] if len(sys.argv)>1 else 'airship';RAW='' if NAME=='airship' else NAME+'_';SITE=sys.argv[2] if len(sys.argv)>2 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
lib=ctypes.CDLL(glob.glob(os.path.dirname(oidn.__file__)+'/lib.linux.x64/libOpenImageDenoise*')[0]);lib.oidnSetFilter1b.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool]
def smooth(a):
    a=np.ascontiguousarray(a.astype(np.float32));r=np.zeros_like(a);d=oidn.NewDevice();oidn.CommitDevice(d);f=oidn.NewFilter(d,'RT');oidn.SetSharedFilterImage(f,'color',a,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);oidn.SetSharedFilterImage(f,'output',r,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);lib.oidnSetFilter1b(f,b'hdr',True);oidn.CommitFilter(f);oidn.ExecuteFilter(f);return r
code=lambda a:np.sqrt(np.clip(a,0,8)/8)
def calm(n,a):  # the curved lining of the engine car comes out speckled: take the middle value of its neighbourhood
    if RAW:return a
    z=np.load(O+'ship.npz');k='lower|cream3|'+n[3:]
    if RAW or 'v|'+k not in z.files:return a
    v=z['v|'+k];t=z['i|'+k].reshape(-1,3);t=t[v[t][:,:,0].mean(1)<-8];N=a.shape[0];m=Image.new('L',(N,N));d=ImageDraw.Draw(m)
    for q in v[t][:,:,6:8]:d.polygon([(float(u)*N,(1-float(w))*N) for u,w in q],fill=255)
    m=np.asarray(m)>0;y,x=np.nonzero(m);y0,y1,x0,x1=max(0,y.min()-20),y.max()+20,max(0,x.min()-20),x.max()+20;b=a[y0:y1,x0:x1];w=nd.binary_dilation(m[y0:y1,x0:x1],iterations=3);near=nd.distance_transform_edt(~m[y0:y1,x0:x1],return_distances=False,return_indices=True)
    c=np.stack([nd.uniform_filter(nd.median_filter(b[...,i][tuple(near)],19),7) for i in range(3)],-1);a=a.copy();a[y0:y1,x0:x1][w]=c[w];print('calmed',int(m.sum()),'points');return a
def islands(kind,N):  # which texel belongs to which shape: a colour by chance for each, so that the smoothing stops at their edges; and a mask of what is used at all
    z=np.load(O+NAME+'.npz');im=Image.new('RGB',(N,N));d=ImageDraw.Draw(im);rng=np.random.default_rng(3)
    for k in z.files:
        if not k.startswith('v|') or not k.endswith('|'+kind):continue
        v=z[k];t=z['i|'+k[2:]].reshape(-1,3);u=np.stack([v[:,6]*N-.5,(1-v[:,7])*N-.5],1);key=np.unique(v[:,6:8].round(5),axis=0,return_inverse=True)[1].ravel();e=key[t];n=key.max()+1
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
        lab=connected_components(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),shape=(n,n)),directed=False)[1][e[:,0]];col=rng.integers(40,255,(lab.max()+1,3))
        for q,l in zip(u[t],lab):d.polygon([(float(a),float(b)) for a,b in q],fill=tuple(int(c) for c in col[l]),outline=tuple(int(c) for c in col[l]))
    return np.asarray(im).astype(np.int32)@np.array([1,256,65536])
def even(a,G):  # takes the grain out of each shape by itself, so that no shape takes on the light of its neighbour in the picture: bright specks first, then five rounds of averaging with what is near AND about as bright
    sh=lambda x,dy,dx:np.roll(x,(dy,dx),(0,1))
    N8=[(dy,dx) for dy in(-1,0,1) for dx in(-1,0,1)]
    import warnings
    for q in(1,2,3,1):   # specks of up to a few points across
        L=a.sum(-1);st=np.stack([np.where(sh(G,d[0]*q,d[1]*q)==G,sh(L,d[0]*q,d[1]*q),np.nan) for d in N8 if d!=(0,0)])
        with warnings.catch_warnings():warnings.simplefilter('ignore');m=np.nanmax(np.sort(st,0)[:5],0)
        a=a*np.where((L>m*1.25)&np.isfinite(m),m*1.1/np.maximum(L,1e-6),1)[...,None]
    w5=[1/16,1/4,3/8,1/4,1/16]
    def blur(x,step,guide,s):
        o=np.zeros_like(x);ws=np.zeros(x.shape[:2],np.float32)
        for i in range(5):
            for j in range(5):
                d=((i-2)*step,(j-2)*step);w=w5[i]*w5[j]*(sh(G,*d)==G)
                if guide is not None:w=w*np.exp(-((sh(guide,*d)-guide)/s)**2)
                w=w.astype(np.float32);o+=sh(x,*d)*w[...,None];ws+=w
        return o/np.maximum(ws,1e-6)[...,None]
    lg=lambda x:np.log(x.sum(-1)+.05)
    g=lg(blur(blur(a,1,None,1),2,None,1))
    for step,s in((1,.5),(2,.4),(4,.35),(8,.3),(2,.25)):a=blur(a,step,g,s);g=lg(a)
    return a
for n,least in(('lm_in',.004),('lm_out',.004),('lm_board',0)):
    a=np.load(O+RAW+n+'.npy')[...,:3]
    G=islands(n[3:],a.shape[0]) if NAME=='liner' and least else None
    if least:i=nd.distance_transform_edt(~((a.sum(-1)>least)&(G>0 if G is not None else True)),return_distances=False,return_indices=True);a=a[tuple(i)];G=None if G is None else G[tuple(nd.distance_transform_edt(G<1,return_distances=False,return_indices=True))]  # gaps take the nearest lit neighbour
    a=calm(n,smooth(a) if G is None else even(a.astype(np.float32),G));print(n,a.shape,np.percentile(a,[5,50,95,99.9]).round(2));Image.fromarray((code(a)*255+.5).astype(np.uint8)).save(SITE+'/'+NAME+'_%s.jpg'%{'lm_in':'inside','lm_out':'outside','lm_board':'table'}[n],quality=94,subsampling=0)
z=dict(np.load(O+('ship.npz' if not RAW else NAME+'.npz')))
def trim(z,wall=-21.68):  # the hull's skin reaches a little into the bath: end those few pieces at the wall
    k='hull|cloth|out';v=z['v|'+k];t=z['i|'+k].reshape(-1,3).copy();p=v[t][:,:,:3];c=p.mean(1)
    for n in np.nonzero((p[:,:,1].min(1)<wall-.1)&(p[:,:,1].max(1)>wall+.1)&(p[:,:,0].min(1)>3.2)&(p[:,:,0].max(1)<5.4)&(c[:,2]>4)&(c[:,2]<5.4))[0]:
        q=v[t[n]].copy()
        for a in range(3):
            if q[a,1]<wall:
                near=v[v[:,1]>wall];b=near[np.argmin(np.linalg.norm(near[:,[0,2]]-q[a][[0,2]],axis=1)+9*(abs(near[:,1]+19.24)>.1))];q[a]+=(b-q[a])*(wall-q[a,1])/(b[1]-q[a,1])
        t[n]=np.arange(3)+len(v);v=np.concatenate([v,q.astype(v.dtype)])
    z['v|'+k],z['i|'+k]=v,t.ravel().astype(np.uint32)
RAW or trim(z)
if NAME=='liner':  # fewer separate things to draw: the ceilings go with their floors, the loft with the landing, and two names for one material become one
    import re;z=dict(z);M_=json.load(open(O+RAW+'mats.json'));J_={}
    for k in [k[2:] for k in z if k.startswith('v|') and not k.startswith('v|table|')]:
        p,m,d=k.split('|');b=re.sub(r'\.\d+$','',m);J_.setdefault('|'.join((dict(lceil='lower',ceil='upper',loft='upper').get(p,p),b if b in M_ and M_[b]==M_[m] else m,d)),[]).append(k)
    for k,l in J_.items():
        if l==[k]:continue
        V_=[z.pop('v|'+n) for n in l];I_=[z.pop('i|'+n) for n in l];at=np.cumsum([0]+[len(v) for v in V_]);z['v|'+k]=np.concatenate(V_);z['i|'+k]=np.concatenate([i.astype(np.int64)+a for i,a in zip(I_,at)])
names=[k[2:] for k in z if k.startswith('v|') and not k.startswith('v|table|')];lo=np.min([z['v|'+n][:,:3].min(0) for n in names],0);hi=np.max([z['v|'+n][:,:3].max(0) for n in names],0);buf=bytearray();parts=[];tri=0
def add(a):
    while len(buf)%4:buf.append(0)
    at=len(buf);buf.extend(a.tobytes());return at
ax=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1)  # the page has y up and the nose towards -z
for n in names:
    v=z['v|'+n];i=z['i|'+n];part,mat,kind=n.split('|');m=len(v);mn=v[:,:3].min(0);sz=np.maximum(v[:,:3].max(0)-mn,1e-6);q=dict(part=part,mat=mat,kind=kind,n=m,t=len(i)//3,lo=[float(mn[0]),float(mn[2]),float(-mn[1]-sz[1])],size=[float(sz[0]),float(sz[2]),float(sz[1])]);p=ax(v[:,:3])
    q['p']=add(np.concatenate([np.clip((p-np.array(q['lo']))/np.array(q['size'])*65535+.5,0,65535).astype(np.uint16),np.zeros((m,1),np.uint16)],1));q['nr']=add(np.concatenate([np.clip(ax(v[:,3:6])*127,-127,127).round().astype(np.int8),np.zeros((m,1),np.int8)],1))
    if kind=='rod':q['l']=add(np.concatenate([np.clip(code(v[:,6:9])*255+.5,0,255).astype(np.uint8),np.full((m,1),255,np.uint8)],1))
    else:q['uv']=add(np.clip(np.stack([v[:,6],1-v[:,7]],1)*65535+.5,0,65535).astype(np.uint16))
    q['wide']=int(m>65535);q['i']=add(i.astype(np.uint32 if m>65535 else np.uint16));tri+=q['t'];parts.append(q)
# ---- where furniture and railings stand in the way, for walking: one bit for every 10 x 10 cm on each of the three floors, from x -13, y 11 (bow) aft
PIV=json.loads(str(z['pivot']))
for k in PIV:  # a propeller made elsewhere has no middle of its own yet: it turns about the middle of its shape
    if k.startswith('prop') and not any(PIV[k][i][3] for i in range(3)):q=np.concatenate([z['v|'+n][:,:3] for n in names if n.split('|')[0]==k]);[PIV[k][i].__setitem__(3,float((q[:,i].min()+q[:,i].max())/2)) for i in range(3)]
def solid():
    r=np.random.default_rng(1);P=[]
    for n in names:
        if n.split('|')[0] in PIV:continue  # screws, doors and folding bridges
        t=z['v|'+n][:,:3][z['i|'+n].reshape(-1,3)];a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2;k=np.minimum(np.ceil(a/.0012).astype(int)+3,60000);i=np.repeat(np.arange(len(t)),k);u,w=r.random(len(i)),r.random(len(i));f=u+w>1;u[f],w[f]=1-u[f],1-w[f];P.append((t[i,0]+(t[i,1]-t[i,0])*u[:,None]+(t[i,2]-t[i,0])*w[:,None]).astype(np.float32))
    P=np.concatenate(P);P=P[abs(P[:,0])<12.9];x,y=P[:,0],P[:,1];nose=lambda w,l:np.hypot(x/w,np.maximum(0,y-.4)/l)<1;main=np.where((y<2.6)|nose(4.15,3.8),0,np.where(nose(4.55,4.2),-.3,-.6));out=[]
    BIG_=NAME=='liner' and float(os.environ.get('BIG','1.25'))>1;rows=500 if BIG_ else 400
    for floor,top in((main,11),(3.1,11),(21.22,11)) if not RAW else ((0,10),(3.95,10),(21.5925,10)) if BIG_ else ((main,8),(3.95,8),(18.11,8)) if NAME=='liner' else((0,11),(3.1,11),(0,-20)):  # Leonardo's third sheet is the bathhouse, astern of the others
        h=P[:,2]-floor;k=(h>.30)&(h<1.7)&(y<top-.1)&(y>top-rows/10+.1);g=np.zeros((rows,260),int);np.add.at(g,(((top-y[k])*10).astype(int),((x[k]+13)*10).astype(int)),1);out.append(np.packbits(g>2))
    return base64.b64encode(np.concatenate(out).tobytes()).decode()
mats=json.load(open(O+RAW+'mats.json'));used={q['mat'] for q in parts};more={}
if NAME=='liner':  # the men in the bath, and the ship's own painted pictures (made by plan_lux*.py in /tmp/bld)
    sp=json.load(open(O+'liner_spots.json'))['bath'];B=np.array(sp['M']);more['men']=[]
    for m in sp['men']:
        M=B@np.array(m['M']);more['men'].append(dict(k=m['kind'],at=[round(float(v),3) for v in(M[0,3],M[2,3],-M[1,3])],ry=round(float(np.arctan2(M[1,0],M[0,0])),4)))
    P=lambda f,w,h:Image.open('/tmp/bld/'+f+'.png').convert('RGB').resize((w,h),Image.LANCZOS);J=lambda im,n,q=88:im.save(SITE+'/liner_%s.jpg'%n,quality=q)
    J(P('lf_1',2048,2176),'floor',90);J(P('lf_map',768,768),'quiet');J(P('lf_plain',768,768),'plain');J(P('ceil_silk',768,768),'silk');[J(P('paper_'+k,768,768),'paper_'+k) for k in('peacock','damask','willow')];J(P('ceil_oval',768,1331),'sky');J(P('tapestry2',1536,1425),'cloth',90);J(P('oil',560,1044),'oil',90)
    at=Image.new('RGB',(4*448,2*564));[at.paste(P('port_%d'%k,448,564),(k%4*448,k//4*564)) for k in range(7)];J(at,'rulers',90)
if 'pane' not in mats:mats['pane']=dict(c=[1,.7,.4],r=.5,e=0.,t=[])
json.dump(dict(**more,solid=solid(),parts=parts,mats={k:v for k,v in mats.items() if k in used},pivot=PIV,bin=base64.b64encode(bytes(buf)).decode()),open(SITE+'/'+NAME+'_model.json','w'));print(tri,'triangles',len(parts),'batches',os.path.getsize(SITE+'/'+NAME+'_model.json')//1024,'KB')
