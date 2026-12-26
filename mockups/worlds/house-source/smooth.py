import json,struct,numpy as np
from numba import njit
b=open('/tmp/bld/out/near.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t={5126:np.float32,5125:np.uint32,5123:np.uint16}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);r=np.frombuffer(B,t,a['count']*c,o);return r.reshape(-1,c) if c>1 else r
@njit
def ras(uv,ix,own,tid,S,out):
    k=0
    for t in range(len(ix)//3):
        a,b,c=uv[ix[3*t]]*S,uv[ix[3*t+1]]*S,uv[ix[3*t+2]]*S
        d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9:continue
        for y in range(max(0,int(min(a[1],b[1],c[1]))),min(S-1,int(max(a[1],b[1],c[1])))+1):
            for x in range(max(0,int(min(a[0],b[0],c[0]))),min(S-1,int(max(a[0],b[0],c[0])))+1):
                px,py=x+.5,y+.5;u=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/d;v=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/d
                if u>1e-3 and v>1e-3 and u+v<1-1e-3:
                    if own[y,x]>=0:
                        if k<len(out):out[k,0]=own[y,x];out[k,1]=tid+t;k+=1
                    else:own[y,x]=tid+t
    return k
own=np.full((2048,2048),-1,np.int64);T=0;M=[];C=[]
from collections import Counter
cn=Counter();tot=0;res=[]
for p in [p for x in J['nodes'] if x['name'] in('house','shell') for p in J['meshes'][x['mesh']]['primitives']]:
    ix=acc(p['indices']).astype(np.int64);uv=acc(p['attributes']['TEXCOORD_1']).astype(np.float64);po=acc(p['attributes']['POSITION']);out=np.zeros((2000000,2),np.int64);k=ras(uv,ix,own,T,2048,out);nt=len(ix)//3;M+=[J['materials'][p['material']]['name']]*nt;C.append(po[ix.reshape(-1,3)].mean(1));T+=nt;res.append(out[:k])
C=np.concatenate(C)
for a,b in np.concatenate(res):cn[(M[a],tuple(np.round(C[a]).astype(int).tolist()),M[b],tuple(np.round(C[b]).astype(int).tolist()))]+=1
print('texels twice',sum(cn.values()),'used',(own>=0).mean());[print(x) for x in cn.most_common(14)]
from PIL import Image
sel=np.array([m=='plaster' for m in M])&(C[:,1]>2.15)&(C[:,1]<2.7)&(np.hypot(C[:,0],C[:,2])<5.425);m=(own>=0)&sel[np.maximum(own,0)]
from scipy import ndimage as nd
b=np.load('/tmp/bld/out/light_d.npy');l,n=nd.label(m);w=nd.gaussian_filter(m.astype(np.float32),5);g=np.stack([nd.gaussian_filter(b[...,i]*m,5) for i in range(3)],-1)/np.maximum(w,1e-6)[...,None]
grow=nd.binary_dilation(m,iterations=2)&((own<0)|m);b[grow]=g[grow];np.save('/tmp/bld/out/light_d.npy',b);print('smoothed',m.sum(),n)
