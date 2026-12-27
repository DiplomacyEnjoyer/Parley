# The land below the ship over Italy for the live page: a sharp, clean satellite picture without baked-in weather. The war on it is made on the page (airship.js), from the game.
# Needs /tmp/nasa3/w_<lon>_<lat>.jpg: NASA GIBS, layer Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual, 1999-12-01, 3 x 3 degrees at 1536 px each, 6..21E 36..48N,
# and /tmp/nasa2/it.jpg and eu0/eu1.jpg (see ../hotel-source/sky.py).
# python land.py [site folder]  ->  airship_italy.jpg, airship_far.jpg   (all of Europe: europe.py; where the borders run: borders.py)
import os,sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
SITE=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');rng=np.random.default_rng(11);B=(6,21,36,48);W,H=7680,6144
rs=lambda a,w,h,m=Image.BICUBIC:np.asarray(Image.fromarray(a).resize((w,h),m))
def fbm(W,H,s,o=6,seed=0,g=.55):
    r=np.random.default_rng(seed);a=np.zeros((H,W),np.float32);w=1
    for k in range(o):a+=w*rs(r.random((int(H/s*2**k)+3,int(W/s*2**k)+3)).astype(np.float32),W,H);w*=g
    return (a-a.mean())/a.std()
im=Image.new('RGB',(W,H));[im.paste(Image.open(f'/tmp/nasa3/w_{x}_{y}.jpg'),((x-6)*512,(45-y)*512)) for x in range(6,21,3) for y in range(36,48,3)]
# sea: the satellite strips do not match over water, so the water is painted again: deep blue, turquoise near the shore
s4=np.asarray(im.resize((W//4,H//4),Image.LANCZOS)).astype(np.float32);bm=Image.open('/tmp/nasa2/it.jpg');k=bm.width/18;bm=np.asarray(bm.crop((round((B[0]-4)*k),round((49-B[3])*k),round((B[1]-4)*k),round((49-B[2])*k))).resize((W//4,H//4),Image.LANCZOS)).astype(np.float32)
wet4=nd.gaussian_filter(((bm[...,2]>bm[...,0]*1.25)).astype(np.float32),2)>.5
lab,n=nd.label(~wet4);sz=np.bincount(lab.ravel());wet4=~((sz>30)[lab]&~wet4)
full=np.asarray(im);r,g,b=(full[...,i].astype(np.int16) for i in range(3));blue=((b>r+6)&(b>=g-10)|(r+g+b<48));near=rs((nd.distance_transform_edt(~wet4)<5).astype(np.uint8)*255,W,H,Image.BILINEAR)>100;inner=rs((nd.distance_transform_edt(wet4)>5).astype(np.uint8)*255,W,H,Image.BILINEAR)>128
land=~((blue&near)|(inner&(blue|(r+g+b<120))));lab,n=nd.label(~land);sz=np.bincount(lab.ravel());land|=(sz<60)[lab];lab,n=nd.label(land);sz=np.bincount(lab.ravel());land&=~((sz<40)[lab]);del lab
d=np.minimum(nd.distance_transform_edt(~land[::4,::4]),400).astype(np.float32);n1=fbm(W//4,H//4,300,6,3);shoal=np.exp(-d/(9+3*np.clip(n1,-2,2)))[...,None];mid=np.exp(-d/70)[...,None]
sea=np.array([.012,.040,.098],np.float32)*(1+.10*n1[...,None])+mid*np.array([.004,.034,.050],np.float32)+shoal*np.array([.035,.125,.115],np.float32)
sea=np.stack([rs(sea[...,i],W,H) for i in range(3)],-1);m=nd.gaussian_filter(land.astype(np.float32),.8)[...,None]
a=(full.astype(np.float32)/255)**2.2;l=(a@np.array([.3,.59,.11],np.float32))[...,None];a=np.clip((a*.82+l*.18)*np.array([1.12,1.0,1.05],np.float32)*1.9,0,None);a=a/(1+.25*a);a=a*m+sea*(1-m)
Image.fromarray((np.clip(a,0,1)**(1/2.2)*255+.5).astype(np.uint8)).save(SITE+'/airship_italy.jpg',quality=88);Image.fromarray((np.clip(a,0,1)**(1/2.2)*255+.5).astype(np.uint8)).crop((2400,1300,4320,2380)).save('/tmp/land_crop.jpg')
# the rest of Europe, for the far haze
f=Image.new('RGB',(5600,3360))  # -5..30E 34..55N at 160 px a degree
for n,l in(('eu0',-15),('eu1',20)):f.paste(Image.open(f'/tmp/nasa2/{n}.jpg'),(round((l+5)*160),round((55-62)*160)))
a=(np.asarray(f.resize((2800,1680),Image.LANCZOS)).astype(np.float32)/255)**2.2*2.5;l=(a@np.array([.3,.59,.11],np.float32))[...,None];Image.fromarray((np.clip(a*.85+l*.15,0,1)**(1/2.2)*255).astype(np.uint8)).save(SITE+'/airship_far.jpg',quality=86);print([os.path.getsize(SITE+'/'+n)//1024 for n in('airship_italy.jpg','airship_far.jpg')])
