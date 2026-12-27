# Turns the baked light, the Earth and the far side of the wheel into the page's files.  LOOK=dusk python wheelpack.py <out folder>
# Pictures hold the square root of light / 8, so a JPEG keeps both the lamps and the dark corners.
import sys,os,json,shutil,numpy as np
from PIL import Image
from scipy import ndimage as nd
LOOK=os.environ.get('LOOK','dusk');OUT=sys.argv[1]+'/';B='/tmp/bld/';o=os.environ.get('OB',B+'out')+'/';TOP=8.;os.makedirs(OUT,exist_ok=True);DO=sys.argv[2] if len(sys.argv)>2 else 'HGDRMfe'
import bpy,ctypes,glob
def exr(f):
    im=bpy.data.images.load(f);im.colorspace_settings.name='Non-Color';w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);return a.reshape(h,w,4)[::-1]
def dn(a):
    import oidn
    lib=ctypes.CDLL(glob.glob(os.path.dirname(oidn.__file__)+'/lib.linux.x64/libOpenImageDenoise*')[0]);lib.oidnSetFilter1b.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool];a=np.ascontiguousarray(a.astype(np.float32));r=np.zeros_like(a);d=oidn.NewDevice();oidn.CommitDevice(d);f=oidn.NewFilter(d,'RT')
    oidn.SetSharedFilterImage(f,'color',a,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);oidn.SetSharedFilterImage(f,'output',r,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);lib.oidnSetFilter1b(f,b'hdr',True);oidn.CommitFilter(f);oidn.ExecuteFilter(f);print(oidn.GetDeviceError(d));return r
def sv(a,n,q=93):Image.fromarray((np.sqrt(np.clip(a,0,TOP)/TOP)*255+.5).astype(np.uint8)).save(OUT+n,quality=q,subsampling=0)
for z in 'HGDRM':
    f=o+f'wheel_{z}_{LOOK}.npy'
    if z not in DO or not os.path.exists(f):continue
    a=np.load(f);m=a[...,3]>0
    i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True).astype(np.int32);a=a[...,:3][i[0],i[1]].astype(np.float32);del i # spread the colours into the gaps
    H=a.shape[0];b=np.empty_like(a)
    for y in range(0,H,2048):  # in strips, to spare memory
        p,q=max(0,y-64),min(H,y+2112);b[y:y+2048]=dn(a[p:q])[y-p:y-p+2048]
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
if 'e' in DO:sv(exr(B+f'out/env_{LOOK}.exr')[...,:3],'env.jpg',92)
shutil.copy(o+'wheel.glb',OUT+'wheel.glb')
