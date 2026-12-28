# The Earth as seen from the Iron Wheel with the naked eye: the real Europe from a low orbit, with tall smoke, burnt fronts, fires, clouds and air worked out along every line of sight.
# Needs /tmp/nasa, /tmp/nasa2 (see war3.py and sky.py) and /tmp/bld/war_1.npz.  LOOK=day|dusk W=4096 python earthview.py  ->  /tmp/bld/pano_<LOOK>.npy (+Y in the middle, z up, linear light) and fires_<LOOK>.json
import os,json,sys,numpy as np,numba as nb
from PIL import Image
from scipy import ndimage as nd
from math import pi,radians as rad,sin,cos
Image.MAX_IMAGE_PIXELS=None
LOOK=os.environ.get('LOOK','dusk');W=int(os.environ.get('W',4096));O='/tmp/bld/'
R=6371.;H=float(os.environ.get('ALT',1900));LAT,LON=float(os.environ.get('LAT',38.5)),float(os.environ.get('LON',15));TILT=rad(float(os.environ.get('TILT',70)))
PEACE=bool(os.environ.get('PEACE'));SUFFIX='_peace' if PEACE else ''
SUNP=dict(day=(28.,-22.),dusk=(10.,-86.))[LOOK] # where on Earth the sun stands overhead: latitude, longitude
B=(-12,38,34,60);HW,HH=8000,4160
rs=lambda a,w,h:np.asarray(Image.fromarray(a.astype(np.float32)).resize((w,h),Image.BICUBIC))
def fbm(W,H,sx,sy,o=6,seed=0,g=.55):
    r=np.random.default_rng(seed);a=np.zeros((H,W),np.float32);w=1
    for k in range(o):a+=w*rs(r.random((int(H/sy*2**k)+3,int(W/sx*2**k)+3)),W,H);w*=g
    return (a-a.mean())/a.std()
def grade(a):
    a=np.clip(a*2.7,0,1.2);l=(a@np.array([.3,.59,.11],np.float32))[...,None];a=a*.9+l*.10;s=nd.gaussian_filter((a[...,2]>a[...,0]*1.15).astype(np.float32),1.2)
    return (a*(1-.75*s[...,None])+s[...,None]*np.array([.010,.040,.095],np.float32)),s
lin=lambda f:(np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255)**2.2
@nb.njit(cache=True)
def caps(T,A,P):  # billows: every puff is a ball; keep the top of the highest one
    h,w=T.shape
    for q in range(len(P)):
        x,y,rx,ry,z,rz,a=P[q]
        for j in range(max(0,int(y-ry)),min(h,int(y+ry)+2)):
            for i in range(max(0,int(x-rx)),min(w,int(x+rx)+2)):
                d=((i-x)/rx)**2+((j-y)/ry)**2
                if d<1:
                    t=z+rz*(1-d)**.5
                    if t>T[j,i]:T[j,i]=t
                    A[j,i]=1-(1-A[j,i])*(1-a*(1-d)**.7)
@nb.njit(parallel=True,cache=True)
def shade(T,A,kx,ky,sx,sy,sz):  # sun at the top of the smoke and cloud, and on the ground below. sx.. = sun direction per row/column pieces
    h,w=T.shape;top=np.empty((h,w),np.float32);gr=np.empty((h,w),np.float32)
    for j in nb.prange(h):
        for i in range(w):
            ex,ey,ez=sx[j//16,i//16],sy[j//16,i//16],sz[j//16,i//16];n=max(1e-4,(ex*ex+ey*ey)**.5);t=ez/n;ux,uy=ex/n,ey/n;t=max(t,.02);v0=1.;v1=1.;z0=T[j,i]
            for s in range(1,46):
                d=1.2*s*(1+.05*s);x=int(i+ux*d/kx[j]);y=int(j-uy*d/ky)
                if x<0 or y<0 or x>=w or y>=h:break
                q=T[y,x];a=A[y,x];c=z0+.15+d*t
                if q>c:v0=min(v0,1-a*min(1.,(q-c)/1.2))
                c=d*t
                if q>c:v1=min(v1,1-a*min(1.,(q-c)/1.5))
            top[j,i]=v0;gr[j,i]=v1
    return top,gr
@nb.njit(inline='always')
def bil(A,x,y):
    h,w=A.shape;x=min(max(x-.5,0.),w-1.001);y=min(max(y-.5,0.),h-1.001);i=int(x);j=int(y);f=x-i;g=y-j
    return (A[j,i]*(1-f)+A[j,i+1]*f)*(1-g)+(A[j+1,i]*(1-f)+A[j+1,i+1]*f)*g
@nb.njit(parallel=True,cache=True)
def render(AIR,W,H_,R,H,basis,tilt,sun,hi,TT,AA,glob,lo_,B,o_,y0,y1,x0,x1):
    # hi: 8000x4160 stack (final colour of the ground 0-2, of the smoke/cloud top 3-5, own light ground 6-8), glob: whole globe (0-2 colour), lo_: wider Europe
    ct,st=cos(tilt),sin(tilt);RA=R+80.;cam=basis[2]*(R+H);bR=np.array([.0058,.0135,.0331]);bM=.0035;HR,HM=8.,1.4;hh,hw=TT.shape
    for j in nb.prange(y0,y1):
        el=pi/2-(j+.5)/H_*pi;ce,se=cos(el),sin(el)
        for i in range(x0,x1):
            az=-pi+(i+.5)/W*2*pi;dx,dy,dz=sin(az)*ce,cos(az)*ce,se
            y=dy*ct+dz*st;z=-dy*st+dz*ct # tip the horizon up
            d=basis[0]*dx+basis[1]*y+basis[2]*z;b=(cam*d).sum();cc=(R+H)**2
            q=b*b-cc+RA*RA
            if q<=0 or b>0:continue
            q=q**.5;t0,t1=-b-q,-b+q;g=b*b-cc+R*R;hit=g>0;col=np.zeros(3)
            if hit:
                t1=-b-g**.5;TOP=26.;ts=-b-(b*b-cc+(R+TOP)**2)**.5;n=30;ok=False;tp=t1;la=0.;lo=0.
                for s in range(n+1):
                    t=ts+(t1-ts)*s/n;p=cam+d*t;r=(p*p).sum()**.5;la=np.arcsin(p[2]/r)*180/pi;lo=np.arctan2(p[1],p[0])*180/pi
                    if B[0]<lo<B[1] and B[2]<la<B[3]:
                        x_=(lo-B[0])/(B[1]-B[0])*hw;y_=(B[3]-la)/(B[3]-B[2])*hh
                        if bil(TT,x_,y_)>r-R:ok=True;break
                p=cam+d*t1;r=(p*p).sum()**.5;l2=np.arcsin(p[2]/r)*180/pi;o2=np.arctan2(p[1],p[0])*180/pi
                f=min(min(o2-B[0],B[1]-o2)/2.5,min(l2-B[2],B[3]-l2)/2.);f=min(1.,max(0.,f));f=f*f*(3-2*f)
                e=min(min(o2+40,75-o2)/6.,min(l2-20,75-l2)/4.);e=min(1.,max(0.,e))
                for k in range(3):
                    v=0.
                    if f>0:
                        x=(o2-B[0])/(B[1]-B[0])*hw;y=(B[3]-l2)/(B[3]-B[2])*hh;v=bil(hi[k],x,y)
                        if ok:
                            x=(lo-B[0])/(B[1]-B[0])*hw;y=(B[3]-la)/(B[3]-B[2])*hh;a=bil(AA,x,y);v=v*(1-a)+a*bil(hi[3+k],x,y)
                    if f<1:
                        u=0.
                        if e>0:u=bil(lo_[k],(o2+40)/115*lo_.shape[2],(75-l2)/55*lo_.shape[1])
                        if e<1:u=u*e+(1-e)*bil(glob[k],(o2+180)/360*glob.shape[2],(90-l2)/180*glob.shape[1])
                        v=v*f+u*(1-f)
                    col[k]=v
            # the air: light scattered once on its way
            n=20;dt=(t1-t0)/n;oR=0.;oM=0.;c1=(d*sun).sum();pR=.0597*(1+c1*c1);gg=.76;pM=.1194*(1-gg*gg)*(1+c1*c1)/((2+gg*gg)*(1+gg*gg-2*gg*c1)**1.5);SR=np.zeros(3)
            for s in range(n):
                p=cam+d*(t0+dt*(s+.5));r=(p*p).sum()**.5;h=r-R;rR=np.exp(-h/HR)*dt;rM=np.exp(-h/HM)*dt;oR+=rR*.5;oM+=rM*.5
                c=(p*sun).sum()/r;X=(R/HR)**.5 # how much air the sun's own ray crosses
                if c>0:chR=1.2533*X/(1+ (1.2533*X-1)*c);chM=1.2533*(R/HM)**.5/(1+(1.2533*(R/HM)**.5-1)*c);sR=chR*HR*np.exp(-h/HR);sM=chM*HM*np.exp(-h/HM);sh=1.
                else:
                    g=r*(1-c*c)**.5-R;sh=min(1.,max(0.,(g+3.)/6.));g=max(g,0.);Y=(R/HM)**.5
                    sR=max(0.,HR*(2.5066*X*np.exp(-g/HR)-1.2533*X/(1+(1.2533*X-1)*-c)*np.exp(-h/HR)));sM=max(0.,HM*(2.5066*Y*np.exp(-g/HM)-1.2533*Y/(1+(1.2533*Y-1)*-c)*np.exp(-h/HM)))
                if sh>0:
                    for k in range(3):SR[k]+=np.exp(-bR[k]*(sR+oR)-bM*1.1*(sM+oM))*(bR[k]*rR*pR+bM*rM*pM)*sh
                oR+=rR*.5;oM+=rM*.5
            gl=0.
            if g<0 or t1>0:
                m_=(max(0.,cc-b*b))**.5-R
                if not hit:gl=np.exp(-((m_-9.)/9.)**2)*.030+np.exp(-((m_-34.)/7.)**2)*.012
            SR[0]+=gl*.35/AIR;SR[1]+=gl*.75/AIR;SR[2]+=gl/AIR
            for k in range(3):o_[j-y0,i-x0,k]=col[k]*np.exp(-(bR[k]*oR+bM*1.1*oM)*.55)+SR[k]*AIR
def main():
    la,lo=rad(LAT),rad(LON);up=np.array([cos(la)*cos(lo),cos(la)*sin(lo),sin(la)]);ea=np.array([-sin(lo),cos(lo),0.]);no=np.cross(up,ea);bas=np.array([ea,no,up]);a,b=map(rad,SUNP);sun=np.array([cos(a)*cos(b),cos(a)*sin(b),sin(a)])
    from PIL import Image as I
    im=I.new('RGB',(HW,HH))
    for f,l in(('eu0',-15),('eu1',20)):im.paste(I.open(f'/tmp/nasa2/{f}.jpg'),(round((l-B[0])*160),round((B[3]-62)*160)))
    base,sea=grade((np.asarray(im).astype(np.float32)/255)**2.2)
    kx=np.cos(np.radians(B[3]-(np.arange(HH)+.5)/160))*111.2/160;ky=111.2/160
    z=np.load(O+'war_1.npz');k=4096/115;jj=1959/55;cr=lambda a:np.clip(rs(a[round((75-B[3])*jj):round((75-B[2])*jj),round((B[0]+40)*k):round((B[1]+40)*k)],HW,HH),0,4)
    fire=cr(z['fire'].astype(np.float32));n1,n2=fbm(HW,HH,60,45,6,3),fbm(HW,HH,420,300,6,4)
    # clouds of a real day, thinner over the middle of the continent
    mo=np.asarray(I.open('/tmp/nasa/clouds.jpg')).astype(np.float32)/255;mn,mx=mo.min(-1),mo.max(-1);cl=np.clip((mn-.36)/.5,0,1)*np.clip((.16-(mx-mn))/.08,0,1)
    LA=75-(np.arange(cl.shape[0])+.5)/cl.shape[0]*55;LO=-40+(np.arange(cl.shape[1])+.5)/cl.shape[1]*115;LO,LA=np.meshgrid(LO,LA);bm=lin('/tmp/nasa/bm.jpg');snow=bm.min(-1)>.35;cl=np.where(snow,cl*.2,cl)
    near=np.exp(-(((LO-15)/19)**2+((LA-46)/8.)**2)**1.5);cl=np.clip(cl-.62*near,0,1)*(1-.35*near);cl=nd.gaussian_filter(cl,1.0);ch=np.clip(cr(cl)*1.25*(1+.28*n1)-.10,0,.95)
    # smoke columns: from the burning places, with the wind
    r=np.random.default_rng(8);src=[(x,y,1.) for x,y in json.load(open(O+'sky_eu.json'))]+[(4.6,50.4,1.6),(7.2,48.6,1.3),(11.5,47.8,1.5),(23.5,49.6,1.7),(20.6,45.0,1.5),(26.4,45.0,1.5),(24.9,42.5,1.2),(12.4,45.9,1.2),(6.6,51.5,1.2),(28.8,50.2,1.3)]
    if PEACE:src=[];fire=fire*0 # the war is drawn live, so that it can follow the game (../wheel_world.js)
    P=[];Q=[];fl=[]
    for x,y,w in src:
        X,Y=(x-B[0])*160,(B[3]-y)*160;big=w>1.1 or r.random()<.35;L=(r.uniform(190,430) if big else r.uniform(60,150))*w**.5;an=r.uniform(-.05,.42);bend=r.uniform(-.5,.5);n=int(170*(1 if big else .5));px,py=X,Y;fl.append([x,y,w])
        for i in range(n):
            f=i/n;c=an+bend*f+.12*sin(9*f+x);px+=cos(c)*L/n/kx[min(HH-1,max(0,int(py)))];py-=sin(c)*L/n/ky;s=(3.4+(30 if big else 14)*f**.75)*w**.4*r.uniform(.65,1.2);jx,jy=r.normal(0,.55*s,2)
            zt=(3+(13 if big else 7)*min(1,f*3.2)**.6)*r.uniform(.75,1.1)
            (P if f<.62 else Q).append([px+jx/ky,py+jy/ky,s/ky*1.35,s/ky,zt-min(s*.5,4),min(s*.55,5.),(1-f)**.45*(.8 if big else .7)])
    T=np.zeros((HH,HW),np.float32);A=np.zeros((HH,HW),np.float32);caps(T,A,np.array(P+Q,float).reshape(-1,7));T=np.maximum(0,T+1.3*n1*(T>0));sm=np.clip(A*(1+.30*n1+.12*n2)-.05,0,.97)
    Tc=(6+2.2*n1+2*np.clip(ch,0,1)*2)*(ch>.03);TT=np.where(sm>ch,T,np.maximum(Tc,T*(sm>.1)));TT=nd.gaussian_filter(TT,1.);AA=np.clip(1-(1-sm)*(1-ch),0,1);TT*=(AA>.02)
    # sun direction over the country, in blocks
    gy,gx=np.meshgrid(B[3]-(np.arange(HH//16)*16+8)/160,B[0]+(np.arange(HW//16)*16+8)/160,indexing='ij');gy,gx=np.radians(gy),np.radians(gx);U=np.stack([np.cos(gy)*np.cos(gx),np.cos(gy)*np.sin(gx),np.sin(gy)],-1);E=np.stack([-np.sin(gx),np.cos(gx),0*gx],-1);N=np.cross(U,E);sx,sy,sz=[(v@sun).astype(np.float32) for v in(E,N,U)]
    top,gr=shade(TT,AA,kx.astype(np.float32),ky,sx,sy,sz);full=lambda v:rs(v,HW,HH);se=full(sz)
    air=np.array([.0058,.0135,.0331],np.float32)*8*1.6+.004*np.array([1,1,1],np.float32)
    def sunl(se,h=0.):  # colour and strength of sunlight after its way through the air, at sun height se
        m=1.2533*35/(1+(1.2533*35-1)*np.clip(se,0,1));return np.exp(-air*m[...,None]*np.exp(-h/8.))*np.clip((se+.004)/.02,0,1)[...,None]
    sky=lambda se:np.clip((se+.12)/.30,0,1)[...,None]**1.6*np.array([.045,.075,.14],np.float32) # light from the sky itself, a little after sunset too
    SG=sunl(se);SH=sunl(se+.055,7.) # high smoke sees the sun after the ground has lost it
    gyT,gxT=np.gradient(nd.gaussian_filter(TT,1.3));nx,ny=-gxT/kx[:,None].astype(np.float32),gyT/ky;nn=np.sqrt(nx*nx+ny*ny+1);lam=np.clip((nx*full(sx)+ny*full(sy)+full(sz)+.02)/nn,0,1.3)
    scar=np.clip(nd.gaussian_filter(fire,14)*4+.8*nd.gaussian_filter(fire,45)*4,0,1)*np.clip(.65+.45*n1,0,1)*(1-sea);g=base*(1-.62*scar[...,None])+np.array([.028,.02,.015],np.float32)*.62*scar[...,None]
    dn=np.clip((.10-se)/.16,0,1) # how far into the night
    ground=g*(SG*(np.clip(se,0,1)**.75)[...,None]*1.45*gr[...,None]+sky(se)*1.3)
    h0=np.maximum(0,rs(nd.gaussian_filter(fire[::4,::4],8),HW,HH));old=nd.gaussian_filter(np.clip(h0*9,0,1),3)[...,None];al=np.array([.165,.150,.122],np.float32)*(1+.22*n1[...,None])*(1-.62*old);ca=np.array([.88,.89,.92],np.float32);wc=(ch/np.maximum(ch+sm,1e-3))[...,None];alb=al*(1-wc)+ca*wc
    up_=alb*(SH*(lam*top)[...,None]*1.5+sky(se+.05)*1.6)
    # fires, their glow, and the towns
    rr=np.random.default_rng(5);E=np.zeros((HH,HW),np.float32);F=[]
    ys,xs=np.nonzero(fire[::4,::4]>.12);pk=rr.permutation(len(xs))[:3800]
    pts=[(xs[i]*4+rr.normal(0,9),ys[i]*4+rr.normal(0,9),min(3.,.25*rr.pareto(1.4)+.2)) for i in pk]
    for x,y,w in src:pts+=[((x-B[0])*160+rr.normal(0,16),(B[3]-y)*160+rr.normal(0,11),min(4.,.5*rr.pareto(1.4)+.5)*w) for _ in range(26)]
    for x,y,w in pts:
        i,j=int(x),int(y)
        if 3<i<HW-3 and 3<j<HH-3 and sea[j,i]<.4:E[j-1:j+2,i-1:i+2]+=w*np.array([[.3,.7,.3],[.7,1,.7],[.3,.7,.3]],np.float32);F.append([round(B[0]+x/160,3),round(B[3]-y/160,3),round(float(w),2)])
    E4=E.reshape(HH//4,4,HW//4,4).mean((1,3));q=lambda s:np.maximum(0,rs(nd.gaussian_filter(E4,s/4),HW,HH));h1,h2=q(6. if LOOK=='dusk' else 4.),q(34.)*(LOOK=='dusk');hot=np.array([1.,.40,.09],np.float32);low=1. if LOOK=='dusk' else 9.
    ground+=np.clip(E,0,5)[...,None]*(np.array([1.,.40,.08],np.float32)*(1.1+.5*dn[...,None]) if LOOK=='dusk' else np.array([1.6,.42,.04],np.float32))+(h1*2.4+h2*1.5)[...,None]*hot*(.02+.98*dn[...,None]**1.5)*low
    up_+=(h1*3.2+h2*5.)[...,None]*hot*np.array([1,.8,.7],np.float32)*(.02+.98*dn[...,None]**1.5)*(1-wc)
    nl=np.clip(cr(lin('/tmp/nasa/nl.jpg')@np.array([.3,.59,.11],np.float32))-.035,0,1);li=nl*.9+nd.gaussian_filter(nl,5)*.9;dk=np.clip(1-(h2*7),.1,1);ground+=g*(dn*.030)[...,None]*np.array([.55,.8,1.25],np.float32)*(1 if LOOK=='dusk' else 0)+(li*dk*dn**1.5)[...,None]*np.array([1,.62,.27],np.float32)*.11+(dn*.0022)[...,None]*np.array([.5,.8,1.6],np.float32)
    up_+=(ch*dn*.011)[...,None]*np.array([.6,.8,1.3],np.float32)
    hi=np.concatenate([np.moveaxis(ground,-1,0),np.moveaxis(up_,-1,0)]).astype(np.float32)
    def far(a,c,l0,l1,b0,b1):  # the wider lands and the rest of the globe, simply lit
        h,w=c.shape;y,x=np.meshgrid(np.radians(b1-(np.arange(h)+.5)/h*(b1-b0)),np.radians(l0+(np.arange(w)+.5)/w*(l1-l0)),indexing='ij');s=(np.cos(y)*np.cos(x)*sun[0]+np.cos(y)*np.sin(x)*sun[1]+np.sin(y)*sun[2]).astype(np.float32);d=np.clip((.10-s)/.16,0,1)[...,None]
        a=a*(1-c[...,None])+.88*c[...,None];return np.moveaxis(a*(sunl(s)*np.clip(s,0,1)[...,None]*1.45+sky(s)*1.4)+d*.002*np.array([.5,.8,1.6],np.float32),-1,0).astype(np.float32),d
    L,d=far(grade(bm)[0],np.clip(cl*1.2,0,.95),-40,75,20,75);L+=np.moveaxis((np.clip(lin('/tmp/nasa/nl.jpg')@np.array([.3,.59,.11],np.float32)-.035,0,1)*.16)[...,None]*d**1.5*np.array([1,.62,.27],np.float32),-1,0)
    bw=lin('/tmp/nasa/bmw.jpg');cw=np.asarray(I.open('/tmp/nasa/clw.jpg').resize((bw.shape[1],bw.shape[0]))).astype(np.float32)/255;mn,mx=cw.min(-1),cw.max(-1);cw=np.clip((mn-.36)/.5,0,1)*np.clip((.16-(mx-mn))/.08,0,1);G,_=far(grade(bw)[0],cw,-180,180,-90,90)
    c=[(0,W//2,0,W),(round(W*40/360),round(W*130/360),round(W*80/360),round(W*280/360))][bool(os.environ.get('CROP'))];out=np.zeros((c[1]-c[0],c[3]-c[2],3),np.float32);render(dict(day=5.,dusk=6.5)[LOOK],W,W//2,R,H,bas,TILT,sun,hi,TT,AA,G,L,np.array(B,float),out,*c);np.save(O+f'{"far" if os.environ.get("CROP") else "pano"}_{LOOK}{SUFFIX}.npy',out.astype(np.float16))
    # where every fire stands in the view, for the twinkling
    d=[]
    for x,y,w in F:
        a,b=rad(y),rad(x);p=np.array([cos(a)*cos(b),cos(a)*sin(b),sin(a)])*(R+1)-up*(R+H);p/=np.linalg.norm(p);u,v,t=p@ea,p@no,p@up;ct,st=cos(TILT),sin(TILT);se_=float(np.array([cos(a)*cos(b),cos(a)*sin(b),sin(a)])@sun);d.append([round(float(q),5) for q in(u,v*ct-t*st,v*st+t*ct)]+[w,round(float(np.clip((.10-se_)/.16,0,1)),2)])
    s=[sun@ea,sun@no,sun@up];s=[s[0],s[1]*cos(TILT)-s[2]*sin(TILT),s[1]*sin(TILT)+s[2]*cos(TILT)];cn=-up;cn=[cn@ea,cn@no,cn@up];cn=[cn[0],cn[1]*cos(TILT)-cn[2]*sin(TILT),cn[1]*sin(TILT)+cn[2]*cos(TILT)];json.dump(dict(centre=[float(v) for v in cn],cos=float((1-(R/(R+H))**2)**.5),sun=[float(v) for v in s],fires=d),open(O+f'fires_{LOOK}{SUFFIX}.json','w'));print(LOOK,'sun in the wheel frame',s,len(d),'fires')
if __name__=='__main__':main()
