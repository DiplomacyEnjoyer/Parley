import sys,numpy as np,OpenEXR
from PIL import Image
f=OpenEXR.File(__import__('os').environ.get('OUT','/tmp/bld/out/far.exr'));ch=f.parts[0].channels
CH={n:c for p in f.parts for n,c in p.channels.items()}
c=CH['ViewLayer.Combined'].pixels;z=CH['ViewLayer.Depth.Z'].pixels
c=np.array(c[...,:3],np.float32);H,W=z.shape
full=len(sys.argv)<3; el=np.linspace(np.pi/2,-np.pi/2,H)[:,None]*np.ones(W); az=np.linspace(-np.pi,np.pi,W)[None]*np.ones((H,1))
sa=np.deg2rad(-74);se=np.deg2rad(28);cs=np.clip(np.sin(el)*np.sin(se)+np.cos(el)*np.cos(se)*np.cos(az-sa),0,1)
o=c
np.save(__import__('os').environ.get('OUT','/tmp/bld/out/far.exr').replace('far','pano').replace('.exr','.npy'),o.astype(np.float16))
def aces(x): x=x*float(sys.argv[1] if len(sys.argv)>1 else 1.); return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
Image.fromarray((aces(o)**(1/2.2)*255).astype(np.uint8)).save(__import__('os').environ.get('OUT','/tmp/bld/out/far.exr').replace('far','pano').replace('.exr','.jpg'),quality=92)
