"""The calm Italy board. Takes the province plan from map-source/rules.py and draws it in the villa's flat style, then finds room in every
province for its name, a piece and its city, and checks the neighbours again on the finished picture.
Writes calm_italy_data.png, _shade.png, _height.png and .json. Usage: python calm_italy.py <plan.npy> [output folder]"""
import numpy as np,json,sys,re
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0,'/tmp/geo');sys.argv,args=sys.argv[:1],sys.argv[1:];import rules as R
S=(args+['/tmp/w/site/'])[1];out=S+'calm_italy';plan=np.load(args[0]);codes=R.codes;n=len(codes)+1;IX=R.IX;DEAD=0
W0,H0=4096,3744;old=json.load(open(S+'italy.json'));info={p['c']:p for p in old['prov']}
NAME={'for':'Fornovo','pon':'Pontremoli','lag':'Venetian Lagoon'};SEAT={'lag':'Venetian\nLagoon'}
# the enclosed gap in the high Alps belongs to Avignon
lab,m=nd.label(plan==DEAD)
for q in range(1,m+1):
    k=lab==q
    if not(k[0].any() or k[-1].any() or k[:,0].any() or k[:,-1].any()):plan[k]=IX['avi']
yy=np.clip(((np.arange(H0)+.5)/H0*plan.shape[0]).astype(int),0,plan.shape[0]-1);xx=np.clip(((np.arange(W0)+.5)/W0*plan.shape[1]).astype(int),0,plan.shape[1]-1);I=plan[yy][:,xx]
sea=R.sea[:n].copy();ELB=IX['elb'];ids=[i for i in np.unique(I)]
def vote(cands,sig,I=None):
    I=globals()['I'] if I is None else I
    best=np.full(I.shape,-1.,np.float32);who=np.zeros(I.shape,np.int32)
    for i in cands:
        ys,xs=np.where(I==i);pad=int(sig*4)+2;a,b,c,d=max(0,ys.min()-pad),ys.max()+pad,max(0,xs.min()-pad),xs.max()+pad
        g=nd.gaussian_filter((I[a:b,c:d]==i).astype(np.float32),sig,mode='nearest');q=best[a:b,c:d];k=g>q;q[k]=g[k];who[a:b,c:d][k]=i
    return who
def smooth(coast,line,wet):
    land=nd.gaussian_filter((~sea[I]).astype(np.float32),coast,mode='nearest')>.5
    for v in(True,False):
        lab,m=nd.label(land==v);sz=nd.sum(land==v,lab,range(1,m+1))
        for k,s in enumerate(sz):
            if s<3600:land[lab==k+1]=not v
    return np.where(land,vote([i for i in ids if not sea[i]],line),vote([i for i in ids if sea[i]],wet))
def tidy(N):  # no crumbs
    land=~sea[N]
    for i in ids:
        if not (N==i).any():continue
        lab,m=nd.label(N==i)
        if m>1:
            sz=nd.sum(N==i,lab,range(1,m+1))
            for k,s in enumerate(sz):
                if s<3000 and s<sz.max():N[lab==k+1]=-1
    for cls in(True,False):
        q=(N==-1)&(land==cls)
        if q.any():ix=nd.distance_transform_edt((N==-1)|(land!=cls),return_distances=False,return_indices=True);N[q]=N[tuple(ix)][q]
    return N
# the neighbours, on the finished picture
def touching(N):
    have={}
    for a,b in((N[1:],N[:-1]),(N[:,1:],N[:,:-1]),(N[1:,1:],N[:-1,:-1]),(N[1:,:-1],N[:-1,1:])):
        k=a!=b;u,ct=np.unique(np.sort(np.stack([a[k],b[k]],1),1),axis=0,return_counts=True)
        for (x,y),t in zip(u,ct):
            if x>0:have[frozenset((codes[x-1],codes[y-1]))]=have.get(frozenset((codes[x-1],codes[y-1])),0)+t
    return have
def seam(N,a,b,r):  # the pixels within r of where two spaces meet
    A=nd.distance_transform_edt(N!=a)<r;return A&(nd.distance_transform_edt(N!=b)<r)
def check(N):
    have=touching(N);return have,[w for w in NEED if have.get(w,0)<WIDE],[w for w in have if w not in R.want]
NEED=R.want-{frozenset(('elb','ets'))} # Piombino reaches that sea from the mainland already
WIDE=70 # a shared border must run for at least this many pixels of 4096
f=lambda s:' '.join('-'.join(sorted(x))+f'({have.get(x,0)})' for x in s)
# big soft curves everywhere, except where they would close a narrow meeting place or open a false one: there the plan is followed more closely
N=tidy(smooth(12.,12.,16.));exact=tidy(smooth(4.5,4.5,4.5));have,miss,extra=check(N);print(len(R.want),'neighbours; after smoothing, missing or thin:',f(miss),'| extra:',f(extra))
patch=np.zeros(N.shape,bool)
for go in range(8):
    if not miss and not extra:break
    for w in miss+extra:
        a,b=[IX[c] for c in w];k=seam(exact if w in miss else N,a,b,34+6*go);N[k]=exact[k];patch|=k
    N=tidy(N);have,miss,extra=check(N);print('repair',go+1,'missing or thin:',f(miss),'| extra:',f(extra))
assert not miss and not extra
# round the patches off again, one at a time, as far as the neighbours allow
lab,m=nd.label(nd.binary_dilation(patch[::4,::4],iterations=9));lab=lab.repeat(4,0).repeat(4,1)
for sig in(10.,7.,5.):
    dry=~sea[N];ld=nd.gaussian_filter(dry.astype(np.float32),sig,mode='nearest')>.5;S2=np.where(ld,vote([i for i in ids if not sea[i]],sig,N),vote([i for i in ids if sea[i]],sig,N))
    for q in range(1,m+1):
        T=N.copy();k=lab==q;T[k]=S2[k];T=tidy(T);h2,m2,e2=check(T)
        if not m2 and not e2:N=T;lab[k]=0;have=h2
        elif sig<6:print('left as it was: patch',q,f(m2),f(e2))
land=~sea[N]
N[N==ELB]=IX['pio'];final=[c for c in codes if c!='elb'];order=sorted(final);M=np.full(n,255);M[[IX[c] for c in order]]=np.arange(1,len(order)+1);N=M[N].astype(np.uint8);sea=np.isin(np.arange(256),[order.index(c)+1 for c in R.SEAS]);land=~sea[N]
bd=np.zeros(N.shape,bool);d1=N[:,1:]!=N[:,:-1];d0=N[1:]!=N[:-1];bd[:,1:]|=d1;bd[:,:-1]|=d1;bd[1:]|=d0;bd[:-1]|=d0
db=nd.gaussian_filter(nd.distance_transform_edt(~bd)/2,1.6);dc=nd.gaussian_filter(np.where(land,nd.distance_transform_edt(land),-nd.distance_transform_edt(~land)+0.)/2,2.)
Image.fromarray(np.stack([N,np.clip(db*5,0,255).astype(np.uint8),np.clip(dc*4+128,0,255).astype(np.uint8)],-1)[::2,::2]).save(out+'_data.png')
# relief: the real mountains, carried through the same stretch as the borders
hp=np.array(Image.open(S+'italy_height.png').convert('L')).astype(np.float32)/255;hp=hp*hp;xs,_=R.axis(R.x0,R.x1,-90.,250.,1.25,W0//4);ys,_=R.axis(-R.y1,-R.y0,-215.,205.,1.35,H0//4)
gx=(xs-R.x0)/(R.x1-R.x0)*hp.shape[1]-.5;gy=(ys+R.y1)/(R.y1-R.y0)*hp.shape[0]-.5;h=nd.map_coordinates(hp,np.meshgrid(gy,gx,indexing='ij'),order=1,mode='nearest')
h=np.array(Image.fromarray(nd.gaussian_filter(h,5).astype(np.float32)).resize((W0,H0),Image.BICUBIC));h=h/np.percentile(h[land],99.5)
def rnd(x,w):t=np.clip(x/w,0,1);return np.sqrt(np.clip(1-(1-t)**2,0,1))
z=np.where(land,rnd(dc,9.)*15,0)-np.where(land,(1-rnd(db,6.))*5.5,0)*(dc>5)+np.where(land,np.clip(h,0,1.3)*20*rnd(dc,60.),0);z-=np.where(~land,1-rnd(db,3.),0);z=nd.gaussian_filter(z,1.6)
gy,gx=np.gradient(z,.5);v=np.stack([-gx,-gy,np.ones_like(z)*1.35],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);L=np.array([-.72,-.50,.62]);L/=np.linalg.norm(L);sh=np.clip(v@L,0,None)/L[2]
occ=np.clip((nd.gaussian_filter(z,32)-z)/17.,0,1)*.42+np.clip((nd.gaussian_filter(z,10)-z)/8.,0,1)*.25;T=np.clip((.42+.58*sh)*(1-occ),0,1.6)/1.6
Image.fromarray((T*255).astype(np.uint8)).save(out+'_shade.png');Image.fromarray((np.clip(z,0,60)/60*255).astype(np.uint8)).resize((512,int(512*H0/W0)),Image.LANCZOS).save(out+'_height.png')
# room for a name, a piece and a city: three boxes that fit inside the space without touching. Units: board widths.
G=N[::8,::8];gh,gw=G.shape;rng=np.random.default_rng(3);city={}
for l in open('/home/user/Parley/third_party/njudge/map.machiavelli'):
    k=re.match(r'^[A-Z][^,]*,\s+([A-Zxwl])([\d.])(\S)\S*\s+(\w{3})',l)
    if k and k[1] not in 'wl':city[k[4]]=(int(k[2]) if k[2].isdigit() else 0,k[3] in 'fP')
def fits(mask,w,h):  # centres where a w by h box stays inside
    a,b=max(1,int(round(h*gw))),max(1,int(round(w*gw)));q=nd.minimum_filter(mask,(a|1,b|1),mode='constant',cval=0);return np.argwhere(q)
def some(p,k):return p if len(p)<=k else p[rng.choice(len(p),k,replace=False)]
prov=[]
for i,c in enumerate(order):
    mask=G==i+1;s=c in R.SEAS;full=NAME.get(c) or info[c]['n'];t=(SEAT.get(c) or info[c]['t']) if s else full;d=nd.distance_transform_edt(np.pad(mask,1))[1:-1,1:-1]/gw;ym,xm=np.argwhere(mask).mean(0)
    dg=nd.distance_transform_edt(~mask);has=city.get(c,(0,False));need=not s and (has[0]>0 or has[1]);pw,ph=(.045,.021) if s else (.029,.0195);sizes=[(t,z_) for z_ in((.0150,.0132,.0115,.0100,.0088,.0078) if s else (.0118,.0108,.0098,.0090,.0083))]+([] if s else [(c.upper(),.0098),(c.upper(),.0088),(c.upper(),.0078)])
    best=None
    for shrink in(1.,.85,.7):
        pt=some(fits(mask,pw*shrink,ph*shrink),260);ct=some(fits(mask,.0135*shrink,.0135*shrink),160) if need else np.zeros((1,2),int)
        for tx,z_ in sizes:
            ls=tx.split('\n');wd=max(map(len,ls))*z_*(.66 if not s else .60)+z_*.2;hg=len(ls)*z_*1.02;lt=some(fits(mask,wd,hg),260)
            if not len(lt) or not len(pt) or not len(ct):continue
            a=lt[:,None]/gw;b=pt[None]/gw;gap=np.maximum(abs(a[...,1]-b[...,1])-(wd+pw)/2,abs(a[...,0]-b[...,0])-(hg+ph)/2);ok=np.argwhere(gap>.0006)
            if not len(ok):continue
            ok=some(ok,4000);la,pb=lt[ok[:,0]]/gw,pt[ok[:,1]]/gw;ga=gap[ok[:,0],ok[:,1]];sc=np.minimum(ga,.006)*1.2+.5*np.minimum(d[lt[ok[:,0],0],lt[ok[:,0],1]],.03)+.5*np.minimum(d[pt[ok[:,1],0],pt[ok[:,1],1]],.03)+.10*np.clip(la[:,0]-pb[:,0],-.02,.02)-.12*np.hypot(*(la-pb).T)-.05*np.hypot(la[:,1]-xm/gw,la[:,0]-ym/gw)
            if need: # a tower standing south of a name would hide it, so its city goes beside or behind
                cc=ct[None]/gw;g1=np.maximum(abs(cc[...,1]-la[:,None,1])-(wd+.0135)/2,abs(cc[...,0]-la[:,None,0])-(hg+.0135)/2);g2=np.maximum(abs(cc[...,1]-pb[:,None,1])-(pw+.0135)/2,abs(cc[...,0]-pb[:,None,0])-(ph+.0135)/2);g=np.minimum(g1,g2);tot=np.where(g>-.0002,sc[:,None]+np.minimum(g,.004)*1.0+1.6*np.minimum(d[ct[:,0],ct[:,1]],.0125)[None]-.08*np.hypot(cc[...,1]-pb[:,None,1],cc[...,0]-pb[:,None,0])-.02*((cc[...,0]>la[:,None,0])&(abs(cc[...,1]-la[:,None,1])<wd/2+.004)),-9);j,e=np.unravel_index(tot.argmax(),tot.shape)
                if tot[j,e]<-8:continue
                best=(tx,z_,la[j],pb[j],ct[e]/gw)
            else:j=sc.argmax();best=(tx,z_,la[j],pb[j],None)
            break
        if best:break
    if not best:y,x=np.unravel_index(d.argmax(),d.shape);p=np.array([y,x])/gw;print('no room in',c);best=(c.upper(),.0078,p+[.007,0],p-[.007,0],p+[0,.012] if need else None)
    q=lambda p:[round(float(p[1]),4),round(float(p[0]*gw/gh),4)];tx,z_,l_,p_,c_=best;e=dict(c=c,n=full,sea=int(s),l=q(l_)+[z_],t=tx,u=q(p_))
    if shrink<1:print('tight',c,shrink,end='; ')
    if need:e.update(s=q(c_),v=has[0],wall=int(has[1]))
    prov.append(e)
    if c=='pio':ye,xe=nd.center_of_mass((nd.label(mask)[0]==nd.label(mask)[0][int(best[3][0]*gw),int(best[3][1]*gw)])^mask);e['also']=[round(xe/gw,4),round(ye/gh,4),.0088,'ELBA']
D=np.array(Image.open(out+'_data.png'))[...,0];h3={}
for a,b in((D[1:],D[:-1]),(D[:,1:],D[:,:-1]),(D[1:,1:],D[:-1,:-1]),(D[1:,:-1],D[:-1,1:])):
    k=(a!=b)&(a<255)&(b<255);u,ct=np.unique(np.sort(np.stack([a[k],b[k]],1),1),axis=0,return_counts=True)
    for (x,y),t in zip(u,ct):w=frozenset((order[x-1],order[y-1]));h3[w]=h3.get(w,0)+int(t)
real={frozenset('pio' if c=='elb' else c for c in w) for w in R.want};print('the saved picture:',len(real),'pairs in the rules,',len(h3),'on the board; missing',real-set(h3),'extra',set(h3)-real,'narrowest',sorted((t,'-'.join(sorted(w))) for w,t in h3.items())[:5])
print('short names:',' '.join(p['c'] for p in prov if p['t']==p['c'].upper()))
json.dump(dict(w=2048,h=1872,name='italy',prov=prov),open(out+'.json','w'),separators=(',',':'),ensure_ascii=False)
im=Image.fromarray((np.clip((T*1.6)[...,None]*np.where(land[...,None],np.array([.86,.80,.69]),np.array([.16,.34,.40])),0,1)*255).astype(np.uint8)).resize((1400,1280),Image.LANCZOS)
from PIL import ImageDraw,ImageFont;dr=ImageDraw.Draw(im)
for p in prov:
    x,y,z_=p['l'];ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',int(z_*1400));dr.multiline_text((x*1400,y*1280),p['t'].upper(),fill=(60,45,35) if not p['sea'] else (190,215,215),font=ft,anchor='mm',align='center');x,y=p['u'];dr.rectangle((x*1400-20,y*1280-13,x*1400+20,y*1280+13),outline=(180,60,50))
    if 's' in p:x,y=p['s'];dr.ellipse((x*1400-8,y*1280-8,x*1400+8,y*1280+8),fill=(210,160,70) if p['v'] else None,outline=(40,40,40) if p['wall'] else (210,160,70),width=2)
im.save('/tmp/bld/out/calm_italy.png')
