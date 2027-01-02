# The smoke that stands over the country between turns: eight still pictures, each of something else burning, from the same simulation as the explosions (smoke.py).
#   python after.py <work folder> [names...]      makes them (each about two minutes; FINE=96 for a quick look)
#   python after.py sheet <work folder> after_smoke.webp                     puts them into one picture, 4 x 2 cells of 256 x 256
# red: light on the smoke, green: how black it is at that place, blue: how much one can see through. The foot of each lies in the middle of the lower edge, or left of it; the wind blows to the right
import sys,os,re,numpy as np
here=os.path.dirname(os.path.abspath(__file__));N=int(os.environ.get('FINE',192))
src=open(here+'/smoke.py').read().split("if __name__=='__main__':")[0]
for x,y in [('NX,NY,NZ=128,72,128',f'NX,NY,NZ={N},{N//12*5},{N}'),('np.zeros((128,128,3)',f'np.zeros(({N},{N},3)'),('prange(128)',f'prange({N})'),('range(128)',f'range({N})'),('range(150)',f'range({N*9//10})'),('d=n-72.',f'd=n-{N*9//20}.'),('(113-py)',f'({N*24//25}-py)'),(',cache=True',''),
    ('U=[z.u,z.v,z.w]','U=[z.u+z.W,z.v,z.w]')]: assert x in src,x; src=src.replace(x,y) # the wind carries everything along, but is no part of what the walls of the box hold back: so the smoke leaves the box at the side
exec(compile(src,'smoke_fine','exec'))
# name: seconds, how the air behaves, how thick it is, and where it burns: [x, y, radius, smoke, heat, when it burns (on, every)]
W={'depot':(8.5,dict(rise=1.05,cool=.42,burn=9,thin=.05,swirl=.9,wind=0.095),.55,[(-.27,0,.060,1,2.6,None),(-.22,.04,.045,1,2.2,None)]), # oil or shells: thick, black, tall
 'town':(8,dict(rise=0.95,cool=.60,burn=9,thin=.10,swirl=.8,wind=0.085),.30,[(-.36,.03,.040,.9,2.0,None),(-.24,-.05,.050,1,2.3,None),(-.12,.05,.030,.8,1.9,None),(-.02,-.02,.035,.7,1.7,None)]), # many houses: several feet that run into one
 'bent':(8,dict(rise=1.15,cool=.75,burn=9,thin=.13,swirl=.8,wind=0.12),.26,[(-.40,0,.045,1,2.1,None)]), # one fire in a strong wind
 'wisp':(9.5,dict(rise=1.25,cool=.45,burn=9,thin=.12,swirl=.45,wind=0.05),.22,[(-.26,0,.028,.9,2.6,None)]), # a ruin that smoulders
 'fields':(7.5,dict(rise=0.4,cool=.9,burn=9,thin=.10,swirl=.6,wind=0.14),.16,[(-.40+.13*i,.08*(-1)**i,.040,.7,1.1,(.5+.1*i,1.)) for i in range(5)]), # grass and hedges: low, wide, pale
 'forest':(8.5,dict(rise=0.85,cool=.55,burn=9,thin=.10,swirl=.9,wind=0.085),.24,[(-.40+.10*i,.07*(-1)**i,.045,.9,1.6+.5*(i%2),None) for i in range(5)]), # a wood: a broad wall
 'dying':(9,dict(rise=1.15,cool=.55,burn=9,thin=.14,swirl=.7,wind=0.075),.20,[(-.33,0,.045,1,2.8,(.5,1.25))]), # a fire that comes in puffs
 'two':(8,dict(rise=1.05,cool=.50,burn=9,thin=.10,swirl=.8,wind=0.075),.34,[(-.34,0,.030,1,2.3,None),(.04,.03,.050,1,2.5,None)])} # two fires of unequal size
if sys.argv[1]=='sheet':
    from PIL import Image
    S=np.zeros((512,1024,3),np.uint8)
    for i,k in enumerate(W):
        P=np.load(f'{sys.argv[2]}/after_{k}.npy');e=np.clip(np.arange(N)/(N/14),0,1)*np.clip(np.arange(N)[::-1]/(N/5),0,1)**1.2;P=P*e[None,:,None]*(np.clip(np.arange(N)/(N/8),0,1)**1.3)[:,None,None]*np.clip(np.arange(N)[::-1]/(N/40),0,1)[:,None,None]
        P=np.stack([np.asarray(Image.fromarray(P[...,c].astype(np.float32)).resize((252,252),Image.BICUBIC)) for c in range(3)],-1);A=np.clip(P[...,2],0,1);L=np.clip(P[...,0]/np.maximum(A,2e-3)*(A>.004),0,1)
        C=np.zeros((256,256,3));C[2:-2,2:-2]=np.stack([L,A**2,A],-1);y,x=divmod(i,4);S[y*256:y*256+256,x*256:x*256+256]=np.round(C*255)
    Image.fromarray(S).save(sys.argv[3],lossless=True,quality=100,method=6)
else:
    for n,k in enumerate(W):
        if len(sys.argv)>2 and k not in sys.argv[2:]: continue
        sec,o,thick,src_=W[k];o=dict(o);z=Box(70+n);dt=.03*192/max(N,128);wind=o.pop('wind');z.W=(wind*(.45+1.1*z.Z**.6)).astype(np.float32);top=np.clip((1-z.Z)/.22,0,1)**.5;side=np.clip((z.X+.5)/.05,0,1)*np.clip((.5-z.X)/.05,0,1);thick*=192/N
        for f in range(int(sec/dt)):
            for q,(x,y,r,s,t,on) in enumerate(src_):
                if on and ((z.time+q*.37)%on[1])>on[0]: continue
                z.ball(x+.3*r*np.sin(z.time*5+q),y+.3*r*np.cos(z.time*4+q),.02,r*(.85+.25*np.sin(z.time*7+2*q)),s,t*.10,0,0,(0,0,.03),rough=.9,mix=.05)
            if f%2==0: np.copyto(z.n,np.roll(z.n,(1,1,2),(0,1,2)))
            z.step(dt,**o);z.w*=1-dt*4*(1-top);z.t*=1-dt*6*(1-top);z.u*=1-dt*4*(1-side);z.s*=1-dt*2.5*(1-top)
        el=np.deg2rad(8);l=np.array([-.62,-.38,.68]);l/=np.linalg.norm(l);P=march(z.s,z.h,np.cos(el),np.sin(el),*l,thick);np.save(f'{sys.argv[1]}/after_{k}.npy',P);print(k,P.max((0,1)),flush=True)
