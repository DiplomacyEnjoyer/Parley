# Clouds that repeat without a seam (white = lit side, alpha = thickness) and four smoke columns side by side, for the live page.
# python weather.py [site folder]  ->  airship_clouds.webp, airship_veil.webp (the closed cloud of the fog of war: red its height, green its light; `veil` as the second word makes only this one), airship_smoke.png     smoke_K.png come from ../hotel-source/sky.py
import os,sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
SITE=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');N=2048;rng=np.random.default_rng(8)
f=np.hypot(np.fft.fftfreq(N)[:,None],np.fft.rfftfreq(N)[None])*N;f[0,0]=1
def cloud(beta,lo,hi=1e9):a=np.fft.irfft2(np.fft.rfft2(rng.standard_normal((N,N)))*f**(-beta/2)*(f>=lo)*np.exp(-(f/hi)**2),s=(N,N));return (a/a.std()).astype(np.float32)
def veil(M=1024):  # billows on billows, each a little warped, lit from the west; repeats without a seam
    r=np.random.default_rng(5);y,x=np.mgrid[0:M,0:M]/M;q=np.hypot(np.fft.fftfreq(M)[:,None],np.fft.rfftfreq(M)[None])*M;q[0,0]=1
    def soft(b,lo,hi):a=np.fft.irfft2(np.fft.rfft2(r.standard_normal((M,M)))*q**(-b/2)*(q>=lo)*np.exp(-(q/hi)**2),s=(M,M));return a/a.std()
    def heads(n,k):
        p=r.random((n,2));d=cKDTree(p,boxsize=1).query(np.stack([x,y],-1).reshape(-1,2))[0].reshape(M,M)*n**.5;a=np.clip(1-d*d*1.15,0,1)**.5
        return nd.map_coordinates(a,[(y+soft(3.,2,40)*k)*M%M,(x+soft(3.,2,40)*k)*M%M],order=1,mode='grid-wrap')
    h=.50*heads(26,.012)+.30*heads(130,.008)+.15*heads(700,.004)+.05*heads(3600,.0015)+.15*soft(3.2,1,14);h=nd.gaussian_filter(h,2.2,mode='wrap');h=(h-h.min())/(h.max()-h.min())
    g=h*M*.055;gx=(np.roll(g,-1,1)-np.roll(g,1,1))/2;gy=(np.roll(g,-1,0)-np.roll(g,1,0))/2;l=np.clip((.60*gx+.35*gy+.72)/np.sqrt(1+gx**2+gy**2),0,1);l=np.clip(l*(.72+1.1*(h-nd.gaussian_filter(h,30,mode='wrap'))+.12),0,1)
    Image.fromarray((np.dstack([h,l,h])*255).astype(np.uint8)).resize((512,512),Image.LANCZOS).save(SITE+'/airship_veil.webp',quality=90,method=6);print('veil',os.path.getsize(SITE+'/airship_veil.webp')//1024,'KB',np.percentile(l,[5,50,95]).round(2),np.percentile(h,[5,50,95]).round(2))
veil()
if sys.argv[2:]==['veil']:sys.exit()
big,puff=cloud(3.4,3,40),cloud(3.7,16);d=np.clip(.50*puff+1.0*big-1.35,0,None);d=1-np.exp(-2.4*d);d*=nd.gaussian_filter((d>.02).astype(np.float32),1.2,mode='wrap')
h=nd.gaussian_filter(d,3,mode='wrap')*.6+nd.gaussian_filter(d,9,mode='wrap')*1.4;s=h-np.roll(h,(-9,-7),(0,1));s=np.clip(.80+1.9*s+.10*np.clip(puff,-1,1),.42,1.0)
Image.fromarray((np.dstack([s,s,s,np.clip(d*1.15,0,1)])*255).astype(np.uint8)).save(SITE+'/airship_clouds.webp',quality=88,method=6,exact=True)
a=np.concatenate([np.asarray(Image.open(f'/tmp/bld/smoke_{k}.png').resize((256,512),Image.LANCZOS)) for k in range(4)],1);Image.fromarray(a).save(SITE+'/airship_smoke.png');print([os.path.getsize(SITE+'/airship_%s.png'%n)//1024 for n in('clouds','smoke')])
for n,s in(('it','/tmp/bld/board_it.png'),('eu','/tmp/bld/board.png')):im=Image.open(s).convert('RGB');print(im.size);im.resize((1200,round(1200*im.height/im.width)),Image.LANCZOS).save(SITE+'/airship_map_%s.jpg'%n,quality=88)
