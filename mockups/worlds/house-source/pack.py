import numpy as np
from PIL import Image
from scipy import ndimage as nd
S='/tmp/w/site/';o='/tmp/bld/out/';sv=lambda a,n,**k:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(S+n,**k)
p=np.load(o+'pano.npy').astype(np.float32);l=p@np.array([.3,.59,.11],np.float32);k=np.exp(-l/.13)[...,None];p=p*(1+.55*k)*(1+k*np.array([-.16,.10,-.04],np.float32)) # open up the shaded valley wall and keep it green
l=p@np.array([.3,.59,.11],np.float32);p=np.clip(l[...,None]+(p-l[...,None])*1.32,0,None)*np.array([1.03,1.,.965],np.float32)*1.05
H,W=p.shape[:2];e=np.sqrt(np.clip(p,0,4)/4);q=W//4
f=e[:,q:3*q];b=np.concatenate([e[:,3*q:],e[:,:q]],1)[:,::1]
def rs(a,w,h):return np.stack([np.array(Image.fromarray(a[...,i]).resize((w,h),Image.LANCZOS)) for i in range(3)],-1)
sv(rs(f,3072,3072),'house_front.jpg',quality=88,subsampling=0);sv(rs(b,1536,1536),'house_back.jpg',quality=86)
g=rs(e,256,128);sv(np.sqrt(nd.gaussian_filter(g*g,(3,3,0),mode='wrap')),'house_env.png')
for n,m in(('light','house_light.png'),('lightr','house_room.png'),('lightb','house_table.png'),('lightx','house_grounds.png'),('lightg','house_grotto.png')):
    try:a=np.load(o+n+'_d.npy')
    except Exception as x:print(x);continue
    print(n,np.percentile(a,[5,50,95,99.9]));sv(np.sqrt(np.clip(a,0,8)/8),m)
import base64,json # the 3D model travels as text, because a shared page does not hand .glb files to every visitor
json.dump({'glb':base64.b64encode(open(o+'near.glb','rb').read()).decode()},open(S+'house_model.json','w'))
