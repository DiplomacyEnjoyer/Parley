# A real-looking war on the real Europe: satellite pictures, smoke, burnt fronts, ships' wakes, city lights. No pieces, no names.
# Everything is worked out from who owns what and where the units stand, so it follows the game.
# Needs in /tmp/nasa (NASA GIBS, public domain): bm.jpg (Blue Marble), nl.jpg (Black Marble 2016), clouds.jpg (MODIS), all -40..75E, 20..75N.
# python war3.py  ->  /tmp/bld/day_K.jpg, night_K.jpg for each of the sample turns K
import json,sys,numpy as np
from PIL import Image
from pyproj import Transformer
from scipy import ndimage as nd
S='/tmp/w/site/';W,H=4096,1959;L0,L1,B0,B1=-40,75,20,75;BX=(-2720,2380,-2330,2330)
T=Transformer.from_crs(4326,"+proj=laea +lat_0=52 +lon_0=14 +units=km +ellps=WGS84",always_xy=True)
P=json.load(open(S+'europe.json'))['prov'];ix={p['c']:i+1 for i,p in enumerate(P)};pos={p['c']:p['u'] for p in P}
def px(u):a=T.transform(BX[0]+u[0]*5100,BX[3]-u[1]*4660,direction='INVERSE');return (a[0]-L0)/(L1-L0)*W,(B1-a[1])/(B1-B0)*H
lin=lambda f:(np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255)**2.2
D=np.array(Image.open(S+'europe_data.png'))[...,0].copy();_y,_x=np.mgrid[:D.shape[0],:D.shape[1]];D[(D==255)&(_x<290)&(_y>680)&(_y<785)&(_x>140)]=ix['spa'];D[D==255]=0
lo,la=np.meshgrid(L0+(np.arange(W)+.5)/W*(L1-L0),B1-(np.arange(H)+.5)/H*(B1-B0));x,y=T.transform(lo,la);u=(x-BX[0])/5100;v=(BX[3]-y)/4660
I=nd.map_coordinates(D,[v*D.shape[0]-.5,u*D.shape[1]-.5],order=0,mode='constant');I=nd.median_filter(I,7)
bm,nl,mo=lin('/tmp/nasa/bm.jpg'),lin('/tmp/nasa/nl.jpg'),np.asarray(Image.open('/tmp/nasa/clouds.jpg')).astype(np.float32)/255
rng=np.random.default_rng(3)
def fbm(sx,sy,o=5,seed=0,ox=0):
    r=np.random.default_rng(seed);a=np.zeros((H,W),np.float32);w=1
    for k in range(o):
        g=r.random((int(H/sy*2**k)+3,int(W/sx*2**k)+3)).astype(np.float32);a+=w*np.asarray(Image.fromarray(g).resize((W,H),Image.BICUBIC));w*=.55
    return (a-a.mean())/a.std()
N1,N2=fbm(60,40,5,1),fbm(300,200,4,2)
land=(bm[...,2]<bm[...,0]*1.25+.004)&(I>=0);sea=np.isin(I,[ix[p['c']] for p in P if p.get('sea')])
# clouds: the bright and colourless part of a real spring day, without the gaps between passes
mn,mx=mo.min(-1),mo.max(-1);cl=np.clip((mn-.36)/.5,0,1)*np.clip((.16-(mx-mn))/.08,0,1);cl*=np.clip((la-34)/5,0,1);cl=nd.gaussian_filter(cl,.8)*np.clip((69-la)/5,.25,1)
snow=bm.min(-1)>.35;cl=np.where(snow,cl*.3,cl);near=np.exp(-(((lo-17)/21)**2+((la-46.5)/7.5)**2)**1.5);cl=np.clip(cl-.42*near,0,1)*(1-.45*near)*.88 # thinner over the middle, so the war can be seen
HOME=dict(austria='vie bud tri boh gal tyr',england='lon edi lvp cly yor wal',france='par bre mar pic bur gas',germany='ber kie mun ruh pru sil',italy='rom ven nap pie tus apu',russia='mos war stp sev ukr lvn fin',turkey='con ank smy arm syr')
HUE=dict(austria=(1,.30,.20),england=(.45,.52,1),france=(.40,.80,1),germany=(1,.93,.80),italy=(.42,1,.45),russia=(.80,.55,1),turkey=(1,.70,.18))
st=json.load(open('/tmp/bld/state.json'))
TURNS=[dict(units=[[p,k,c] for p,k,c in [q.split() for q in 'austria A bud,austria A vie,austria F tri,england F lon,england F edi,england A lvp,france A par,france A mar,france F bre,germany A ber,germany A mun,germany F kie,italy A rom,italy A ven,italy F nap,russia A mos,russia A war,russia F sev,russia F bot,turkey A con,turkey A smy,turkey F ank'.split(',')]],gain={},hot=[]),
 dict(units=st['units'],gain=st['gain'],hot=['bel','tyr','gal','rum','bur','bul','ser','ven','mun','ruh']),
 dict(units=[[p,k,c] for p,k,c in [q.split() for q in 'england F nth,england F eng,england A bel,england A pic,england F mao,france A par,france A gas,france F spa,germany A mun,germany A boh,germany A sil,germany F bal,germany A den,italy A mar,italy A tyr,italy F aeg,italy A gre,russia A bud,russia A war,russia A pru,russia F swe,russia F bla,turkey A ser,turkey A rum,turkey F eas'.split(',')]],
  gain=dict(england=['nwy','bel','pic','bre','hol'],france=['spa','por'],germany=['den','boh'],italy=['tun','mar','tyr','gre','tri'],russia=['swe','gal','bud','pru'],turkey=['bul','ser','rum']),hot=['bur','pic','boh','sil','bud','vie','par','ber','ser','mar','pru','tri','gas'])]
WIND=np.array([.94,-.34])
def warmap(t):
    own=np.zeros(256,np.uint8)
    for k,(p,l) in enumerate(HOME.items()):
        for c in l.split():own[ix[c]]=k+1
    for k,p in enumerate(HOME):
        for c in t['gain'].get(p,[]):own[ix[c]]=k+1
    O=own[I];hot=np.isin(I,[ix[c] for c in t['hot']]);fr=np.zeros((H,W),bool)
    for ax in(0,1):
        a=np.roll(O,1,ax);fr|=(a!=O)&(a>0)&(O>0)
    heat=nd.gaussian_filter(hot.astype(np.float32),18);fr&=heat>.10
    dist=nd.distance_transform_edt(~fr) if fr.any() else np.full((H,W),999.)
    scar=np.clip(np.exp(-((dist+N1*3.2)/8.)**2),0,1)*np.clip(heat*1.8,0,1)
    # burnt and shelled ground also scattered behind the line
    scar=np.maximum(scar,.8*np.clip((N1-1.15)*1.6,0,1)*np.exp(-(dist/38)**2))*(~sea)
    fire=np.zeros((H,W),np.float32);smoke=np.zeros((H,W),np.float32);thick=np.zeros((H,W),np.float32);r=np.random.default_rng(11);flash=[]
    ys,xs=np.nonzero(fr);src=[]
    if len(xs):
        o=r.permutation(len(xs))
        for i in o:
            if all((xs[i]-a)**2+(ys[i]-b)**2>19**2 for a,b,_ in src):src.append((xs[i],ys[i],r.uniform(.35,1)*min(1,.5+heat[ys[i],xs[i]])))
            if len(src)>110:break
    for c in t['hot'][:6]:a,b=px(pos[c]);src.append((a,b,1.5))
    def splat(A,x,y,s,w):
        q=int(3*s)+2;x0,y0=int(x),int(y)
        if not(q<x0<W-q and q<y0<H-q):return
        g=np.exp(-(np.arange(-q,q+1)-(x-x0))**2/2/s**2);h=np.exp(-(np.arange(-q,q+1)-(y-y0))**2/2/s**2);A[y0-q:y0+q+1,x0-q:x0+q+1]+=(w*h[:,None]*g[None]).astype(np.float32)
    for a,b,w in src:
        big=r.random()<.30 or w>1.2;L=(r.uniform(150,330) if big else r.uniform(35,100))*w**.5;n=int(L/2.2);p=np.array([a,b],float);bend=r.uniform(-.5,.5);d0=np.arctan2(WIND[1],WIND[0])+r.uniform(-.16,.16)
        for i in range(n):
            f=i/n;an=d0+bend*f+.22*np.sin(f*7+a);p+=np.array([np.cos(an)*1.35,np.sin(an)])*L/n;s=1.4+(12 if big else 5.5)*f**.8*w**.5;j=r.normal(0,.55*s,2)
            splat(smoke,p[0]+j[0],p[1]+j[1],s,(1-f)**1.1*(1.05 if big else .75)*2.2/s**.75);
            if f<.18:splat(thick,p[0],p[1],s*1.1,.7*(1-f/.18))
        for i in range(int(r.uniform(1,14)*w+2)):e_=r.choice([3,6,13]);x_,y_=a+r.normal(0,e_),b+r.normal(0,e_*.8);splat(fire,x_,y_,r.uniform(.55,1.2),min(3,.35*r.pareto(1.3)+.15)*w)
    q=smoke*np.clip(.72+.42*N1,.12,2);smoke=1-np.exp(-1.15*q)
    # ships: a bright foam line that widens and fades behind them, in threes
    foam=np.zeros((H,W),np.float32);deck=np.zeros((H,W),np.float32)
    for p,k,c in t['units']:
        if k!='F':continue
        a,b=px(pos[c])
        if not sea[min(H-1,int(b)),min(W-1,int(a))]:
            m=sea[max(0,int(b)-70):int(b)+70,max(0,int(a)-70):int(a)+70];yy,xx=np.nonzero(nd.binary_erosion(m,iterations=7));
            if not len(xx):continue
            i=np.argmin((xx-70)**2+(yy-70)**2);a,b=a-70+xx[i],b-70+yy[i]
        an=r.uniform(-.7,.7)+(np.pi if r.random()<.5 else 0)
        for s in range(4):
            x0,y0=a+[0,-16,10,-6][s]+r.normal(0,3),b+[0,9,13,-13][s]+r.normal(0,2);L=r.uniform(26,48);an+=r.normal(0,.05);wx,wy=-np.sin(an),np.cos(an)
            for i in range(40):f=i/40;q_=2.2*np.sin(f*4+s)*f;splat(foam,x0-np.cos(an)*L*f+wx*q_,y0-np.sin(an)*L*f+wy*q_,.55+1.5*f,.42*(1-f)**1.2/(.55+1.5*f))
            splat(foam,x0,y0,.8,1.0);splat(deck,x0,y0,.8,1.2)
    return dict(O=O,scar=scar,fire=fire,smoke=smoke,thick=np.clip(thick,0,1),foam=np.clip(foam,0,1)*sea,deck=deck,dist=dist,heat=heat)
def lum(a):return (a@np.array([.3,.59,.11],np.float32))[...,None]
def day(m):
    a=np.clip(bm*2.7,0,1.2);a=a*.86+lum(a)*.14;s=(sea|(bm[...,2]>bm[...,0]*1.15))[...,None];s=nd.gaussian_filter(s.astype(np.float32),(1,1,0));a=a*(1-s)+(a+np.array([.010,.040,.105],np.float32))*s
    q=m['scar'][...,None]*.88;a=a*(1-q)+np.array([.040,.026,.018],np.float32)*q;a=a+m['foam'][...,None]*.6
    sm=m['smoke'][...,None];sh=nd.shift(m['smoke'],(7,5),order=0)[...,None];a=a*(1-.50*sh)
    c=np.array([.27,.225,.19],np.float32)*(1+.16*N1[...,None])*(1-.72*m['thick'][...,None])+.10*N2[...,None]*.3;a=a*(1-.93*sm)+np.clip(c,0,1)*.93*sm
    g=np.clip(m['fire'],0,3)[...,None];h=nd.gaussian_filter(m['fire'],6)[...,None];a=a*(1-np.clip(g,0,1))+g*np.array([1.5,.50,.08],np.float32)*1.2+h*np.array([1.,.26,.04],np.float32)*1.3
    csh=nd.shift(cl,(8,6),order=0)[...,None];a=a*(1-.45*csh*(1-cl[...,None]));k=cl[...,None];return a*(1-k)+.92*k
def night(m):
    ow=np.concatenate([[[.9,.8,.6]],list(HUE.values())]).astype(np.float32)[m['O']];li=np.clip(lum(nl)-.030,0,1);dark=np.clip(1-1.1*np.exp(-(m['dist']/20)**2)*np.clip(m['heat']*2.5,0,1),0,1)[...,None] # the cities near the front are blacked out
    wh=np.array([1,.80,.52],np.float32);col=wh*.10+ow**1.25*.90;gl=nd.gaussian_filter(li,(3,3,0));gb=nd.gaussian_filter(li,(11,11,0));a=np.clip(bm*2.4,0,.8)*np.array([.030,.042,.085],np.float32)*1.0+np.array([.0012,.0022,.0055],np.float32);t=(li*2.2+gl*1.6+gb*1.3)*col*dark*1.7;a=a+t/(1+.95*t.max(-1,keepdims=True))
    sm=m['smoke'][...,None];f=m['fire'][...,None];h1=nd.gaussian_filter(m['fire'],3.5)[...,None];h2=nd.gaussian_filter(m['fire'],15)[...,None];a=a*(1-.80*sm)+sm*np.array([.030,.024,.024],np.float32)+sm*h2*np.array([1.6,.42,.09],np.float32)*1.5
    a=a+f*np.array([1.6,.62,.14],np.float32)*1.5+h1*np.array([1.2,.34,.05],np.float32)*1.5+h2*np.array([.8,.20,.03],np.float32)*.8+m['deck'][...,None]*np.array([1,.9,.6],np.float32)*.5
    k=cl[...,None]*.6;return a*(1-k)+np.array([.028,.036,.062],np.float32)*k+k*nd.gaussian_filter(li*col,(16,16,0))*.5
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    def one(i):
        m=warmap(TURNS[i])
        for n,f in(('day',day),('night',night)):Image.fromarray((np.clip(f(m),0,1)**(1/2.2)*255).astype(np.uint8)).save(f'/tmp/bld/{n}_{i}.jpg',quality=94)
        np.savez('/tmp/bld/war_%d.npz'%i,fire=m['fire'].astype(np.float16),smoke=m['smoke'].astype(np.float16))
    import multiprocessing as mp
    with ProcessPoolExecutor(3,mp_context=mp.get_context('fork')) as e:list(e.map(one,range(3)))
    # the rest of the globe, treated the same way
    b,n,c=lin('/tmp/nasa/bmw.jpg'),lin('/tmp/nasa/nlw.jpg'),np.asarray(Image.open('/tmp/nasa/clw.jpg')).astype(np.float32)/255;c=np.asarray(Image.fromarray((c*255).astype(np.uint8)).resize((4096,2048))).astype(np.float32)/255
    mn,mx=c.min(-1),c.max(-1);k=(np.clip((mn-.36)/.5,0,1)*np.clip((.16-(mx-mn))/.08,0,1)*.88)[...,None];a=np.clip(b*2.7,0,1.2);a=a*.86+lum(a)*.14;s=(b[...,2]>b[...,0]*1.15)[...,None];a=a+s*np.array([.010,.040,.105],np.float32)
    d=a*(1-k)+.92*k;li=np.clip(lum(n)-.03,0,1);e=np.clip(b*2.4,0,.8)*np.array([.030,.042,.085],np.float32)+np.array([.0012,.0022,.0055],np.float32)+li*2.4*np.array([1,.86,.66],np.float32);k=k*.68;e=e*(1-k)+np.array([.028,.036,.062],np.float32)*k
    for f,q in(('day',d),('night',e)):Image.fromarray((np.clip(q,0,1)**(1/2.2)*255).astype(np.uint8)).save(f'/tmp/bld/globe_{f}.jpg',quality=93)
