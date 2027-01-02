# Brush, varnish and fine cracks over the rendered portraits: /tmp/pt/<name>_raw.png -> /tmp/bld/port_0..6.png and /tmp/pt/all.png
import numpy as np;from PIL import Image;from scipy import ndimage as nd
N=('england','france','germany','russia','italy','austria','turkey');W,H=672,848
def kuw(I,r):
    g=I.mean(-1);best=np.full(g.shape,9.,np.float32);out=I.copy()
    for k in range(8):
        a=k*np.pi/4+.3;s=(round(np.sin(a)*r),round(np.cos(a)*r));m=nd.uniform_filter(I,(r+1,r+1,1));v=nd.uniform_filter(g*g,r+1)-nd.uniform_filter(g,r+1)**2;m=np.roll(m,s,(0,1));v=np.roll(v,s,(0,1));q=v<best;best[q]=v[q];out[q]=m[q]
    return out
Y,X=np.mgrid[0:H,0:W].astype(np.float32);A=[]
for k,n in enumerate(N):
    rng=np.random.default_rng(k);I=np.asarray(Image.open(f'/tmp/pt/{n}_raw.png').convert('RGB').resize((W,H),3)).astype(np.float32)/255;face=np.exp(-(((X-W*.52)/95)**2+((Y-H*.26)/115)**2)**2)[...,None]
    Q=.72*kuw(I,3)+.28*I;F=.45*kuw(I,2)+.55*I;P=Q*(1-face)+F*face;st=nd.gaussian_filter(rng.random((H,W)),(1.,3.4))-.5;st2=nd.gaussian_filter(rng.random((H,W)),(3.2,1.))-.5;P*=(1+(st*.55+st2*.35)*(1-.6*face[...,0]))[...,None]
    c=nd.gaussian_filter(rng.random((H,W)),5);d=np.abs(c-np.median(c));cr=np.clip(1-d/.0011,0,1)*.16;P*=(1-cr*(1-.7*face[...,0]))[...,None]
    v=1-.42*np.clip((np.hypot((X/W-.5)*1.35,(Y/H-.44)*1.25)-.42)*1.6,0,1);P=P*v[...,None]*np.array([1.10,1.01,.84]);P=np.clip(P,0,1);o=Image.fromarray((P*255).astype(np.uint8));o.save(f'/tmp/bld/port_{k}.png');A.append(o)
S=Image.new('RGB',(W*4,H*2),(24,17,11));[S.paste(a,(i%4*W+(W//2 if i>3 else 0),i//4*H)) for i,a in enumerate(A)];S.save('/tmp/pt/all.png')
