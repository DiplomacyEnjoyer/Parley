# The land as seen from an airship: sharper satellite pictures of Europe and of Italy, with smoke, fires and small clouds; and cut-out pictures of smoke columns.
# Needs in /tmp/nasa2 (NASA GIBS, BlueMarble_NextGeneration, public domain): it.jpg = 4..22E 35..49N at 4320x3360, eu0.jpg and eu1.jpg = -15..20E and 20..55E, 32..62N, each 5600x4800.
# Needs /tmp/bld/war_1.npz (from war3.py) and the Italy board's calm_italy.json, italy.json, calm_italy_data.png in /tmp/it.
# python sky.py  ->  /tmp/bld/sky_eu.jpg, sky_it.jpg, sky_*.json (where the smoke rises), board_it.png, units_it.json, smoke_K.png
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
O='/tmp/bld/';rng=np.random.default_rng(5)
rs=lambda a,w,h:np.asarray(Image.fromarray(a.astype(np.float32)).resize((w,h),Image.BICUBIC))
def fbm(W,H,sx,sy,o=6,seed=0,g=.55):
    r=np.random.default_rng(seed);a=np.zeros((H,W),np.float32);w=1
    for k in range(o):a+=w*rs(r.random((int(H/sy*2**k)+3,int(W/sx*2**k)+3)),W,H);w*=g
    return (a-a.mean())/a.std()
def grade(im):
    a=np.clip((np.asarray(im).astype(np.float32)/255)**2.2*2.7,0,1.2);l=(a@np.array([.3,.59,.11],np.float32))[...,None];a=a*.86+l*.14
    s=nd.gaussian_filter((a[...,2]>a[...,0]*1.15).astype(np.float32),1.2)[...,None];return a+s*np.array([.012,.045,.11],np.float32),s[...,0]
def paint(a,smoke,fire,seed,clear):  # smoke, fires, small clouds with their shadows
    H,W=smoke.shape;n1,n2=fbm(W,H,90,60,5,seed),fbm(W,H,420,300,6,seed+1)
    burnt=np.clip(nd.gaussian_filter(fire,5)*1.6+.25*nd.gaussian_filter(fire,22),0,1)*np.clip(.8+.4*n1,0,1);q=burnt[...,None]*.8;a=a*(1-q)+np.array([.035,.024,.018],np.float32)*q
    s=np.clip(smoke*(.62+.38*n1+.15*n2),0,1)[...,None]*.80;c=np.array([.20,.17,.15],np.float32)*(1+.22*n1[...,None]);a=a*(1-s)+np.clip(c,0,1)*s
    g=np.clip(fire*np.clip(1.1*n1+.2,0,2.2),0,3);h=nd.gaussian_filter(g,7)[...,None];g=g[...,None];a=a*(1-np.clip(g,0,1))+g*np.array([1.7,.55,.09],np.float32)+h*np.array([1.1,.28,.04],np.float32)*1.5
    k=np.clip((n2+.55*n1-1.35-clear)*1.5,0,1)**.8*.93;sh=nd.shift(k,(16,14),order=0)[...,None];k=k[...,None];a=a*(1-.5*sh*(1-k));return a*(1-k)+(.80+.10*np.clip(n1,-1,1))[...,None]*k
def save(a,f):Image.fromarray((np.clip(a,0,1)**(1/2.2)*255).astype(np.uint8)).save(O+f,quality=93)
def pick(fire,n,d,ll):  # where tall smoke columns stand
    f=nd.gaussian_filter(fire,6);o=np.argsort(f.ravel())[::-1][:60000:7];out=[]
    for i in o:
        y,x=divmod(int(i),fire.shape[1])
        if all((x-p)**2+(y-q)**2>d*d for p,q in out):out.append((x,y))
        if len(out)>=n:break
    H,W=fire.shape;return [[ll[0]+(x+.5)/W*(ll[1]-ll[0]),ll[3]-(y+.5)/H*(ll[3]-ll[2])] for x,y in out]
def europe():
    b=(-12,38,34,60);W,H=8000,4160;im=Image.new('RGB',(W,H))
    for f,l in(('eu0',-15),('eu1',20)):im.paste(Image.open(f'/tmp/nasa2/{f}.jpg'),(round((l-b[0])*160),round((b[3]-62)*160)))
    z=np.load(O+'war_1.npz');k=4096/115;j=1959/55;c=lambda n:np.clip(rs(z[n].astype(np.float32)[round((75-b[3])*j):round((75-b[2])*j),round((b[0]+40)*k):round((b[1]+40)*k)],W,H),0,4)
    a,_=grade(im);n=fbm(W,H,700,480,3,9);sm,fi=c('smoke'),c('fire');lo=np.linspace(b[0],b[1],W)[None];la=np.linspace(b[3],b[2],H)[:,None];clear=1.0*np.exp(-(((lo-15)/14)**2+((la-48)/5)**2))
    save(paint(a,sm*.8,fi,21,clear),'sky_eu.jpg');json.dump(pick(fi,46,120,b),open(O+'sky_eu.json','w'))
CITY=dict(bologna=(11.34,44.5),mantua=(10.79,45.16),brescia=(10.22,45.54),siena=(11.33,43.32),perugia=(12.39,43.11),pisa=(10.4,43.72),ferrara=(11.62,44.83),pavia=(9.16,45.18),aquila=(13.4,42.35),capua=(14.2,41.1),bari=(16.6,41.0),ancona=(13.4,43.55),rome=(12.6,41.95),salerno=(15.0,40.6))
def italy():
    b=(4,22,35,49);W,H=4320,3360;a,sea=grade(Image.open('/tmp/nasa2/it.jpg'));fire=np.zeros((H,W),np.float32);smoke=np.zeros((H,W),np.float32);yy,xx=np.mgrid[:H,:W]
    def splat(A,x,y,s,w):
        q=int(3*s)+2;x0,y0=int(x),int(y)
        if q<x0<W-q and q<y0<H-q:A[y0-q:y0+q+1,x0-q:x0+q+1]+=w*np.exp(-((np.arange(-q,q+1)[None]-(x-x0))**2+(np.arange(-q,q+1)[:,None]-(y-y0))**2)/2/s**2)
    pos=[]
    for i,(lo,la) in enumerate(CITY.values()):
        for t in range(3 if i<9 else 2):
            x,y=(lo-4)*240+rng.normal(0,34)*(t>0),(49-la)*240+rng.normal(0,28)*(t>0)
            for _ in range(16):splat(fire,x+rng.normal(0,9),y+rng.normal(0,7),rng.uniform(1.2,3.2),rng.uniform(.4,1.3))
            L=rng.uniform(170,420);an=rng.uniform(-.45,-.15)
            for k in range(90):f=k/90;splat(smoke,x+np.cos(an)*L*f+rng.normal(0,5+18*f),y+np.sin(an)*L*f+rng.normal(0,4+12*f),6+30*f**.8,.34*(1-f)**1.1)
            if t<2:pos.append([4+x/240,49-y/240])
    smoke=1-np.exp(-1.2*smoke);fire*=(1-sea);lo=4+xx/240;la=49-yy/240;clear=.9*np.exp(-(((lo-12.5)/4)**2+((la-43)/3)**2));save(paint(a,smoke*.85,fire,33,clear),'sky_it.jpg');json.dump(pos,open(O+'sky_it.json','w'))
def board_it():  # the flat Italy board with its powers' colours
    P=json.load(open('/tmp/it/calm_italy.json'))['prov'];own={p['c']:p.get('o') for p in json.load(open('/tmp/it/italy.json'))['prov']};I=np.array(Image.open('/tmp/it/calm_italy_data.png'))[...,0];H,W=I.shape
    COL=dict(florence='#c4323c',venice='#e59a2c',milan='#86b545',papacy='#f4eedf',naples='#5b86c4',austria='#8a8f98',france='#6a6fc0',turks='#4f9c86');hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)]);C=np.full((256,3),(206,196,172),np.uint8)
    for i,p in enumerate(P):
        if p['sea']:C[i+1]=(58,96,112)
        elif own.get(p['c']):C[i+1]=hx(COL[own[p['c']]])*.78+np.array((235,228,212))*.22
    a=C[I].astype(np.float32);e=np.zeros(I.shape,bool);e[1:]|=I[1:]!=I[:-1];e[:,1:]|=I[:,1:]!=I[:,:-1];k=np.clip(nd.gaussian_filter(e.astype(np.float32),1.3)*3,0,1)[...,None]*.75;im=Image.fromarray((a*(1-k)+np.array([244,238,224])*k).astype(np.uint8));d=ImageDraw.Draw(im)
    for p in P:x,y,s=p['l'];d.multiline_text((x*W,y*H),p['t'],font=ImageFont.truetype(O+'sign.ttf',30 if p['sea'] else 22),fill=(250,246,236) if p['sea'] else (40,38,40),anchor='mm',align='center')
    im.save(O+'board_it.png');json.dump([[own[p['c']],p['u'],p['c']] for p in P if own.get(p['c'])],open(O+'units_it.json','w'))
def smoke(k):  # a column of smoke that rises, leans with the wind and spreads
    W,H=512,1024;r=np.random.default_rng(k);A=np.zeros((H,W),np.float32);S=np.zeros((H,W),np.float32);yy,xx=np.mgrid[:H,:W].astype(np.float32)
    for i in range(230):
        t=(i/230)**.9;x=120+230*t**1.7+r.normal(0,4+26*t);y=H-20-(H-130)*t**.85+r.normal(0,4+20*t);q=7+58*t**.8*r.uniform(.6,1.15);d=((xx-x)**2+(yy-y)**2)/q**2;m=np.clip(1-d,0,1);f=(1-t)**.45*.55;l=.5+.5*np.clip((-(xx-x)*.75-(yy-y)*.65)/q,-1,1);S=S*(1-m*f)+l*m*f;A=A*(1-m*f)+m*f
    n=fbm(W,H,70,70,6,k);A=np.clip(A*(1.0+.30*n)-.06,0,1)*np.clip((yy-10)/160,0,1)*np.clip((W-10-xx)/70,0,1);v=.07+.34*(S/np.maximum(A,.05)).clip(0,1)*(.9+.12*n);im=np.dstack([v*1.02,v*.95,v*.90,A]);im[...,:3]=np.clip(im[...,:3],0,1)**(1/2.2);Image.fromarray((im*255).clip(0,255).astype(np.uint8)).save(O+f'smoke_{k}.png')
if __name__=='__main__':
    import multiprocessing as mp
    J=[(europe,()),(italy,()),(board_it,())]+[(smoke,(k,)) for k in range(4)]
    with mp.get_context('fork').Pool(4) as p:[q.get() for q in [p.apply_async(f,a) for f,a in J]]
