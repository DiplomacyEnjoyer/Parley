# The war on the real Europe, drawn as the Diplomacy map: owners' colours over the real land, trenches on the borders, names cut into the ground.
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from pyproj import Transformer
from scipy import ndimage as nd
S='/tmp/w/site/';T=Transformer.from_crs(4326,"+proj=laea +lat_0=52 +lon_0=14 +units=km +ellps=WGS84",always_xy=True);BX=(-2720,2380,-2330,2330);W=3072;H=2808
P=json.load(open(S+'europe.json'))['prov'];ix={p['c']:i+1 for i,p in enumerate(P)};st=json.load(open('/tmp/bld/state.json'))
D=np.array(Image.open(S+'europe_data.png'))[...,0];_y,_x=np.mgrid[:D.shape[0],:D.shape[1]];D=D.copy();D[(D==255)&(_x<290)&(_y>680)&(_y<785)&(_x>140)]=ix['spa'];D[D==255]=0 # the south of Spain has no number of its own in the old map data
def up(i): # smooth, big version of the province map: vote between neighbours instead of blocky pixels
    return np.array(Image.fromarray(i).resize((W,H),Image.NEAREST))
I=up(D);I=nd.median_filter(I,7);base=(np.array(Image.open(S+'europe_color.jpg').resize((W,H),Image.LANCZOS)).astype(np.float32)/255)**2.2
col=dict(austria='#c8321f',england='#3b46d8',france='#2f9fe8',germany='#3c4048',italy='#2f9e45',russia='#9a78d0',turkey='#e09a1a');lin=lambda h:np.array([(int(h[i:i+2],16)/255)**2.2 for i in(1,3,5)],np.float32)
own=dict(austria='vie bud tri boh gal tyr',england='lon edi lvp cly yor wal',france='par bre mar pic bur gas',germany='ber kie mun ruh pru sil',italy='rom ven nap pie tus apu',russia='mos war stp sev ukr lvn fin',turkey='con ank smy arm syr');own={k:v.split()+st['gain'].get(k,[]) for k,v in own.items()}
C=np.zeros((256,3),np.float32);O=np.zeros(256,np.uint8);land=np.zeros(256,bool)
for p in P:land[ix[p['c']]]=not p.get('sea')
for k,(p,l) in enumerate(own.items()):
    for c in l:C[ix[c]]=lin(col[p]);O[ix[c]]=k+1
o=O[I];L=land[I]|(I==0);r=np.random.default_rng(3);nz=nd.gaussian_filter(r.random((H,W),np.float32),2.2);nz=(nz-nz.mean())/nz.std();n2=nd.zoom(r.random((H//24+2,W//24+2)).astype(np.float32),24,order=1)[:H,:W]
g=base@np.array([.3,.59,.11],np.float32);t=(o>0)[...,None];img=base*.9;tint=C[I]*(.35+2.6*g[...,None]);img=np.where(t,img*.42+tint*.52,img);img=np.where(~L[...,None]&(I>0)[...,None],np.array([.012,.045,.085],np.float32)*(1+.8*g[...,None])+base*.12,img)
def edge(a):e=np.zeros((H,W),bool);e[:-1]|=a[:-1]!=a[1:];e[:,:-1]|=a[:,:-1]!=a[:,1:];return e
own2=np.where(I>0,o.astype(int)*100+0,0);landp=nd.minimum_filter(L.astype(np.uint8),5)>0
pe=edge(I)&landp;fe=edge(o)&landp&(nd.maximum_filter(o,5)>0)&(nd.minimum_filter(np.where(o>0,o,99),5)<99);both=fe&(nd.minimum_filter(o,5)>0)
dp=nd.distance_transform_edt(~pe);df=nd.distance_transform_edt(~both)
tr=np.clip(1.6-np.abs(dp+nz*.5)/2.6,0,1)[...,None]*.75;img=img*(1-tr)+np.array([.035,.022,.014],np.float32)*tr
sc=np.exp(-((df+nz*2.5)/13)**2)[...,None]*.85;img=img*(1-sc)+np.array([.045,.030,.020],np.float32)*sc # no man's land
glow=np.zeros((H,W,3),np.float32);hot=(df<7)&(nz>1.25)&(n2>.35);hg=nd.gaussian_filter(hot.astype(np.float32),1.3)*2.2+nd.gaussian_filter(hot.astype(np.float32),7)*2.6;glow+=hg[...,None]*np.array([1,.32,.05],np.float32)
coast=np.exp(-(nd.distance_transform_edt(~edge(L))/2.0)**2)[...,None]*.5;img=img*(1-coast)+np.array([.62,.60,.50],np.float32)*coast
im=Image.new('L',(W,H));d=ImageDraw.Draw(im)
for p in P:
    if p.get('sea'):continue
    x,y,s=p['l'];sm=s<.0115;s=p['c'].upper() if sm else p['t'].upper();f=ImageFont.truetype('/tmp/bld/sign.ttf',int((34 if sm else 44)));d.multiline_text((x*W,y*H),s,font=f,fill=255,anchor='mm',align='center',spacing=2)
q=np.array(im).astype(np.float32)[...,None]/255*np.clip(.86+.12*nz,0,1)[...,None];sh=nd.shift(q,(3,3,0),order=0);img=img*(1-sh*.6);img=img*(1-q*.85)+np.array([.86,.82,.70],np.float32)*q*.85
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
for p in P:
    if p.get('s'):
        x,y=p['s'][0]*W,p['s'][1]*H;c=np.array([1,.72,.36],np.float32);x0,y0=int(x),int(y);w=slice(max(0,y0-40),y0+40),slice(max(0,x0-40),x0+40)
        for _ in range(34):dx,dy=r.normal(0,9,2);glow[w]+=(np.exp(-((xx[w]-x-dx)**2+(yy[w]-y-dy)**2)/2/1.5**2)*r.uniform(.5,1.6))[...,None]*c
        glow[w]+=(np.exp(-((xx[w]-x)**2+(yy[w]-y)**2)/2/12**2)*.35)[...,None]*c
L0,L1,B0,B1=-40,75,20,80;w=4096;h=int(w*60/115);lo,la=np.meshgrid(L0+(np.arange(w)+.5)/w*(L1-L0),B1-(np.arange(h)+.5)/h*(B1-B0));x,y=T.transform(lo,la);u=(x-BX[0])/(BX[1]-BX[0]);v=(BX[3]-y)/(BX[3]-BX[2]);co=[(v*H-.5).astype(np.float32),(u*W-.5).astype(np.float32)]
wp=lambda a:np.stack([nd.map_coordinates(a[...,i],co,order=1,mode='constant') for i in range(3)],-1);fd=np.clip(np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))/.09,0,1);fd=(fd*fd*(3-2*fd))[...,None]
A=np.concatenate([np.clip(wp(img),0,1)**(1/2.2),fd],-1);Image.fromarray((A*255+.5).astype(np.uint8)).save('/tmp/bld/war2.png');Image.fromarray((np.clip(wp(glow)*fd/3,0,1)**(1/2.2)*255).astype(np.uint8)).save('/tmp/bld/war2g.png')
dock=json.load(open('/tmp/bld/dock.json'));U=[]
for p,k,c in st['units']:
    q=dock[c] if k=='F' and c in dock else P[ix[c]-1]['u']+[-.35 if k=='A' else .35+1.5708];X=BX[0]+q[0]*5100;Y=BX[3]-q[1]*4660;a=T.transform(X,Y,direction='INVERSE')
    an=(pi:=3.14159265)/2-q[2] if k=='F' else .35;b=T.transform(X+60*np.cos(an),Y+60*np.sin(an),direction='INVERSE');U.append([p,k,c,a[0],a[1],b[0],b[1]])
B=[[*T.transform(BX[0]+q[0]*5100,BX[3]-q[1]*4660,direction='INVERSE')] for q in[P[ix[c]-1]['u'] for c in('bel','tyr','gal','rum','bur')]];json.dump({'u':U,'b':B},open('/tmp/bld/war2.json','w'))
Image.fromarray((np.clip(img+glow*.6,0,1)**(1/2.2)*255).astype(np.uint8)).resize((1536,1404),Image.LANCZOS).save('/tmp/bld/out/w2.png')
