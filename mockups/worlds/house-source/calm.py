import numpy as np,json,sys
from PIL import Image
from scipy import ndimage as nd
src='/home/user/Parley/mockups/worlds/europe';out='/tmp/w/site/calm'
m=json.load(open(src+'.json'));D=np.array(Image.open(src+'_data.png').convert('RGB'));I=D[...,0].astype(int).repeat(2,0).repeat(2,1);H0,W0=I.shape;print(I.shape,m['w'],m['h'])
hp=np.array(Image.open(src+'_height.png').convert('L')).astype(np.float32)/255
pr=m['prov'];sea=np.zeros(256,bool)
for i,p in enumerate(pr):sea[i+1]=bool(p['sea'])
ids=[i for i in np.unique(I) if i>0]
# 1. smooth land against sea first, then provinces inside each, so every line becomes a slow curve
def vote(cands,sig,mask=None):
    best=np.full(I.shape,-1.,np.float32);who=np.zeros(I.shape,np.uint8)
    for i in cands:
        ys,xs=np.where(I==i);pad=int(sig*4)+2;a,b,c,d=max(0,ys.min()-pad),ys.max()+pad,max(0,xs.min()-pad),xs.max()+pad
        g=nd.gaussian_filter((I[a:b,c:d]==i).astype(np.float32),sig,mode='nearest');q=best[a:b,c:d];k=g>q;q[k]=g[k];who[a:b,c:d][k]=i
    return who
edge=np.pad(I,0);landraw=~sea[I]&(I>0);f=nd.gaussian_filter(landraw.astype(np.float32),13,mode='nearest');land=f>.47;gx_,gy_=[int(v) for v in (.1862*I.shape[1],.8335*I.shape[0])];yy,xx=np.ogrid[:I.shape[0],:I.shape[1]];land&=((xx-gx_)**2/22**2+(yy-gy_)**2/13**2)>1
lab,n=nd.label(land);sz=nd.sum(land,lab,range(1,n+1));
for k,s in enumerate(sz):
    if s<3600:land[lab==k+1]=False
lab,n=nd.label(~land);sz=nd.sum(~land,lab,range(1,n+1))
for k,s in enumerate(sz):
    if s<3600:land[lab==k+1]=True
A=vote([i for i in ids if not sea[i]],14.);B=vote([i for i in ids if sea[i]],32.);N=np.where(land,A,B).astype(np.uint8)
far_=(land&(A==0));print('unassigned',far_.sum(),(~land&(B==0)).sum())
if (N==0).any():idx=nd.distance_transform_edt((N==0),return_distances=False,return_indices=True);N=N[tuple(idx)]
# drop stray crumbs of each province
for i in ids:
    lab,n=nd.label(N==i)
    if n>1:
        sz=nd.sum(N==i,lab,range(1,n+1))
        for k,s in enumerate(sz):
            if s<sz.max()*.02 and s<2800:N[lab==k+1]=0
if (N==0).any():
    for cls in(True,False):
        q=(N==0)&(land==cls)
        if q.any():bad=(N==0)|(land!=cls);idx=nd.distance_transform_edt(bad,return_distances=False,return_indices=True);N[q]=N[tuple(idx)][q]
N[(N==255)&(xx>.14*N.shape[1])&(xx<.28*N.shape[1])&(yy<.829*N.shape[0])&(yy>.72*N.shape[0])&land]=[i+1 for i,p in enumerate(pr) if p['c']=='spa'][0]
CI={p['c']:i+1 for i,p in enumerate(pr)}
print('south spain is',[(pr[N[int(.80*N.shape[0]),int(x*N.shape[1])]-1]['c'] if N[int(.80*N.shape[0]),int(x*N.shape[1])]!=255 else 'dead') for x in(.19,.21,.23,.245)],'small',[(p['c'],int((N==i+1).sum())) for i,p in enumerate(pr) if (N==i+1).sum()<9000])
def join(a,b,rad):
    A_=N==CI[a];B_=N==CI[b];d=nd.distance_transform_edt(~B_);d=np.where(A_,d,1e9);y,x=np.unravel_index(d.argmin(),d.shape);db_=nd.distance_transform_edt(~A_);db_=np.where(B_,db_,1e9);y2,x2=np.unravel_index(db_.argmin(),db_.shape);print(a,b,d.min())
    for t in np.linspace(0,1,12):
        cy,cx=y2+(y-y2)*t,x2+(x-x2)*t;k=((yy-cy)**2+(xx-cx)**2<rad*rad)&(land==(not sea[CI[b]]))&~A_&(N!=255);N[k]=CI[b]
join('bel','eng',26);join('lvp','nao',24);join('tus','pie',20)
bd=np.zeros(N.shape,bool);d1=N[:,1:]!=N[:,:-1];d0=N[1:]!=N[:-1];bd[:,1:]|=d1;bd[:,:-1]|=d1;bd[1:]|=d0;bd[:-1]|=d0
db=nd.distance_transform_edt(~bd)/2;dc=np.where(land,nd.distance_transform_edt(land),-nd.distance_transform_edt(~land)+0.)/2
db=nd.gaussian_filter(db,1.6);dc=nd.gaussian_filter(dc,2.)
Image.fromarray(np.stack([N,np.clip(db*5,0,255).astype(np.uint8),np.clip(dc*4+128,0,255).astype(np.uint8)],-1)[::2,::2]).save(out+'_data.png')
# 2. tiles: raised land with a rounded edge and a soft groove between spaces, a whisper of relief
h=np.array(Image.fromarray(hp*hp).resize((W0,H0),Image.BICUBIC));h=nd.gaussian_filter(h,18);h=h/np.percentile(h[land],99.5)
def rnd(x,w):t=np.clip(x/w,0,1);return np.sqrt(np.clip(1-(1-t)**2,0,1))
z=np.where(land,rnd(dc,9.)*15,0)-np.where(land,(1-rnd(db,6.))*5.5,0)*(dc>5)+np.where(land,np.clip(h,0,1.3)*20*rnd(dc,60.),0)
z-=np.where(~land,(1-np.exp(dc/70.))*0+(1-rnd(db,3.))*1.0,0);z=nd.gaussian_filter(z,1.6)
gy,gx=np.gradient(z,.5);n=np.stack([-gx,-gy,np.ones_like(z)*1.35],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);L=np.array([-.72,-.50,.62]);L/=np.linalg.norm(L)
sh=np.clip(n@L,0,None)/L[2]
occ=np.clip((nd.gaussian_filter(z,32)-z)/17.,0,1)*.42+np.clip((nd.gaussian_filter(z,10)-z)/8.,0,1)*.25
S=np.clip((.42+.58*sh)*(1-occ),0,1.6)/1.6
Image.fromarray((S*255).astype(np.uint8)).save(out+'_shade.png')
Image.fromarray((np.clip(z,0,60)/60*255).astype(np.uint8)).resize((512,int(512*H0/W0)),Image.LANCZOS).save(out+'_height.png')
# 3. label spots: the roomiest point of each smoothed space
W=W0
for i,p in enumerate(pr):
    k=N==i+1;e=np.where(k,np.minimum(db,400),0)
    ys,xs=np.where(k);p['area']=int(k.sum())
    if p['sea']:continue
json.dump(m,open(out+'.json','w'),separators=(',',':'))
prev=(S*1.6)[...,None]*np.where(land[...,None],np.array([.86,.80,.69]),np.array([.16,.34,.40]));Image.fromarray((np.clip(prev,0,1)*255).astype(np.uint8)).resize((1300,int(1300*H0/W0)),Image.LANCZOS).save('/tmp/bld/out/calm.jpg',quality=92)

import re
have=set();c=[p['c'] for p in pr]
for a,b in((N[1:],N[:-1]),(N[:,1:],N[:,:-1])):
    k=(a!=b)&(a<=len(c))&(b<=len(c));u,ct=np.unique(np.stack([a[k],b[k]],1),axis=0,return_counts=True);have|={frozenset((c[x-1],c[y-1])) for (x,y),t in zip(u,ct) if t>3}
import glob
f=[q for q in glob.glob('/home/user/Parley/third_party/njudge/*')+glob.glob('/home/user/Parley/third_party/**/standard.map',recursive=True)+glob.glob('/home/user/Parley/**/standard.map',recursive=True) if q.endswith('standard.map')];want=set()
al={}
for l in open(f[0],errors='ignore'):
    t=l.split()
    if len(t)>2 and t[0] in('AMMY','ARMY','LAND','WATER','COAST','PORT','AMMIES') or (len(t)>3 and t[0] in('LAND','WATER','COAST') ):
        a=t[1].lower()[:3]
        for z_ in t[t.index('ABUTS')+1:]:want.add(frozenset((a,z_.lower()[:3])))
C=set(c);want={w for w in want if len(w)==2 and w<=C};fm=lambda s:sorted('-'.join(sorted(x)) for x in s)
print(len(want),'missing',fm(want-have),'extra',fm(have-want))
