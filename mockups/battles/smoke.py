# Makes the moving pictures of explosions and smoke for the battles: a small simulation of hot air in a box, for each kind of explosion another start.
#   python smoke.py <kind|sheet> <work folder> [out file]        needs numpy, scipy, numba, pillow. One kind takes about a minute
# Every kind is 32 pictures of 128 x 128 points, 8 in a row. red: light on the smoke, green: fire, blue: how much one can see through (0 = clear air)
import sys,numpy as np
from numba import njit,prange
from scipy.fft import dctn,idctn
KINDS=['dirt','boom','puff','gun','chain','plume','bank','water'];FR=32
NX,NY,NZ=128,72,128;H=1/NX # across, away, up
@njit(parallel=True,fastmath=True,cache=True)
def advect(f,u,v,w,dt,out):
    k=dt/H
    for i in prange(NX):
        for j in range(NY):
            for l in range(NZ):
                x=min(max(i-u[i,j,l]*k,0),NX-1.001);y=min(max(j-v[i,j,l]*k,0),NY-1.001);z=min(max(l-w[i,j,l]*k,0),NZ-1.001)
                a=int(x);b=int(y);c=int(z);x-=a;y-=b;z-=c
                out[i,j,l]=((f[a,b,c]*(1-x)+f[a+1,b,c]*x)*(1-y)+(f[a,b+1,c]*(1-x)+f[a+1,b+1,c]*x)*y)*(1-z)+((f[a,b,c+1]*(1-x)+f[a+1,b,c+1]*x)*(1-y)+(f[a,b+1,c+1]*(1-x)+f[a+1,b+1,c+1]*x)*y)*z
@njit(parallel=True,fastmath=True,cache=True)
def sharpen(f,g,b,u,v,w,dt,out): # MacCormack: what the simple step smeared comes back, within its neighbours
    k=dt/H
    for i in prange(NX):
        for j in range(NY):
            for l in range(NZ):
                x=min(max(i-u[i,j,l]*k,0),NX-1.001);y=min(max(j-v[i,j,l]*k,0),NY-1.001);z=min(max(l-w[i,j,l]*k,0),NZ-1.001);a=int(x);bb=int(y);c=int(z)
                lo=1e9;hi=-1e9
                for p in range(2):
                    for q in range(2):
                        for r in range(2):
                            t=f[a+p,bb+q,c+r];lo=min(lo,t);hi=max(hi,t)
                out[i,j,l]=min(max(g[i,j,l]+.5*(f[i,j,l]-b[i,j,l]),lo),hi)
@njit(parallel=True,fastmath=True,cache=True)
def march(s,h,ca,sa,lx,ly,lz,thick): # a picture from slightly above; light from the upper left
    img=np.zeros((128,128,3),np.float32);L=np.zeros((NX,NY,NZ),np.float32)
    for i in prange(NX):
        for j in range(NY):
            for l in range(NZ):
                if s[i,j,l]<1e-3: continue
                t=0.;x=float(i);y=float(j);z=float(l)
                for n in range(26):
                    x+=lx*2.4;y+=ly*2.4;z+=lz*2.4
                    if x<0 or y<0 or z<0 or x>=NX or y>=NY or z>=NZ: break
                    t+=s[int(x),int(y),int(z)]*2.4
                L[i,j,l]=.82*np.exp(-t*thick*.30)+.18*np.exp(-t*thick*.05)*(.55+.45*l/NZ)
    for px in prange(128):
        for py in range(128):
            T=1.;c=0.;f=0.
            for n in range(150):
                d=n-72.;x=px;y=NY/2+d*ca;z=(113-py)/ca-d*sa # along the ray, away from the eye; the ground's middle lies 14 points above the lower edge
                if z<0 or z>=NZ-1 or y<0 or y>=NY-1: continue
                a=int(min(px,NX-2));b=int(y);e=int(z);fy=y-b;fz=z-e
                q=(s[a,b,e]*(1-fy)+s[a,b+1,e]*fy)*(1-fz)+(s[a,b,e+1]*(1-fy)+s[a,b+1,e+1]*fy)*fz
                g=h[a,b,e]*(1-fz)+h[a,b,e+1]*fz
                if q<1e-3 and g<1e-3: continue
                o=1-np.exp(-q*thick);c+=T*o*L[a,b,e];f+=T*g*.16;T*=1-o
            img[py,px,0]=c;img[py,px,1]=f;img[py,px,2]=1-T
    return img
class Box:
    def __init__(z,seed):
        z.r=np.random.default_rng(seed);S=(NX,NY,NZ);z.u,z.v,z.w,z.s,z.t,z.h=[np.zeros(S,np.float32) for _ in range(6)];z.X,z.Y,z.Z=np.meshgrid((np.arange(NX)+.5)*H-.5,(np.arange(NY)+.5)*H-NY*H/2,(np.arange(NZ)+.5)*H,indexing='ij',sparse=True)
        e=[2-2*np.cos(np.pi*np.arange(n)/n) for n in S];z.e=(e[0][:,None,None]+e[1][None,:,None]+e[2][None,None,:]).astype(np.float32);z.e[0,0,0]=1;z.parts=[];z.time=0
        n=z.r.standard_normal((NX//4+1,NY//4+1,NZ//4+1));from scipy.ndimage import zoom,gaussian_filter;z.n=zoom(n,4,order=1)[:NX,:NY,:NZ].astype(np.float32)+.6*gaussian_filter(z.r.standard_normal(S),1.2).astype(np.float32)*4
    def ball(z,x,y,zz,r,s=0,t=0,h=0,out=0,vel=(0,0,0),rough=.35,flat=1,mix=0):
        dx,dy,dz=z.X-x,z.Y-y,(z.Z-zz)*flat;d=np.sqrt(dx*dx+dy*dy+dz*dz)+1e-6;k=np.clip((1-d/r+rough*z.n*.5)*3,0,1).astype(np.float32)
        z.s=np.maximum(z.s,s*k);z.t+=t*k;z.h=np.maximum(z.h,h*k*np.clip(.62+.42*np.roll(z.n,9,0),.12,1.3))
        if mix: z.u+=mix*k*np.roll(z.n,17,1);z.v+=mix*k*np.roll(z.n,31,2);z.w+=mix*k*np.roll(z.n,23,0)*.7
        if out: q=out*k*np.minimum(1,d/r*1.5)/d;z.u+=(dx*q).astype(np.float32);z.v+=(dy*q).astype(np.float32);z.w+=(dz*q).astype(np.float32)
        if any(vel): z.u+=vel[0]*k;z.v+=vel[1]*k;z.w+=vel[2]*k
    def throw(z,n,x,y,zz,speed,lean,s,h=0,size=.012,life=1.,drag=.6): # clods, drops, burning pieces: they fly their own way and leave a trail
        for _ in range(n):
            a=z.r.uniform(0,2*np.pi);e=np.deg2rad(z.r.uniform(*lean));v=speed*z.r.uniform(.45,1.);z.parts.append([x,y,zz,v*np.cos(e)*np.cos(a),v*np.cos(e)*np.sin(a)*.8,v*np.sin(e),s,h,size*z.r.uniform(.6,1.4),life*z.r.uniform(.5,1.),0,drag])
    def fly(z,dt,g):
        keep=[]
        for p in z.parts:
            for _ in range(3):
                q=dt/3
                p[5]-=g*q;f=1-p[11]*q;p[3]*=f;p[4]*=f;p[5]*=f;p[0]+=p[3]*q;p[1]+=p[4]*q;p[2]+=p[5]*q;p[10]+=q
                if p[2]<0 or p[10]>p[9]: break
                i,j,l=[int(c) for c in((p[0]+.5)/H,(p[1]+NY*H/2)/H,p[2]/H)];m=int(np.ceil(p[8]/H))+1
                if not(m<i<NX-m and m<j<NY-m and l<NZ-m): break
                c=(slice(i-m,i+m+1),slice(j-m,j+m+1),slice(max(0,l-m),l+m+1));A,B,C=np.ogrid[-m:m+1,-m:m+1,max(0,l-m)-l:m+1];k=np.clip(1.4-np.sqrt(A*A+B*B+C*C)*H/p[8],0,1)*(1-p[10]/p[9])**.5
                z.s[c]=np.maximum(z.s[c],p[6]*k);z.h[c]=np.maximum(z.h[c],p[7]*k)
                z.u[c]+=(p[3]-z.u[c])*k*.25;z.v[c]+=(p[4]-z.v[c])*k*.25;z.w[c]+=(p[5]-z.w[c])*k*.25
            else: keep.append(p)
        z.parts=keep
    def step(z,dt,rise=1.,cool=1.2,burn=2.,thin=.25,swirl=.35,wind=0,fall=0,g=1.6):
        z.fly(dt,g);z.w+=dt*(rise*z.t-fall*z.s)
        if wind: z.u+=(wind*(.25+np.minimum(1.6,z.Z*2.2))-z.u)*min(1,dt*1.1)
        c=lambda f,a:np.gradient(f,axis=a);ox,oy,oz=c(z.w,1)-c(z.v,2),c(z.u,2)-c(z.w,0),c(z.v,0)-c(z.u,1);m=np.sqrt(ox*ox+oy*oy+oz*oz);nx,ny,nz=c(m,0),c(m,1),c(m,2);q=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-4;k=swirl*dt/H*.12*np.minimum(1,z.s*4+z.t)
        z.u+=k*(ny*oz-nz*oy)/q;z.v+=k*(nz*ox-nx*oz)/q;z.w+=k*(nx*oy-ny*ox)/q
        d=np.zeros_like(z.u);d[1:]+=z.u[1:]-z.u[:-1];d[:,1:]+=z.v[:,1:]-z.v[:,:-1];d[:,:,1:]+=z.w[:,:,1:]-z.w[:,:,:-1];d[0]+=z.u[0];d[:,0]+=z.v[:,0];d[:,:,0]+=z.w[:,:,0]
        p=idctn(-dctn(d,workers=2)/z.e,workers=2).astype(np.float32);z.u[:-1]-=p[1:]-p[:-1];z.v[:,:-1]-=p[:,1:]-p[:,:-1];z.w[:,:,:-1]-=p[:,:,1:]-p[:,:,:-1];z.w[:,:,0]=np.maximum(0,z.w[:,:,0])
        U=[z.u,z.v,z.w];o=[np.empty_like(z.u) for _ in range(6)]
        for i,f in enumerate([z.u,z.v,z.w,z.t]): advect(f,*U,dt,o[i])
        new=[]
        for f in(z.s,z.h): a,b,r=np.empty_like(f),np.empty_like(f),np.empty_like(f);advect(f,*U,dt,a);advect(a,-U[0],-U[1],-U[2],dt,b);sharpen(f,a,b,*U,dt,r);new.append(r)
        z.u,z.v,z.w,z.t=o[:4];z.s,z.h=new;z.t*=np.exp(-dt*cool);z.h*=np.exp(-dt*burn);z.s*=np.exp(-dt*thin);z.u*=1-.25*dt;z.v*=1-.25*dt;z.w*=1-.25*dt;z.time+=dt
def make(kind,out):
    z=Box({k:i+11 for i,k in enumerate(KINDS)}[kind]);R=z.r;thick=.32;o={};sec=3.2
    if kind=='dirt': # a shell in a field: earth thrown out sideways in a low fan, dust that stays on the ground
        sec=2.6;z.ball(0,0,.02,.09,1,.9,1.6,.9,(0,0,.5));z.throw(90,0,0,.02,1.55,(38,86),1.,0,.013,1.1,.8);z.throw(14,0,0,.02,1.0,(30,75),.9,1.2,.010,.5);o=dict(rise=.55,cool=2.6,burn=5,thin=.55,swirl=.5,g=2.2,wind=.05);each=lambda t:t<.25 and z.ball(0,0,.02,.16,.8,0,0,.35,rough=.8,flat=2.6)
    if kind=='boom': # a store of shells: a short flash, then earth, beams and smoke torn outward in all directions. It must never roll up into a ball on a stem, which looks like an atom bomb: little heat
        sec=3.6;z.ball(0,0,.04,.11,1,.55,1.7,1.6,(.1,0,.1),rough=1.1,flat=1.7,mix=.5);z.throw(85,0,0,.03,1.55,(20,86),1.,0,.014,1.3,.9);z.throw(26,0,0,.03,1.5,(12,75),.8,1.9,.010,.7);o=dict(rise=.16,cool=1.8,burn=3.2,thin=.55,swirl=.9,g=2.5,wind=.07);each=lambda t:t<.22 and z.ball(.10*np.sin(t*50),.05*np.cos(t*33),.03,.13,1,.02,.7,0,(.05,0,.12),rough=1.1,flat=2.2,mix=.25)
    if kind=='puff': # shrapnel: bursts in the air, a round ragged ball that drifts off
        sec=3.;z.ball(0,0,.56,.085,1,.5,2.2,1.5,(.25,0,-.1),rough=.8);z.throw(26,0,0,.56,.95,(-60,60),.8,.6,.009,.35,2.5);o=dict(rise=.35,cool=1.5,burn=7,thin=.35,swirl=.9,wind=.10,g=.5);each=lambda t:0
    if kind=='gun': # a heavy gun: a tongue of fire to one side, then a bank of smoke that rolls on and lifts
        sec=3.;o=dict(rise=.40,cool=1.2,burn=6,thin=.42,swirl=.9,wind=.10);each=lambda t:t<.20 and z.ball(-.36+t*1.1,.02*np.sin(t*90),.11+.05*t,.055+.16*t,1,.12,2.8,.2,(.75,0,.10),rough=1.1,mix=.22)
    if kind=='chain': # a street or a train of wagons: one blast after another, each at another place and of another size
        sec=4.2;B=[(0.,-.27,.075),(.45,.02,.055),(.75,.27,.10),(1.35,-.08,.085),(1.9,.16,.05)];hit=set();o=dict(rise=.18,cool=1.9,burn=3.6,thin=.55,swirl=.8,g=2.5,wind=.06)
        def each(t):
            for n,(a,x,r) in enumerate(B):
                r*=1.25
                if t>=a and n not in hit: hit.add(n);y=R.uniform(-.08,.08);z.ball(x,y,.04,r,1,.5,1.8,1.2,(R.uniform(-.3,.3),0,.2),rough=1.1,flat=1.6,mix=.45);z.throw(34,x,y,.03,1.45,(35,88),1.,0,.012,1.1,.9);z.throw(8,x,y,.03,1.2,(25,80),.8,1.6,.009,.6)
                if a<t<a+.3: z.ball(x,0,.02,r*.8,.9,.02,.7,0,(.05,0,.08),rough=1.,flat=2.)
    if kind=='plume': # something that burns on: flames at the foot, black smoke that leans with the wind
        sec=8.;o=dict(rise=.52,cool=.66,burn=4.2,thin=.20,swirl=.9,wind=.21);each=lambda t:(z.ball(-.20+.02*np.sin(t*7),.02*np.cos(t*5),.03,.055+.015*np.sin(t*9),1,.10,1.9,0,(0,0,.02),rough=.9,mix=.05),np.copyto(z.n,np.roll(z.n,(1,1,2),(0,1,2))))
    if kind=='bank': # the smoke of many small guns: low, wide, pale, with sparks of fire in it
        sec=6.;o=dict(rise=.22,cool=.9,burn=6,thin=.22,swirl=.8);P=[(R.uniform(0,3.6),R.uniform(-.28,.28),R.uniform(-.18,.18),R.uniform(.022,.040)) for _ in range(46)]
        def each(t):
            for a,x,y,r in P:
                if a<=t<a+.09: z.ball(x,y,.03,r,.9,.35,2.2,.3,(.22*(1 if a%.2<.1 else -1),0,.10),rough=.8,mix=.08)
    if kind=='water': # the sea: a thin white column that falls back, and spray
        sec=2.6;z.throw(130,0,0,.01,1.75,(74,89),1.,0,.011,1.3,.25);z.throw(60,0,0,.01,.8,(35,75),.8,0,.009,.7,.6);o=dict(rise=0,cool=3,burn=9,thin=1.1,swirl=.25,fall=.55,g=2.3);each=lambda t:t<.2 and (z.throw(40,0,0,.01,1.55,(78,89),1.,0,.011,1.2,.25),z.ball(0,0,.01,.09,.5,0,0,.2,rough=.9,flat=3))
    sub=max(4,int(np.ceil(sec/FR/.022)));dt=sec/FR/sub;pics=[];el=np.deg2rad(16);l=np.array([-.55,-.40,.73]);l/=np.linalg.norm(l)
    if kind=='water': thick=.20
    for f in range(FR):
        for _ in range(sub): each(z.time);z.step(dt,**o)
        pics.append(march(z.s,z.h,np.cos(el),np.sin(el),*l,thick))
    np.save(f'{out}/{kind}.npy',np.array(pics,np.float32));print(kind,sub,'steps; most',[round(float(np.array(pics)[...,i].max()),2) for i in range(3)])
if __name__=='__main__':
    from PIL import Image
    if sys.argv[1]=='sheet':
        S=np.zeros((2048,2048,3),np.uint8);e=np.minimum(1,np.minimum(np.arange(128),np.arange(128)[::-1])/14.)
        for i,k in enumerate(KINDS):
            P=np.load(f'{sys.argv[2]}/{k}.npy');side=(np.minimum(1,np.minimum(np.arange(128),127-np.arange(128))/30.) if k=='bank' else e)[None,None,:,None];top=(np.minimum(1,np.arange(128)/30.)**1.5)[None,:,None,None];P=P*side*top
            A=P[...,2];C=np.stack([P[...,0]/np.maximum(A,1e-3)*(A>.012),1-np.exp(-P[...,1]*.9),A],-1)
            for f in range(FR): y,x=(i//2)*512+(f//8)*128,(i%2)*1024+(f%8)*128;S[y:y+128,x:x+128]=np.round(np.clip(C[f],0,1)*63)*4.05
        Image.fromarray(S).save(sys.argv[3],**({'lossless':True,'quality':100,'method':6} if sys.argv[3].endswith('webp') else {}))
    else: make(sys.argv[1],sys.argv[2])
