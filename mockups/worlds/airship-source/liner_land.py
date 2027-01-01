# The land under the liner airship: the sharp Italy picture of the game with a sparse, believable war on it (few fires, long thin smoke).
# python liner_land.py  ->  /tmp/bld/liner_it.jpg, liner_eu.jpg, liner_col.json          Setup as for ship.py
import json,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
H_=os.path.dirname(os.path.abspath(__file__));s=open(os.path.join(H_,'../hotel-source/sky.py')).read();exec(compile(s[:s.index('def europe():')],'sky.py','exec'));SITE=os.path.join(H_,'..')
lin=lambda f:(np.asarray(Image.open(os.path.join(SITE,f)).convert('RGB')).astype(np.float32)/255)**2.2
B=(6,21,36,48);a=lin('airship_italy.jpg');H,W=a.shape[:2];K=W/15
line=lambda P,n,k:[(P[int(t)][0]*(1-t%1)+P[min(len(P)-1,int(t)+1)][0]*(t%1)+rng.normal(0,k),P[int(t)][1]*(1-t%1)+P[min(len(P)-1,int(t)+1)][1]*(t%1)+rng.normal(0,k*.6)) for t in np.linspace(0,len(P)-1.001,n)]
front=line([(7.9,44.9),(9.4,45.5),(11.0,45.55),(12.6,45.95),(13.7,45.8)],12,.10)+line([(15.3,44.3),(16.6,43.6),(18.1,42.7)],6,.10)+[(9.75,44.2),(9.2,42.5),(8.9,41.0),(14.6,41.1),(13.2,42.9)]  # a front along the foot of the Alps, one behind the Dalmatian coast, and a few raids
fire=np.zeros((H,W),np.float32);smoke=np.zeros((H,W),np.float32)
def splat(A,x,y,s,w):
    q=int(3*s)+2;x0,y0=int(x),int(y)
    if q<x0<W-q and q<y0<H-q:A[y0-q:y0+q+1,x0-q:x0+q+1]+=w*np.exp(-((np.arange(-q,q+1)[None]-(x-x0))**2+(np.arange(-q,q+1)[:,None]-(y-y0))**2)/2/s**2)
for lo,la in front:
    x,y=(lo-B[0])*K,(B[3]-la)*K
    for _ in range(9):splat(fire,x+rng.normal(0,11),y+rng.normal(0,5),rng.uniform(.9,2.0),rng.uniform(.3,1.0))
    L=rng.uniform(260,480);an=rng.uniform(-.40,-.20)
    for k in range(110):f=k/110;splat(smoke,x+np.cos(an)*L*f+rng.normal(0,3+12*f),y+np.sin(an)*L*f+rng.normal(0,3+8*f),4+26*f**.8,.20*(1-f)**1.1)
smoke=1-np.exp(-1.1*smoke);yy,xx=np.mgrid[:H,:W];lo=B[0]+xx/K;la=B[3]-yy/K;clear=.45*np.exp(-(((lo-11.8)/2.6)**2+((la-44.8)/1.7)**2))
o=paint(a*1.12,smoke*.8,fire,33,clear-.10);save(o,'liner_it.jpg')
e=lin('airship_europe.jpg');h,w=e.shape[:2];z=np.zeros((h,w),np.float32);save(paint(e*1.12,z,z,21,-.1),'liner_eu.jpg');json.dump(front,open(O+'liner_col.json','w'))
