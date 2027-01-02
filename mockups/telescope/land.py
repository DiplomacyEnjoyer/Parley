# The land as the lookout's telescope shows it: NASA's Blue Marble (GIBS, public domain) in squares of 5 degrees, 160 points to a degree, and the city lights (VIIRS Black Marble 2016) in one small picture.
# Needs /tmp/nasa2/eu0.jpg, eu1.jpg, n0.jpg, n1.jpg (62 to 72 N, 5600 x 1600) and /tmp/nasa/nlt.jpg (addresses: ../worlds/hotel-source/README.md, ../worlds/hotel-source/sky.py).  python land.py  ->  land/<lon>_<lat>.jpg (its north-western corner), land/lights.jpg, places.json
import json,numpy as np
from PIL import Image
from scipy import ndimage as nd
W='../worlds/';O='land/'
def grade(a):  # as in earthview.py: brighter land, quiet dark-blue sea
    a=np.clip(a*2.7,0,1.2);l=(a@np.array([.3,.59,.11],np.float32))[...,None];a=a*.9+l*.10;s=nd.gaussian_filter((a[...,2]>a[...,0]*1.15).astype(np.float32),1.2);return a*(1-.75*s[...,None])+s[...,None]*np.array([.010,.040,.095],np.float32)
n=0
for f,l0,top,rows in(('eu0',-15,62,6),('eu1',20,62,6),('n0',-15,72,2),('n1',20,72,2)):
    im=Image.open(f'/tmp/nasa2/{f}.jpg').convert('RGB');a=grade((np.asarray(im).astype(np.float32)/255)**2.2);a=a+.55*(a-nd.gaussian_filter(a,(1.6,1.6,0)))   # a little sharper
    a=(np.clip(a,0,1)**(1/2.2)*255).astype(np.uint8)
    for i in range(7):
        for j in range(rows):
            lo=l0+5*i
            if lo>=45:continue
            b=Image.fromarray(a[j*800:j*800+800,i*800:i*800+800]);b.save(f'{O}{lo}_{top-5*j}.jpg',quality=80);n+=1
Image.open('/tmp/nasa/nlt.jpg').convert('L').save(O+'lights.jpg',quality=82)   # the same service, 15 W to 45 E, 72 to 32 N
t=json.load(open(W+'wheel_war.json'))['europe']['towns'];c=np.array(Image.open(W+'airship_cells_europe.png'));x0,x1,y0,y1=json.load(open(W+'airship_europe.json'))['cells'];P=json.load(open(W+'calm_floor.json'));P=P.get('prov',P);out={}
print(c.shape,np.unique(c)[:5],np.unique(c)[-5:],len(P))
for i,p in enumerate(P):
    k=p['c']
    if k in t:out[k]=[*t[k],p['t'].replace('\n',' ')];continue
    best=None
    for v in(i+1,):
        m=c==v
        if m.any():d=nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1];j,q=np.unravel_index(d.argmax(),d.shape);best=[round(x0+(q+.5)/c.shape[1]*(x1-x0),2),round(y1-(j+.5)/c.shape[0]*(y1-y0),2)]
    if best:out[k]=[*best,p['t'].replace('\n',' ')]
BY=dict(mao=(-10.6,38),nao=(-10.6,56),eas=(29.5,34.6),ion=(18.6,37),bar=(36,70),nwg=(3,66),eng=(-1.5,50.1),adr=(16.0,42.4),hel=(7.4,54.4),ska=(10.3,57.7),bla=(33.9,43.2),sev=(33.6,45.1),lyo=(5.5,42.3))
for k,(a,b) in BY.items():out[k][:2]=[a,b]   # chosen by hand, so that the picture has something to show and never leaves the squares
for k,v in dict(bot='Gulf of Bothnia',alb='Albania',bel='Belgium',con='Constantinople',den='Denmark',edi='Edinburgh',hol='Holland',lvp='Liverpool',por='Portugal',tus='Tuscany',yor='Yorkshire').items():out[k][2]=v
# where a fleet lies when it is in a land with a coast: on the water before it, by hand
PORT=dict(alb=(18.8,41.4),nwy=(4.5,60.2),den=(11.2,56.1),sev=(31.6,44.9),swe=(18.0,58.2),ank=(33.5,42.4),stp=(28.3,60.0),fin=(21.9,60.0),lvn=(23.6,57.5),pru=(19.3,54.8),ber=(14.2,54.3),kie=(8.0,54.0),hol=(3.9,52.5),bel=(2.7,51.6),pic=(1.2,50.4),bre=(-5.3,48.3),gas=(-1.9,44.6),spa=(.6,40.2),por=(-9.6,38.7),mar=(5.3,43.0),pie=(8.8,44.1),tus=(10.0,42.9),rom=(11.9,41.6),nap=(14.0,40.5),apu=(17.4,41.3),ven=(12.9,45.1),tri=(15.6,43.4),gre=(23.6,37.6),bul=(28.1,42.8),rum=(29.3,44.3),con=(28.5,40.7),smy=(26.6,38.4),syr=(35.5,34.8),tun=(10.9,37.0),lon=(1.4,51.6),yor=(.3,54.0),edi=(-2.3,56.1),lvp=(-3.5,53.6),wal=(-4.8,51.4),cly=(-5.9,57.0))
# where an army camps when its town lies on the water, by hand
CAMP=dict(con=(27.5,41.5),lon=(-0.7,51.8),nap=(14.9,41.1),apu=(16.2,40.95),rom=(13.0,42.1),ven=(11.8,45.8),tri=(14.7,45.8),alb=(20.1,41.2),gre=(22.2,39.5),smy=(28.3,38.6),bre=(-3.0,48.25),mar=(5.7,44.0),por=(-8.0,39.6),pic=(2.5,49.75),bel=(4.7,50.35),hol=(5.8,52.1),den=(9.2,55.9),kie=(9.9,53.0),ber=(13.4,52.0),pru=(20.8,54.0),lvn=(25.2,56.6),stp=(31.0,59.2),swe=(15.6,59.6),nwy=(10.6,61.0),fin=(24.8,62.0),sev=(34.2,45.4),rum=(26.5,44.9),bul=(24.1,42.5),yor=(-1.3,54.0),lvp=(-2.3,53.5),edi=(-3.2,55.5),wal=(-3.5,52.3),cly=(-4.2,55.4),gas=(-0.2,44.1),tun=(9.5,36.3),naf=(3.1,35.9),syr=(37.0,33.5),tus=(11.4,43.3))
print(n,{k:v for k,v in out.items() if k not in t});json.dump(dict(at=out,port=PORT,camp=CAMP),open('places.json','w'),ensure_ascii=False)
