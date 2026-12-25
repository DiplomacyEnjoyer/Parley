import sys,importlib,numpy as np,json,shapefile,base64,io
from PIL import Image,ImageDraw
from pyproj import Transformer
from shapely.geometry import shape
from scipy import ndimage as nd
C=importlib.import_module(sys.argv[1]);out=sys.argv[2]
A=np.load(C.NAME+'_ids.npy');J=json.load(open(C.NAME+'_ids.json'));codes=J['codes'];H,W=A.shape
crs=f"+proj=laea +lat_0={C.CENTER[0]} +lon_0={C.CENTER[1]} +units=km +ellps=WGS84"
T=Transformer.from_crs(4326,crs,always_xy=True);I=Transformer.from_crs(crs,4326,always_xy=True)
x0,x1,y0,y1=C.BOX;k=W/(x1-x0)
X,Y=np.meshgrid(x0+(np.arange(W)+.5)/k,y1-(np.arange(H)+.5)/k)
lo,la=I.transform(X,Y)
dem=np.load('dem.npy',mmap_mode='r')
E=nd.map_coordinates(np.asarray(dem,'f4'),[(82-la)*60-.5,(lo+60)*60-.5],order=1,mode='nearest')
idx={c:i+1 for i,c in enumerate(codes)};seaids=[idx[c] for c in C.SEA]
sea=np.isin(A,seaids);land=~sea
# drop inner specks: islands under 14px vanish into sea look only for distance fields
dl=nd.distance_transform_edt(land);ds=nd.distance_transform_edt(sea);cd=(dl-ds)
u=W/2048
# height: carved relief
g=lambda a,s:nd.gaussian_filter(a,s*u)
el=np.where(land,np.maximum(E,0),0).astype('f4')
VS=getattr(C,'VS',3400.)
h=np.power(np.clip(g(el,1.2)/VS,0,1.25),.72)
hs=np.power(np.clip(g(el,3)/VS,0,1.25),.72)
bev=np.clip(cd/(5*u),0,1);bev=bev*bev*(3-2*bev)
hh=(h*.8+hs*.2)*np.clip(cd/(9*u),0,1)
# stepped sea floor, like stacked charts
dep=np.where(sea,np.maximum(-E,0),0).astype('f4');dep=g(dep,5)
lev=np.array(getattr(C,'LEV',[60,150,400,1200,2600]));st=(dep[...,None]>lev).sum(-1)
near=np.clip(1-ds/(7*u),0,1)
sf=-(st+1.0)
# hillshade, several lights, light from the upper left
def shade(z,zf,az,al):
    gy,gx=np.gradient(z);gx,gy=gx*zf,gy*zf
    n=np.sqrt(gx*gx+gy*gy+1);a=np.radians(az);l=np.radians(al)
    return (-gx*np.cos(a)*np.cos(l)-gy*np.sin(a)*np.cos(l)+np.sin(l))/n
zl=(hh*60+bev*4)*u
S=.6*shade(zl,.9,225,45)+.25*shade(zl,.9,270,40)+.15*shade(zl,.9,180,50)
occ=np.clip((g(zl,7)-zl)/(6*u),-1,1)
rng=np.random.RandomState(7)
nz=lambda s:(lambda q:(q-q.mean())/q.std())(nd.zoom(nd.gaussian_filter(rng.randn(H//4,W//4).astype('f4'),s),(4,4),order=1)[:H,:W])
n1=nz(2);n2=nz(14)
grain=nd.zoom(nd.gaussian_filter(rng.randn(H//2,W//2).astype('f4'),(.6,26)),(2,2),order=1)[:H,:W];grain/=grain.std()
def ramp(v,ps):
    xs=[p[0] for p in ps];return np.stack([np.interp(v,xs,[p[1][i] for p in ps]) for i in range(3)],-1)
# land: warm carved stone and limewood; valleys mossy, uplands ochre, summits chalk
rl=ramp(hs+.02*n2,getattr(C,'RAMP',[(0,(150,146,104)),(.12,(168,158,112)),(.28,(186,162,116)),(.48,(176,138,100)),(.68,(196,172,146)),(.85,(236,230,218)),(1.2,(252,250,246))]))
north=np.clip((la-60)/9,0,1)[...,None];rl=rl*(1-.35*north)+np.array([196,200,190])*.35*north
rl*=(.42+.9*np.clip(S,0,1.2))[...,None];rl*=(1-.33*np.clip(occ,0,1)+.12*np.clip(-occ,0,1))[...,None]
rl*=(1+.022*n1+.03*grain)[...,None]
# sea
cs=np.array(getattr(C,'SEAC',[(74,146,146),(52,122,130),(36,98,112),(26,78,96),(19,60,80),(13,45,65)]),'f4')
rs=cs[np.clip(st,0,5)]
stf=st.astype('f4');edge=shade(-g(stf,1.1)*4*u,1.3,225,45)-np.sin(np.radians(45))
rs=rs*(1+.55*np.clip(edge,-.6,.8))[...,None]*(1+.03*n1+.045*grain)[...,None]
rs*=(1-.38*np.exp(-ds/(6*u)))[...,None]          # shadow under the coast cliffs
R=np.where(land[...,None],rl,rs)
# rivers and lakes
riv=Image.new('L',(W*2,H*2),0);D=ImageDraw.Draw(riv)
def P(c):
    c=np.asarray(c,float)[:,:2];x,y=T.transform(c[:,0],c[:,1]);return list(zip(((x-x0)*k*2).tolist(),((y1-y)*k*2).tolist()))
bx=lambda b:not(b[2]<-40 or b[0]>75 or b[1]<24)
for sr in shapefile.Reader('ne_10m_rivers_lake_centerlines/ne_10m_rivers_lake_centerlines').iterShapeRecords():
    q=sr.record['scalerank']
    if q<=getattr(C,'RIV',6) and len(sr.shape.points)>1 and bx(sr.shape.bbox):
        gg=shape(sr.shape.__geo_interface__)
        for l in(gg.geoms if hasattr(gg,'geoms') else [gg]):D.line(P(l.coords),fill=255,width=max(2,int((5.2-q*.45)*u*C.__dict__.get('RW',1))))
lk=Image.new('L',(W*2,H*2),0);D=ImageDraw.Draw(lk)
for sr in shapefile.Reader('ne_10m_lakes/ne_10m_lakes').iterShapeRecords():
    if sr.record['scalerank']<=5 and bx(sr.shape.bbox):
        gg=shape(sr.shape.__geo_interface__)
        for p in(gg.geoms if hasattr(gg,'geoms') else [gg]):D.polygon(P(p.exterior.coords),fill=255)
rv=np.asarray(riv.resize((W,H),Image.LANCZOS),'f4')/255*land*.8;lk=np.asarray(lk.resize((W,H),Image.LANCZOS),'f4')/255*land
m=np.maximum(rv,lk)[...,None];R=R*(1-m)+np.array([58,112,122])*m
Image.fromarray(np.clip(R,0,255).astype('u1')).save(out+'_color.jpg',quality=86,subsampling=0)
# data map at half size: id, border distance, coast distance
sid=A[1::2,1::2]
b=np.zeros_like(A,bool);b[1:]|=A[1:]!=A[:-1];b[:-1]|=A[1:]!=A[:-1];b[:,1:]|=A[:,1:]!=A[:,:-1];b[:,:-1]|=A[:,1:]!=A[:,:-1]
bd=nd.distance_transform_edt(~b);bd=g(bd,.8)
hf=lambda a:a[:H//2*2,:W//2*2].reshape(H//2,2,W//2,2).mean((1,3))
G=np.clip(hf(bd)/u*5,0,255);B=np.clip(127.5+hf(cd)/u*4,0,255)
Image.fromarray(np.dstack([sid,G.astype('u1'),B.astype('u1')])).save(out+'_data.png')
hm=(hh+bev*.10)/1.3
hq=np.asarray(Image.fromarray(hm.astype('f4')).resize((512,int(round(512*H/W))),Image.BOX))
Image.fromarray(np.clip(np.sqrt(np.clip(hq,0,1))*255,0,255).astype('u1')).save(out+'_height.png')
# placement of names, towns and pieces
meta=dict(w=W,h=H,prov=[],name=C.NAME)
from PIL import ImageFont
def pt(c):
    x,y=T.transform(*c);return (x-x0)*k,(y1-y)*k
f=4;As=A[f//2::f,f//2::f];hS,wS=As.shape
yy,xx=np.mgrid[0:hS,0:wS]
for c in codes:
    m=As==idx[c]; pad=np.pad(m,1);d=nd.distance_transform_edt(pad)[1:-1,1:-1]
    isSea=c in C.SEA;full=C.FULL[c]
    lb,n=nd.label(m);
    if n>1:
        sz=nd.sum(m,lb,range(1,n+1));mm=lb==1+np.argmax(sz);d=d*mm;m2=mm
    else:m2=m
    e=dict(c=c,n=full,sea=int(isSea));sc=None
    if c in C.SC:
        sc=pt(C.SC[c]);sx,sy=int(np.clip(sc[0]/f,0,wS-1)),int(np.clip(sc[1]/f,0,hS-1))
        if not m[sy,sx] or d[sy,sx]<2.5:
            q=np.where(d>=min(2.5,d.max()*.7),np.hypot(yy-sy,xx-sx),1e9);sy,sx=np.unravel_index(q.argmin(),q.shape)
        e['s']=[round(float(sx*f/W),4),round(float(sy*f/H),4)]
    dd=d.copy()
    r0=9*u*4/f
    if sc is not None: dd=np.minimum(dd,np.hypot(yy-sy,xx-sx)*1.0)
    # label size: widest run that fits
    words=[full] if len(full)<9 or ' ' not in full else [full,*({full.replace(' ','\n',1)})]
    best=None
    M=int(26*u/f)+1;m2=m2.copy();m2[:M]=0;m2[-M:]=0;m2[:,:M]=0;m2[:,-M:]=0
    integ=np.pad((~m2).cumsum(0).cumsum(1),((1,0),(1,0)))
    for size in np.arange(15 if isSea else 12.5,5.0,-.5)*u*4/f*1.0:
        for tx in words:
            L=tx.split('\n');wd=int(max(map(len,L))*size*.56);ht=int(size*1.05*len(L))
            if wd>=wS or ht>=hS:continue
            bad=integ[ht:,wd:]-integ[:-ht,wd:]-integ[ht:,:-wd]+integ[:-ht,:-wd]
            cy,cx=np.mgrid[0:bad.shape[0],0:bad.shape[1]];cy=cy+ht/2;cx=cx+wd/2
            ok=bad<=wd*ht*(.0 if size>7 else .08)
            if sc is not None: ok&=(np.abs(cx-sx)>wd/2+3*u)|(np.abs(cy-sy)>ht/2+3*u)
            if ok.any():
                # leave the largest clearing for the piece
                iy,ix=np.where(ok);score=[]
                for j in range(0,len(iy),max(1,len(iy)//160)):
                    a,b2=cy[iy[j],ix[j]],cx[iy[j],ix[j]]
                    q=np.minimum(dd,np.maximum(np.abs(xx-b2)-wd/2,np.abs(yy-a)-ht/2));score.append((q.max(),a,b2,np.unravel_index(q.argmax(),q.shape)))
                s=max(score,key=lambda t:t[0])
                if best is None or s[0]*2+size>best[0]: best=(s[0]*2+size,size,tx,s)
        if best and best[3][0]>=r0 : break
    if best is None:
        q=np.unravel_index(dd.argmax(),d.shape);best=(0,5.5*u,c.capitalize(),(0,min(hS-4,q[0]+7*u),q[1],q))
    _,size,tx,(r,a,b2,q)=best
    e['l']=[round(float(b2*f/W),4),round(float(a*f/H),4),round(float(size*f/W),5)];e['t']=tx
    e['u']=[round(float(q[1]*f/W),4),round(float(q[0]*f/H),4)];e['r']=round(float(r*f/W),4)
    if c in C.SC:
        e['o']=next((p for p,v in C.P.items() if c in v),'')
    meta['prov'].append(e)
json.dump(meta,open(out+'.json','w'),separators=(',',':'),ensure_ascii=False)
print(min((p['r'],p['c']) for p in meta['prov']),[p['c'] for p in meta['prov'] if p['l'][2]*2048<24])
