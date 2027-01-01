# Light floors for the open airship, after floors that ships really had. python open_floors.py -> /tmp/bld/of_<name>.png (16 x 16 m, x across the ship)
#   bw: Cunard's Mauretania, 1907, black and white India rubber tiles (grand entrance). beige: Titanic, 1912, Verandah Cafe, light brown and beige checkers. dots: Titanic and Olympic entrance, cream linoleum tiles with black medallions.
#   blue: Titanic, swimming pool, blue and white linoleum. green: Olympic, 1911, tiles of six inches in green and cream. The exact sizes and the marbling are ours.
import numpy as np
from PIL import Image
S=3200;M=16.;y,x=np.mgrid[0:S,0:S]/S*M-M/2
def noise(f,seed,o=5):
    r=np.random.default_rng(seed);a=np.zeros((S,S),np.float32);k=1.
    for i in range(o):n=int(f*2**i);a+=k*np.asarray(Image.fromarray(r.random((n+2,n+2)).astype(np.float32)).resize((S,S),Image.BICUBIC));k*=.55
    return (a-a.min())/(a.max()-a.min())
N1,N2=noise(10,1),noise(7,2);vein=np.exp(-(np.abs(np.sin((N1*5+x*.25+y*.18)*np.pi))/.07)**1.)*N2
col=lambda c:np.array(c,np.float32)[None,None]
def tiles(t,a,b,rot=0,va=(150,142,130),vb=(120,118,112),ka=.30,kb=.45,line=.006,joint=(110,102,90)):
    u,v=(x,y) if not rot else((x+y)/2**.5,(x-y)/2**.5);i,j=np.floor(u/t).astype(int),np.floor(v/t).astype(int);c=((i+j)%2)[...,None]
    sh=(((i*7919+j*104729)%97)/97-.5)[...,None]*9;o=np.where(c,col(a)*(1-ka*vein[...,None])+col(va)*ka*vein[...,None],col(b)*(1-kb*vein[...,None])+col(vb)*kb*vein[...,None])+sh
    f=np.minimum(np.minimum(u%t,t-u%t),np.minimum(v%t,t-v%t));k=np.clip(1.5-f/line,0,1)[...,None]*.5;return o*(1-k)+col(joint)*k
def border(o,c,r=(7.35,.12)):return o
out=dict(bw=tiles(.50,(232,226,212),(44,43,44),0),beige=tiles(.50,(224,214,190),(170,151,120),0),blue=tiles(.4*2**.5,(230,230,222),(150,172,186),1),green=tiles(.25,(224,216,190),(132,158,134),0))
d=tiles(.50,(234,227,208),(234,227,208),0);q=np.abs((x+.25)%.5-.25)+np.abs((y+.25)%.5-.25);i,j=np.floor((x+.25)/.5).astype(int),np.floor((y+.25)/.5).astype(int);k=(np.clip((.125-q)/.004+.5,0,1)*((i+j)%2==0))[...,None];out['dots']=d*(1-k)+(col((46,44,44))*(1-.4*vein[...,None])+col((130,126,120))*.4*vein[...,None])*k
for n,a in out.items():Image.fromarray(a.clip(0,255).astype(np.uint8)).save('/tmp/bld/of_%s.png'%n)
