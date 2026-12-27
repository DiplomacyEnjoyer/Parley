# The land below the ship for the live page: a sharp, clean satellite picture without baked-in weather, and a second picture that says where the war is.
# Needs /tmp/nasa3/w_<lon>_<lat>.jpg: NASA GIBS, layer Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual, 1999-12-01, 3 x 3 degrees at 1536 px each, 6..21E 36..48N,
# and /tmp/nasa2/it.jpg and eu0/eu1.jpg (see ../hotel-source/sky.py).
# python land.py [site folder]  ->  airship_italy.jpg, airship_italy_war.png (red burnt, green fire, blue smoke), airship_italy.json (where the smoke stands), airship_far.jpg
import json,os,sys,numpy as np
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
# ---- the war: towns on fire, burnt country round them, front lines between the powers
w,h=3840,3072;px=lambda lo,la:((lo-B[0])/15*w,(B[3]-la)/12*h);fire=np.zeros((h,w),np.float32);burnt=np.zeros((h,w),np.float32);smoke=np.zeros((h,w),np.float32);dry=rs(land.astype(np.uint8)*255,w,h)>128
CITY=dict(bologna=(11.34,44.5),mantua=(10.79,45.16),brescia=(10.22,45.54),siena=(11.33,43.32),perugia=(12.39,43.11),pisa=(10.5,43.72),ferrara=(11.62,44.83),pavia=(9.16,45.18),aquila=(13.4,42.35),capua=(14.2,41.1),bari=(16.6,41.0),ancona=(13.35,43.5),rome=(12.55,41.92),salerno=(15.0,40.6),florence=(11.25,43.77),arezzo=(11.88,43.46),viterbo=(12.1,42.42),rieti=(12.86,42.4),foggia=(15.5,41.46),spoleto=(12.73,42.74),orvieto=(12.1,42.72),tivoli=(12.9,41.85),gaeta=(13.6,41.35),benevento=(14.8,41.13),urbino=(12.6,43.7),verona=(11.0,45.44),padua=(11.87,45.4),genoa=(8.95,44.45),lucera=(15.3,41.5))
FRONT=[((10.7,43.5),(11.3,43.35),(11.9,43.4),(12.3,43.15)),((12.0,42.75),(12.5,42.45),(13.0,42.35),(13.5,42.3)),((13.2,41.6),(13.8,41.45),(14.3,41.55),(14.8,41.35)),((10.2,45.4),(10.7,45.2),(11.2,45.1),(11.7,45.0)),((11.1,44.4),(11.7,44.25),(12.2,44.0),(12.6,43.8)),((15.2,41.3),(15.8,41.1),(16.4,40.9))]
def splat(A,x,y,s,v):
    q=int(3*s)+2;x0,y0=int(x),int(y)
    if q<x0<w-q and q<y0<h-q:A[y0-q:y0+q+1,x0-q:x0+q+1]+=v*np.exp(-((np.arange(-q,q+1)[None]-(x-x0))**2+(np.arange(-q,q+1)[:,None]-(y-y0))**2)/2/s**2)
pos=[]
def burn(x,y,big):
    if not(8<x<w-8 and 8<y<h-8) or not dry[int(y),int(x)]:return
    for _ in range(int(5+9*big)):splat(fire,x+rng.normal(0,3.2*big),y+rng.normal(0,2.6*big),rng.uniform(.6,1.4),rng.uniform(.5,1.5))
    splat(burnt,x,y,8*big+3,.9);splat(burnt,x+rng.normal(0,9),y+rng.normal(0,9),13*big+4,.5);L=rng.uniform(60,190)*big;an=rng.uniform(-.55,-.15)
    for k in range(40):f=k/40;splat(smoke,x+np.cos(an)*L*f+rng.normal(0,2+9*f),y+np.sin(an)*L*f+rng.normal(0,2+6*f),3+15*f**.8,.30*(1-f)**1.1)
    pos.append([round(B[0]+x/w*15,3),round(B[3]-y/h*12,3),round(big,2)])
for lo,la in CITY.values():
    x,y=px(lo,la);burn(x,y,1.5)
    for _ in range(4):burn(x+rng.normal(0,26),y+rng.normal(0,22),rng.uniform(.4,.9))
for F in FRONT:
    for p,q in zip(F,F[1:]):
        for t in np.linspace(0,1,7)[:-1]:x,y=px(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t);burn(x+rng.normal(0,7),y+rng.normal(0,7),rng.uniform(.3,.8))
n1,n2=fbm(w,h,60,6,1),fbm(w,h,14,4,2);burnt=np.clip(burnt*(.75+.35*n1+.25*n2),0,1);fire=np.clip(fire*np.clip(.7+.5*n2,.1,2),0,1.6)/1.6;smoke=(1-np.exp(-1.15*smoke))*np.clip(.72+.26*n1,0,1.2);dk=nd.gaussian_filter(dry.astype(np.float32),.8);out=np.stack([burnt*dk,fire*dk,np.clip(smoke,0,1)],-1)
Image.fromarray((out*255+.5).clip(0,255).astype(np.uint8)).save(SITE+'/airship_italy_war.png');json.dump(dict(box=B,smoke=pos),open(SITE+'/airship_italy.json','w'))
# the rest of Europe, for the far haze
f=Image.new('RGB',(5600,3360))  # -5..30E 34..55N at 160 px a degree
for n,l in(('eu0',-15),('eu1',20)):f.paste(Image.open(f'/tmp/nasa2/{n}.jpg'),(round((l+5)*160),round((55-62)*160)))
a=(np.asarray(f.resize((2800,1680),Image.LANCZOS)).astype(np.float32)/255)**2.2*2.5;l=(a@np.array([.3,.59,.11],np.float32))[...,None];Image.fromarray((np.clip(a*.85+l*.15,0,1)**(1/2.2)*255).astype(np.uint8)).save(SITE+'/airship_far.jpg',quality=86);print(len(pos),'fires',[os.path.getsize(SITE+'/'+n)//1024 for n in('airship_italy.jpg','airship_italy_war.png','airship_far.jpg')])
