# Clouds that repeat without a seam (white = lit side, alpha = thickness) and four smoke columns side by side, for the live page.
# python weather.py [site folder]  ->  airship_clouds.webp, airship_smoke.png     smoke_K.png come from ../hotel-source/sky.py
import os,sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
SITE=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');N=2048;rng=np.random.default_rng(8)
f=np.hypot(np.fft.fftfreq(N)[:,None],np.fft.rfftfreq(N)[None])*N;f[0,0]=1
def cloud(beta,lo,hi=1e9):a=np.fft.irfft2(np.fft.rfft2(rng.standard_normal((N,N)))*f**(-beta/2)*(f>=lo)*np.exp(-(f/hi)**2),s=(N,N));return (a/a.std()).astype(np.float32)
big,puff=cloud(3.4,3,40),cloud(3.7,16);d=np.clip(.50*puff+1.0*big-1.35,0,None);d=1-np.exp(-2.4*d);d*=nd.gaussian_filter((d>.02).astype(np.float32),1.2,mode='wrap')
h=nd.gaussian_filter(d,3,mode='wrap')*.6+nd.gaussian_filter(d,9,mode='wrap')*1.4;s=h-np.roll(h,(-9,-7),(0,1));s=np.clip(.80+1.9*s+.10*np.clip(puff,-1,1),.42,1.0)
Image.fromarray((np.dstack([s,s,s,np.clip(d*1.15,0,1)])*255).astype(np.uint8)).save(SITE+'/airship_clouds.webp',quality=88,method=6,exact=True)
a=np.concatenate([np.asarray(Image.open(f'/tmp/bld/smoke_{k}.png').resize((256,512),Image.LANCZOS)) for k in range(4)],1);Image.fromarray(a).save(SITE+'/airship_smoke.png');print([os.path.getsize(SITE+'/airship_%s.png'%n)//1024 for n in('clouds','smoke')])
for n,s in(('it','/tmp/bld/board_it.png'),('eu','/tmp/bld/board.png')):im=Image.open(s).convert('RGB');print(im.size);im.resize((1200,round(1200*im.height/im.width)),Image.LANCZOS).save(SITE+'/airship_map_%s.jpg'%n,quality=88)
