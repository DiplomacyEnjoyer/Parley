# All of Europe below the ship, for the Diplomacy map: airship_europe.jpg (12W..42E, 33..67N) and airship_far_eu.jpg (40W..70E, 20..80N), with the sea painted again as in land.py.
# Needs in /tmp/nasa4, all from NASA GIBS (WMS, epsg4326): e_<i>_<j>.jpg, layer Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual, 1999-12-01, 9 x 8.5 degrees at 1350 x 1275 px each,
# k_<i>_<j>.png, the same tiles of OSM_Land_Water_Map; far.jpg (BlueMarble_NextGeneration) and m_far.png (OSM_Land_Water_Map), 2750 x 1500 px.      python europe.py [site folder]
import os,sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
S='/tmp/nasa4/';SITE=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
rs=lambda a,w,h:np.asarray(Image.fromarray(a).resize((w,h),Image.BICUBIC))
def fbm(W,H,s,o=6,seed=0,g=.55):
    r=np.random.default_rng(seed);a=np.zeros((H,W),np.float32);w=1
    for k in range(o):a+=w*rs(r.random((int(H/s*2**k)+3,int(W/s*2**k)+3)).astype(np.float32),W,H);w*=g
    return (a-a.mean())/a.std()
def paint(full,wet,gain,q,reach,out,quality):  # q: work on the water at 1/q of the size
    H,W=wet.shape;w,h=W//q,H//q;d=np.minimum(nd.distance_transform_edt(wet[::q,::q])[:h,:w],400).astype(np.float32);n=fbm(w,h,300/q*4,6,3)
    shoal=np.exp(-d/(reach*(9+3*np.clip(n,-2,2))))[...,None];mid=np.exp(-d/(70*reach))[...,None];sea=np.array([.012,.040,.098],np.float32)*(1+.10*n[...,None])+mid*np.array([.004,.034,.050],np.float32)+shoal*np.array([.035,.125,.115],np.float32)
    a=np.empty((H,W,3),np.uint8);m=nd.gaussian_filter((~wet).astype(np.float32),.8)[...,None];sea=np.stack([rs(sea[...,i],W,H) for i in range(3)],-1)
    for y in range(0,H,512):
        s=slice(y,y+512);c=(full[s].astype(np.float32)/255)**2.2;l=(c@np.array([.3,.59,.11],np.float32))[...,None];c=np.clip((c*.82+l*.18)*np.array([1.12,1.0,1.05],np.float32)*gain,0,None);c=c/(1+.25*c);a[s]=np.clip(c*m[s]+sea[s]*(1-m[s]),0,1)**(1/2.2)*255+.5
    Image.fromarray(a).save(SITE+'/'+out,quality=quality);print(out,a.shape,os.path.getsize(SITE+'/'+out)//1024,'KB')
im=Image.new('RGB',(8100,5100));k=Image.new('L',(8100,5100))
for i in range(6):
    for j in range(4):at=(i*1350,(3-j)*1275);im.paste(Image.open(S+f'e_{i}_{j}.jpg'),at);k.paste(Image.open(S+f'k_{i}_{j}.png').convert('L'),at)
paint(np.asarray(im),np.asarray(k)>100,1.9,4,.45,'airship_europe.jpg',84)
paint(np.asarray(Image.open(S+'far.jpg').convert('RGB')),np.asarray(Image.open(S+'m_far.png').convert('L'))>100,2.6,1,.5,'airship_far_eu.jpg',84)
