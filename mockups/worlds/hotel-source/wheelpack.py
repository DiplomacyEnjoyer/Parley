# Turns the baked light, the Earth and the far side of the wheel into the page's files.  LOOK=dusk python wheelpack.py <out folder>
# Pictures hold the square root of light / 8, so a JPEG keeps both the lamps and the dark corners.
import sys,os,json,base64,numpy as np
from PIL import Image
from scipy import ndimage as nd
LOOK=os.environ.get('LOOK','dusk');OUT=sys.argv[1]+'/';B='/tmp/bld/';o=os.environ.get('OB',B+'out')+'/';TOP=8.;os.makedirs(OUT,exist_ok=True);DO=sys.argv[2] if len(sys.argv)>2 else 'HPGDKRMfe'
import bpy,ctypes,glob,numba as nb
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
    if z=='M':  # light on the maps times the map itself
        p=(np.asarray(Image.open(B+'board.png').convert('RGB')).astype(np.float32)/255)**2.2;h,w=p.shape[:2];p=np.concatenate([p,p],1);b=np.stack([np.asarray(Image.fromarray(b[...,k]).resize((p.shape[1],h),Image.BICUBIC)) for k in range(3)],-1).clip(0)*p
    print(z,a.shape,np.percentile(b,[5,50,95,99.9]).round(4));sv(b,f'light_{z}.jpg')
z=json.load(open(B+f'fires_{LOOK}.json'));info=dict(top=TOP,sun=z['sun'],far=dict(az=100,e0=-40,e1=50,centre=z['centre'],cos=z['cos']))
if 'f' in DO:
    a=np.load(B+f'far_{LOOK}.npy').astype(np.float32)*dict(dusk=1.5,day=1.)[LOOK];h,w=a.shape[:2];r=exr(B+f'out/ring_{LOOK}.exr')
    if r.shape[1]!=w:r=np.stack([np.asarray(Image.fromarray(r[...,k]).resize((w,h),Image.LANCZOS)) for k in range(4)],-1)
    al=np.clip(r[...,3:],0,1);a=a*(1-al)+r[...,:3];sv(a,'far.jpg',92);F=[]
    for f in z['fires']:
        x=int((np.degrees(np.arctan2(f[0],f[1]))+100)/200*w);y=int((50-np.degrees(np.arcsin(f[2])))/90*h)
        if 0<=x<w and 0<=y<h and al[y,x,0]<.2 and f[4]>.02:F.append([round(v,4) for v in f])
    print('far',a.shape,len(F),'fires in sight');info['fires']=F;json.dump(info,open(OUT+'wheel.json','w'))
if 'e' in DO:
    a=exr(B+f'out/env_{LOOK}.exr')[...,:3];sv(a,'env.jpg',92);h,w=64,128;a=np.minimum(a,20).reshape(h,a.shape[0]//h,w,a.shape[1]//w,3).mean((1,3)) # and once more, seen in brushed brass: every point is the mean of a wide cone, so no edges or bands are left
    e,z_=np.meshgrid((.5-(np.arange(h)+.5)/h)*np.pi,((np.arange(w)+.5)/w-.5)*2*np.pi,indexing='ij');d=np.stack([np.sin(z_)*np.cos(e),np.cos(z_)*np.cos(e),np.sin(e)],-1).reshape(-1,3).astype(np.float32);k=np.exp((d@d.T-1)/.035)*np.cos(e).ravel().astype(np.float32);b=(k@a.reshape(-1,3)/k.sum(1)[:,None]).reshape(h,w,3);sv(np.stack([np.asarray(Image.fromarray(b[...,i].astype(np.float32)).resize((256,128),Image.BICUBIC)) for i in range(3)],-1),'env_soft.jpg',97)
json.dump({'glb':base64.b64encode(open(o+'wheel.glb','rb').read()).decode()},open(OUT+'wheel_model.json','w')) # the model travels as text, because a shared page does not hand .glb files to every visitor
