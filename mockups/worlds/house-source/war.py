# Paints the state of a game over the real Europe: who holds what, front lines, battles and fleets. One small picture for the Earth in the station.
import json,re,numpy as np
from PIL import Image,ImageDraw
from pyproj import Transformer
from scipy import ndimage as nd
S='/tmp/w/site/';T=Transformer.from_crs(4326,"+proj=laea +lat_0=52 +lon_0=14 +units=km +ellps=WGS84",always_xy=True);BX=(-2720,2380,-2330,2330)
L0,L1,B0,B1=-40,75,20,80;W,H=3600,int(3600*60/115)
lo,la=np.meshgrid(L0+(np.arange(W)+.5)/W*(L1-L0),B1-(np.arange(H)+.5)/H*(B1-B0));x,y=T.transform(lo,la);u=(x-BX[0])/(BX[1]-BX[0]);v=(BX[3]-y)/(BX[3]-BX[2])
D=np.array(Image.open(S+'europe_data.png'))[...,0];h,w=D.shape;ok=(u>0)&(u<1)&(v>0)&(v<1);I=np.where(ok,D[np.clip((v*h).astype(int),0,h-1),np.clip((u*w).astype(int),0,w-1)],0)
P=json.load(open(S+'europe.json'))['prov'];ix={p['c']:i+1 for i,p in enumerate(P)}
col=dict(austria='#e2452f',england='#4a57ff',france='#33b4ff',germany='#c9d2dc',italy='#4fd45e',russia='#b98cff',turkey='#ffb52e')
own=dict(austria='vie bud tri boh gal tyr ser gre alb',england='lon edi lvp cly yor wal nwy',france='par bre mar pic bur gas spa por',germany='ber kie mun ruh pru sil den hol',italy='rom ven nap pie tus apu tun',russia='mos war stp sev ukr lvn fin swe rum',turkey='con ank smy arm syr bul')
C=np.zeros((256,3),np.float32);O=np.zeros(256,int)
for k,(p,l) in enumerate(own.items()):
    for c in l.split():C[ix[c]]=[(int(col[p][i:i+2],16)/255)**2.2 for i in(1,3,5)];O[ix[c]]=k+1
o=O[I];e=np.zeros((H,W),bool);e[:-1]|=(o[:-1]!=o[1:]);e[:,:-1]|=(o[:,:-1]!=o[:,1:]);e&=(o>0)|(nd.maximum_filter(o,3)>0);ed=nd.gaussian_filter(e.astype(np.float32),2.2)*3.2+nd.gaussian_filter(e.astype(np.float32),9)*2.2
c2=C[I]*(o>0)[...,None];g=np.stack([nd.gaussian_filter(c2[...,i],6) for i in range(3)],-1);inner=nd.distance_transform_edt(o>0);
out=c2*(.07+.40*np.exp(-inner/26))[...,None]+(g+.02)*np.clip(ed,0,2.2)[...,None]*1.5
def at(c):
    q=P[ix[c]-1]['u'];X=BX[0]+q[0]*(BX[1]-BX[0]);Y=BX[3]-q[1]*(BX[3]-BX[2]);a,b=T.transform(X,Y,direction='INVERSE');return (a-L0)/(L1-L0)*W,(B1-b)/(B1-B0)*H
fd=np.clip(np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))/.07,0,1);out*=(fd*fd*(3-2*fd))[...,None]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r=np.random.default_rng(4)
def blob(X,Y,s,c,k):
    q=int(s*5);x0,x1,y0,y1=max(0,int(X)-q),min(W,int(X)+q),max(0,int(Y)-q),min(H,int(Y)+q);d=(xx[y0:y1,x0:x1]-X)**2+(yy[y0:y1,x0:x1]-Y)**2;out[y0:y1,x0:x1]+=(np.exp(-d/2/s/s)*k)[...,None]*np.array(c,np.float32)
for c in('gal','bel','bla','tyr','rum'):
    X,Y=at(c);blob(X,Y,46,(1,.33,.06),1.3)
    for _ in range(26):blob(X+r.normal(0,34),Y+r.normal(0,24),r.uniform(2,6),(1,.75,.35),r.uniform(3,9))
im=Image.new('L',(W,H));dr=ImageDraw.Draw(im)
for a,b,p in(('nwg','nth','england'),('mao','eng','france'),('ion','aeg','italy'),('eas','aeg','turkey'),('bot','bal','russia'),('nao','iri','england')):
    A,Bq=np.array(at(a)),np.array(at(b));n=(Bq-A)/np.linalg.norm(Bq-A);m=np.array([-n[1],n[0]]);cc=[(int(col[p][i:i+2],16)/255)**2.2 for i in(1,3,5)]
    for k in range(3):
        s=A+m*(k-1)*30-n*(k%2)*26
        for t in np.linspace(0,1,26):blob(*(s+(Bq-A)*.55*t),2.2+1.6*(1-t),cc,.25+1.6*t*t)
        blob(*(s+(Bq-A)*.55),6,(1,.95,.85),5)
Image.fromarray((np.clip(out/4,0,1)**(1/2.2)*255+.5).astype(np.uint8)).save('/tmp/bld/war.png');Image.fromarray((np.clip(out/2.2,0,1)**(1/2.2)*255).astype(np.uint8)).resize((1200,626)).save('/tmp/bld/out/war_s.png')
