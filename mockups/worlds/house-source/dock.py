# Where a fleet docks when it stands in a land province: in the water, along a straight stretch of that province's own coast, clear of names and towns.
import json,sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
BASE=(sys.argv+['calm'])[1];S='/tmp/w/site/';D=np.array(Image.open(S+BASE+'_data.png'))[...,0];H,W=D.shape;J=json.load(open(S+BASE+'.json'));P=J['prov'];ix={p['c']:i+1 for i,p in enumerate(P)};code={i+1:p['c'] for i,p in enumerate(P)}
sea=np.isin(D,[ix[p['c']] for p in P if p.get('sea')]);only={'kie':['hel','nth'],'stp':['bot'],'spa':['mao'],'bul':['bla'],'den':['bal','ska','hel','nth']}
block=np.zeros((H,W),np.float32)
for p in P:
    x,y,s=p['l'];ls=p['t'].split('\n');w=max(map(len,ls))*s*.36*1.0;h=len(ls)*s*.75
    if not p.get('sea') and s<.0112:w=3*.0104*.36
    yy0,yy1,xx0,xx1=int((y*1-h)*H),int((y+h)*H),int((x-w)*W),int((x+w)*W);block[max(0,yy0):yy1,max(0,xx0):xx1]=1
    if p.get('s'):x,y=p['s'];Y,X=np.ogrid[:H,:W];block[(X-x*W)**2+(Y-y*H)**2<9**2]=1
    if p.get('sea') and 'u' in p:x,y=p['u'];block[max(0,int(y*H)-12):int(y*H)+12,max(0,int(x*W)-20):int(x*W)+20]=np.maximum(block[max(0,int(y*H)-12):int(y*H)+12,max(0,int(x*W)-20):int(x*W)+20],.5)
K=1.072 if BASE=='calm' else .86
a,b=.076*K/3.4*W,.026*K/3.4*W # half length and half width of the ship's foot, in pixels
g=np.mgrid[-26:27,-26:27];out={}
used=np.zeros((H,W),np.float32)
for p in sorted(P,key=lambda p:(D==ix[p['c']]).sum()):
    if p.get('sea'):continue
    m=D==ix[p['c']];d,(iy,ix_)=nd.distance_transform_edt(~m,return_indices=True);ok=sea&(d>b*.9)&(d<(a*1.2 if p['c'] in('kie','stp') else b*1.6))
    if BASE!='calm':near=nd.binary_dilation(m,np.ones((3,3)));t=np.bincount(D[near&sea],minlength=256);ok&=np.isin(D,np.where(t>=12)[0]) # only in a sea the province really touches
    if p['c'] in only:ok&=np.isin(D,[ix[c] for c in only[p['c']] if c in ix])
    c=np.argwhere(ok)
    if len(c)<12:continue
    land=~sea;best=None;ref=np.array(p.get('s') or p['u'][:2])*[W,H];u=np.array(p['u'][:2])*[W,H]
    for y,x in c[::max(1,len(c)//500)]:
        if not(27<x<W-27 and 27<y<H-27):continue
        ny,nx=iy[y,x]-y,ix_[y,x]-x;L=np.hypot(nx,ny)+1e-6;nx,ny=nx/L,ny/L;w=slice(y-26,y+27),slice(x-26,x+27)
        for da in np.radians([-30,-20,-10,0,10,20,30]+([-90,-75,-60,-45,45,60,75,90] if p['c'] in('kie','stp') else [])):
            q=np.arctan2(ny,nx)+da;ux,uy=np.cos(q),np.sin(q) # towards the land
            al=g[1]*-uy+g[0]*ux;ac=g[1]*ux+g[0]*uy;e=(al/a)**2+(ac/b)**2<1;n=e.sum();t=(np.abs(al)<a*.6)&(ac>b)&(ac<b+5)
            s=.02*max(0,d[y,x]-b*1.15)+3.2*land[w][e].sum()/n+2.2*block[w][e].mean()+5*used[w][e].mean()-2.0*(m[w][t].mean())+1.5*((land&~m)[w][t].mean())+.0042*min(np.hypot(x-ref[0],y-ref[1]),np.hypot(x-u[0],y-u[1]))+.1*abs(da)
            if best is None or s<best[0]:best=(s,x,y,q,land[w][e].mean(),code.get(int(D[y,x])))
    if best:s,x,y,q,l,c_=best;al=g[1]*-np.sin(q)+g[0]*np.cos(q);ac=g[1]*np.cos(q)+g[0]*np.sin(q);used[y-26:y+27,x-26:x+27]=np.maximum(used[y-26:y+27,x-26:x+27],(al/a/1.1)**2+(ac/b/1.4)**2<1);out[p['c']]=[round(x/W,4),round(y/H,4),round(float(q),3)];print(p['c'],c_,round(s,2),'land under',round(float(l),2),end=' | ')
out={k:v for k,v in out.items() if k not in('tyr',)};json.dump(out,open(f'/tmp/bld/dock_{BASE}.json','w'));print(len(out))
