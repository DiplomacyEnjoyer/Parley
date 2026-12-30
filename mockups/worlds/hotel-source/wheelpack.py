# Turns the baked light, the Earth and the far side of the wheel into the page's files.  LOOK=dusk python wheelpack.py <out folder>
# Pictures hold the square root of light / 8, so a JPEG keeps both the lamps and the dark corners.
import sys,os,json,base64,numpy as np
from PIL import Image
from scipy import ndimage as nd
LOOK=os.environ.get('LOOK','dusk');OUT=sys.argv[1]+'/';B='/tmp/bld/';o=os.environ.get('OB',B+'out')+'/';TOP=8.;QUAL=90;SIZE=dict(H=3072,P=2048,G=2048,D=2048,R=2048,K=1536);os.makedirs(OUT,exist_ok=True);DO=sys.argv[2] if len(sys.argv)>2 else 'HPGDKRMfeg'
import bpy,ctypes,glob,numba as nb
def glb(f=o+'wheel.glb'):
    b=open(f,'rb').read();n=int.from_bytes(b[12:16],'little');return json.loads(b[20:20+n]),b[28+n:]
def part(name):  # corners, picture coordinates, normals, shine, triangles
    J,B=glb();P=J['meshes'][next(n for n in J['nodes'] if n['name']==name)['mesh']]['primitives'][0]
    def acc(i):a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']];k=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']];return np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    A=P['attributes'];return acc(A['POSITION']),acc(A['TEXCOORD_0']),acc(A['NORMAL']),acc(A['COLOR_0']),acc(P['indices']).reshape(-1,3)
def model():  # small numbers instead of long ones: a third of the size. Doors are parts of their own; what is hidden from here (the three rooms) can be left out one by one
    out=[];bin_=b'';solid=[]
    def put(a):
        nonlocal bin_;bin_+=b'\0'*(-len(bin_)%4);k=len(bin_);bin_+=a.tobytes();return k
    for N in glb()[0]['nodes']:
        n=N['name']
        if n=='wheel_M':continue
        v,uv,nr,sh,t=part(n);groups=[(n,t)]
        if n=='wheel_R':x=v[t][:,:,0].mean(1);groups=[('wheel_R_bath',t[x<-10]),('wheel_R_vault',t[(x>-10)&(x<10)]),('wheel_R_shell',t[x>10])]
        if n[:4]!='door':solid.append(v[t])
        for name,q in groups:
            ids,q=np.unique(q,return_inverse=True);q=q.reshape(-1,3);w=v[ids];lo=w.min(0);size=np.maximum(w.max(0)-lo,1e-6);c=sh[ids].astype(np.float32);c=c/(65535 if c.max()>255 else 255 if c.max()>1 else 1)
            out.append(dict(name=name,zone=n.split('_')[1],n=len(ids),t=len(q),lo=[round(float(a),5) for a in lo],size=[round(float(a),5) for a in size],wide=len(ids)>65535,
                p=put(np.c_[np.round((w-lo)/size*65535),np.zeros(len(ids))].astype(np.uint16)),nr=put(np.c_[np.round(nr[ids]*127),np.zeros(len(ids))].astype(np.int8)),uv=put(np.round(uv[ids].clip(0,1)*65535).astype(np.uint16)),c=put(np.round(c[:,:4]*255).astype(np.uint8)),i=put(q.astype(np.uint32 if len(ids)>65535 else np.uint16))))
            print(name,len(q),'triangles')
    json.dump(dict(parts=out,bin=base64.b64encode(bin_).decode()),open(OUT+'wheel_model.json','w'));print('model',len(bin_)/1e6,'MB',sum(p['t'] for p in out),'triangles')
    return np.concatenate(solid)[:,:,[0,2,1]]*[1,-1,1]
def standing(T,lo,hi,r=.14,q=.05):  # where furniture, plants and railings are in the way: one bit for every 10 cm, x from -32, y (towards the Earth) from 21 down
    W,H=1280,760;g=np.zeros((H,W),bool)
    for t in T[(T[...,2].max(1)>lo)&(T[...,2].min(1)<hi)]:
        L=max(np.linalg.norm(t[1]-t[0]),np.linalg.norm(t[2]-t[0]),np.linalg.norm(t[2]-t[1]));m=min(160,max(2,int(L/q*1.4)));u,v=np.meshgrid(np.linspace(0,1,m),np.linspace(0,1,m));k=u+v<=1
        p=t[0]+u[k][:,None]*(t[1]-t[0])+v[k][:,None]*(t[2]-t[0]);p=p[(p[:,2]>lo)&(p[:,2]<hi)];i=((p[:,0]+32)/q).astype(int);j=((21-p[:,1])/q).astype(int);k=(i>=0)&(i<W)&(j>=0)&(j<H);g[j[k],i[k]]=1
    return (nd.distance_transform_edt(~g)*q<r).reshape(H//2,2,W//2,2).mean((1,3))>.5
def exr(f):
    im=bpy.data.images.load(f);im.colorspace_settings.name='Non-Color';w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);return a.reshape(h,w,4)[::-1]
def dn(a):
    import oidn
    lib=ctypes.CDLL(glob.glob(os.path.dirname(oidn.__file__)+'/lib.linux.x64/libOpenImageDenoise*')[0]);lib.oidnSetFilter1b.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool];a=np.ascontiguousarray(a.astype(np.float32));r=np.zeros_like(a);d=oidn.NewDevice();oidn.CommitDevice(d);f=oidn.NewFilter(d,'RT')
    oidn.SetSharedFilterImage(f,'color',a,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);oidn.SetSharedFilterImage(f,'output',r,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);lib.oidnSetFilter1b(f,b'hdr',True);oidn.CommitFilter(f);oidn.ExecuteFilter(f);print(oidn.GetDeviceError(d));return r
@nb.njit(parallel=True)
def calm(a,lab,big,rad,sg):  # thin pieces of metalwork: every texel becomes the mean of its neighbours on the same piece
    h,w,_=a.shape;b=a.copy()
    for y in nb.prange(h):
        for x in range(w):
            l=lab[y,x]
            if l==0 or big[l]:continue
            s0=s1=s2=t=0.
            for j in range(max(0,y-rad),min(h,y+rad+1)):
                for i in range(max(0,x-rad),min(w,x+rad+1)):
                    if lab[j,i]==l:
                        k=np.exp(-((i-x)**2+(j-y)**2)/(2*sg*sg));s0+=k*min(a[j,i,0],12.);s1+=k*min(a[j,i,1],12.);s2+=k*min(a[j,i,2],12.);t+=k
            b[y,x,0]=s0/t;b[y,x,1]=s1/t;b[y,x,2]=s2/t
    return b
def sv(a,n,q=93):Image.fromarray((np.sqrt(np.clip(a,0,TOP)/TOP)*255+.5).astype(np.uint8)).save(OUT+n,quality=q,subsampling=0)
for z in 'HPGDKRM':
    f=o+f'wheel_{z}_{LOOK}.npy'
    if z not in DO or not os.path.exists(f):continue
    a=np.load(f).astype(np.float32);m=a[...,3]>0;lab,n=nd.label(m,np.ones((3,3)));lab=lab.astype(np.int32);ar=np.bincount(lab.ravel());bx=nd.find_objects(lab);th=np.array([0]+[ar[i+1]/max(b[0].stop-b[0].start,b[1].stop-b[1].start) for i,b in enumerate(bx)]);big=(th>60)|(ar==0) # broad pieces are left to the denoiser
    a=np.concatenate([calm(a[...,:3],lab,big,9,4.),a[...,3:]],-1);del lab;print(z,n,'pieces,',int((~big).sum()),'thin')
    i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True).astype(np.int32);a=a[...,:3][i[0],i[1]];del i # spread the colours into the gaps
    H=a.shape[0];b=np.empty_like(a)
    for y in range(0,H,2048):  # in strips, to spare memory
        p,q=max(0,y-64),min(H,y+2112);b[y:y+2048]=dn(a[p:q])[y-p:y-p+2048]
    if z=='M':  # the light on the war table; the map and the pieces are drawn live over it (Core.board)
        v,uv=part('wheel_M')[:2];lo,hi=v.min(0),v.max(0);w,h=512,470;X,Y=np.meshgrid(lo[0]+(np.arange(w)+.5)/w*(hi[0]-lo[0]),lo[2]+(np.arange(h)+.5)/h*(hi[2]-lo[2])) # west to east, far side first
        k=np.linalg.lstsq(np.c_[v[:,0],v[:,2],np.ones(len(v))],uv,rcond=None)[0];q=np.c_[X.ravel(),Y.ravel(),np.ones(w*h)]@k;H=b.shape[0];b=np.stack([nd.map_coordinates(nd.gaussian_filter(b[...,i],3),[q[:,1]*H-.5,q[:,0]*H-.5],order=1,mode='nearest').reshape(h,w) for i in range(3)],-1);sv(b,'wheel_table.jpg',95);continue
    print(z,a.shape,np.percentile(b,[5,50,95,99.9]).round(4));sv(np.stack([np.asarray(Image.fromarray(b[...,i]).resize((SIZE[z],)*2,Image.LANCZOS)) for i in range(3)],-1) if SIZE[z]<b.shape[0] else b,f'wheel_{z}.jpg',QUAL)
if 'f' in DO:  # the Earth in peace (PEACE=1 earthview.py) behind the far side of the wheel; the war is drawn live
    z=json.load(open(B+f'fires_{LOOK}_peace.json'));a=np.load(B+f'far_{LOOK}_peace.npy').astype(np.float32)*dict(dusk=1.5,day=1.)[LOOK];h,w=a.shape[:2];r=exr(B+f'out/ring_{LOOK}.exr')
    if r.shape[1]!=w:r=np.stack([np.asarray(Image.fromarray(r[...,k]).resize((w,h),Image.LANCZOS)) for k in range(4)],-1)
    al=np.clip(r[...,3:],0,1);a=a*(1-al)+r[...,:3];W=5120;sv(np.stack([np.asarray(Image.fromarray(a[...,k]).resize((W,W*h//w),Image.LANCZOS)) for k in range(3)],-1),'wheel_far.jpg',90)
    Image.fromarray((al[...,0]*255).astype(np.uint8)).resize((2048,2048*h//w),Image.BOX).save(OUT+'wheel_ring.png') # where the far side of the wheel stands in front of the Earth
    json.dump(dict(top=TOP,sun=z['sun'],far=dict(az=100,e0=-40,e1=50,centre=z['centre'],cos=z['cos']),view=dict(lat=38.5,lon=15,tilt=70,R=6371,H=1900,sun=dict(day=(28,-22),dusk=(10,-86))[LOOK])),open(OUT+'wheel.json','w'))
if 'e' in DO:
    a=exr(B+f'out/env_{LOOK}.exr')[...,:3];sv(a,'wheel_env.jpg',92);h,w=64,128;a=np.minimum(a,20).reshape(h,a.shape[0]//h,w,a.shape[1]//w,3).mean((1,3)) # and once more, seen in brushed brass: every point is the mean of a wide cone, so no edges or bands are left
    e,z_=np.meshgrid((.5-(np.arange(h)+.5)/h)*np.pi,((np.arange(w)+.5)/w-.5)*2*np.pi,indexing='ij');d=np.stack([np.sin(z_)*np.cos(e),np.cos(z_)*np.cos(e),np.sin(e)],-1).reshape(-1,3).astype(np.float32);k=np.exp((d@d.T-1)/.035)*np.cos(e).ravel().astype(np.float32);b=(k@a.reshape(-1,3)/k.sum(1)[:,None]).reshape(h,w,3);sv(np.stack([np.asarray(Image.fromarray(b[...,i].astype(np.float32)).resize((256,128),Image.BICUBIC)) for i in range(3)],-1),'wheel_soft.jpg',97)
if 'g' in DO:
    T=model();d=json.load(open(o+'wheel.json'));solid=np.stack([standing(T,.14,1.7),standing(T,3.44,5.)]);np.save('/tmp/bld/standing.npy',solid)
    json.dump(dict(doors=d['doors'],men=d['men'],solid=base64.b64encode(np.packbits(solid)).decode()),open(OUT+'wheel_plan.json','w'))
