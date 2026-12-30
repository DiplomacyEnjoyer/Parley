# Where the borders of both boards run on the real Earth, so that the page can set the right places on fire while a game is played.
# python borders.py [site folder]  ->  airship_italy.json, airship_europe.json: box, far and cells (degrees covered by the land pictures and by the picture of the spaces), towns {space: [lon, lat]}, edges [[space, space, lon, lat, lon, lat, ...]], and airship_cells_*.png (see cells)
import importlib,json,os,sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
from pyproj import Transformer
HERE=os.path.dirname(os.path.abspath(__file__));SITE=sys.argv[1] if len(sys.argv)>1 else HERE+'/..';sys.path.insert(0,HERE+'/../map-source');C=importlib.import_module('italy')
back=lambda lat,lon:Transformer.from_crs(f'+proj=laea +lat_0={lat} +lon_0={lon} +units=km +ellps=WGS84',4326,always_xy=True).transform
def axis(a,b,c,w,k):  # rules.py stretches the crowded north of Italy; this reads it backwards
    t=np.linspace(a,b,4000);d=1+k*np.exp(-((t-c)/w)**2);s=np.concatenate([[0],np.cumsum((d[1:]+d[:-1])/2)]);s/=s[-1];return lambda q:np.interp(q,s,t)
x0,x1,y0,y1=C.BOX;ix,iy=axis(x0,x1,-90.,250.,1.25),axis(-y1,-y0,-215.,205.,1.35)
ITALY=lambda u,v:back(*C.CENTER)(ix(u),-iy(v))
EUROPE=lambda u,v:back(52,14)(-2720+u*5100,2330-v*4660)
def make(board,where,out,box,far,gap,towns={},cells=None):
    prov=json.load(open(SITE+f'/{board}.json'))['prov'];a=np.asarray(Image.open(SITE+f'/{board}_data.png'))[...,0];h,w=a.shape;dry=np.array([False]+[not p['sea'] for p in prov]+[False]*(255-len(prov)));P={}
    for dy,dx in((0,1),(1,0)):
        A,B=a[:h-dy,:w-dx],a[dy:,dx:];y,x=np.nonzero((A!=B)&dry[A]&dry[B])
        for i,j,p,q in zip(A[y,x],B[y,x],x,y):P.setdefault((min(i,j),max(i,j)),[]).append((p/w,q/h))
    E=[]
    for (i,j),l in sorted(P.items()):
        lon,lat=where(*np.array(l).T);km=np.stack([lon*np.cos(np.radians(lat))*111,lat*111],1);keep=[]
        for n in np.random.default_rng(int(i)*99+int(j)).permutation(len(km)):
            if all(((km[n]-km[m])**2).sum()>gap*gap for m in keep):keep.append(n)
        if len(l)>3:E.append([prov[i-1]['c'],prov[j-1]['c']]+[round(float(z),3) for n in keep for z in(lon[n],lat[n])])
    T={p['c']:[round(float(z),3) for z in(towns[p['c']] if p['c'] in towns else where(np.array(p['u'][0]),np.array(p['u'][1])))] for p in prov if not p['sea']}
    json.dump(dict(box=box,far=far,cells=cells,towns=T,edges=E),open(SITE+'/'+out,'w'),separators=(',',':'));print(out,len(T),'towns',len(E),'borders',sum(len(e)//2-1 for e in E),'points',{k:T[k] for k in('ven','rom','par','con','nap','pal') if k in T})
def cells(board,back_,crs,out,box,k):  # which space lies where on the real Earth, for the fog of war: a grey picture, k points to a degree, its grey the space's number (the place in the board's list, from 1)
    prov=json.load(open(SITE+f'/{board}.json'))['prov'];a=np.asarray(Image.open(SITE+f'/{board}_data.png'))[...,0].copy();n=len(prov);h,w=a.shape
    a=a[tuple(nd.distance_transform_edt((a<1)|(a>n),return_distances=False,return_indices=True))]  # country that belongs to nobody goes with the nearest space
    W,H=round((box[1]-box[0])*k),round((box[3]-box[2])*k);lon,lat=np.meshgrid(box[0]+(np.arange(W)+.5)/k,box[3]-(np.arange(H)+.5)/k);u,v=back_(*Transformer.from_crs(4326,crs,always_xy=True).transform(lon,lat))
    c=a[np.clip((v*h).astype(int),0,h-1),np.clip((u*w).astype(int),0,w-1)];Image.fromarray(c.astype(np.uint8)).save(SITE+'/'+out,optimize=True);print(out,c.shape,os.path.getsize(SITE+'/'+out)//1024,'KB',len(np.unique(c)),'of',n,'spaces; missing:',[p['c'] for i,p in enumerate(prov) if i+1 not in c])
CELLS=dict(italy=(2,25,33,51,14),europe=(-20,56,24,72,5))  # degrees covered by the pictures of the spaces, and points to a degree
CITIES=dict(ank=(32.85,39.93),bel=(4.35,50.85),ber=(13.4,52.52),bre=(-4.3,48.35),bud=(19.05,47.5),bul=(23.32,42.7),con=(28.7,41.1),den=(12.4,55.65),edi=(-3.3,55.9),gre=(23.6,38.1),hol=(4.9,52.35),kie=(10.0,53.6),lon=(-.12,51.5),lvp=(-2.9,53.4),mar=(5.4,43.4),mos=(37.6,55.75),mun=(11.57,48.14),nap=(14.3,40.9),nwy=(10.75,59.95),par=(2.35,48.86),por=(-9.0,38.8),rom=(12.55,41.92),rum=(26.1,44.43),ser=(20.5,44.8),sev=(33.6,44.7),smy=(27.2,38.4),spa=(-3.7,40.4),stp=(30.4,59.9),swe=(18.0,59.35),tri=(13.9,45.7),tun=(10.1,36.75),ven=(12.2,45.6),vie=(16.35,48.2),war=(21.0,52.23),
  alb=(19.8,41.3),boh=(14.45,50.08),bur=(5.0,47.3),fin=(23.8,61.5),gal=(24.0,49.84),gas=(-.5,44.85),lvn=(24.2,56.9),naf=(3.1,36.6),pic=(2.3,49.9),pie=(7.7,45.05),pru=(20.5,54.6),ruh=(7.0,51.45),sil=(17.0,51.1),syr=(36.3,33.6),tus=(11.25,43.77),tyr=(11.4,47.25),ukr=(30.5,50.45),wal=(-3.3,51.6),yor=(-1.5,53.8),apu=(16.6,41.0),arm=(41.0,39.9),cly=(-4.3,55.85))  # the real cities
make('calm_italy',ITALY,'airship_italy.json',(6,21,36,48),(-5,30,34,55),17,C.SC,CELLS['italy'][:4]);make('calm',EUROPE,'airship_europe.json',(-12,42,33,67),(-40,70,20,80),62,CITIES,CELLS['europe'][:4])
laea=lambda lat,lon:f'+proj=laea +lat_0={lat} +lon_0={lon} +units=km +ellps=WGS84'
q=np.linspace(0,1,8000);px,py=ix(q),iy(q)
cells('calm_italy',lambda x,y:(np.interp(x,px,q),np.interp(-y,py,q)),laea(*C.CENTER),'airship_cells_italy.png',CELLS['italy'][:4],CELLS['italy'][4])
cells('calm',lambda x,y:((x+2720)/5100,(2330-y)/4660),laea(52,14),'airship_cells_europe.png',CELLS['europe'][:4],CELLS['europe'][4])
