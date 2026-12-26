import numpy as np,sys,oidn
from scipy import ndimage as nd
import ctypes,glob
lib=ctypes.CDLL(glob.glob('/tmp/bl/lib/python3.13/site-packages/oidn/lib.linux.x64/libOpenImageDenoise*')[0]);lib.oidnSetFilter1b.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool]
def dn(a,hdr=True):
    a=np.ascontiguousarray(a.astype(np.float32));r=np.zeros_like(a);d=oidn.NewDevice();oidn.CommitDevice(d);f=oidn.NewFilter(d,'RT')
    oidn.SetSharedFilterImage(f,'color',a,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);oidn.SetSharedFilterImage(f,'output',r,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);lib.oidnSetFilter1b(f,b'hdr',hdr);oidn.CommitFilter(f);oidn.ExecuteFilter(f);print(oidn.GetDeviceError(d));return r
if __name__=='__main__':
    for n in('light','lightr','lightb','lightx','lightg'):
        a=np.load(f'/tmp/bld/out/{n}.npy')[...,:3];m=a.sum(-1)>{'light':.03,'lightr':.012,'lightb':0,'lightx':.02,'lightg':.006}[n] # texels shut in behind something touching them count as gaps too
        # fill the gaps between islands with the nearest lit texel so nothing dark bleeds in
        if n!='lightb':i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);a=a[tuple(i)]
        b=dn(a);print(n,b.min(),b.max(),np.abs(a-b).mean());np.save(f'/tmp/bld/out/{n}_d.npy',b)
