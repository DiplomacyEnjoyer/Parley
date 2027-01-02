# Floors for plan_lux.py, one family of woods: map room (quiet), passages (plain herringbone) and four for the saloon -> /tmp/bld/lf_map.png (4x4 m, repeats), lf_plain.png (4x4 m, repeats), lf_1..4.png (x -5.6..5.6, y -18.4..-6.5)
import numpy as np
from PIL import Image
from scipy import ndimage as nd
S=190;rng=np.random.default_rng(7);c=lambda *v:np.array(v,float)/255
MAPLE,OAK,MAHO,WALN,EBON,BRAS,NAVY,GREE,CREM=c(226,202,160),c(186,142,92),c(120,58,32),c(74,42,26),c(34,24,20),c(206,160,78),c(26,40,80),c(24,74,56),c(232,222,198)
def grid(w,h):W,H=int(w*S),int(h*S);return np.meshgrid((np.arange(W)+.5)/S,(H-np.arange(H)-.5)/S)
def grain(shape,ang):  # wood grain running along x (ang 0) or y (1), wraps at the edges
    n=nd.gaussian_filter(rng.normal(size=shape),(1.1,34) if ang==0 else (34,1.1),mode='wrap');m=nd.gaussian_filter(rng.normal(size=shape),(5,120) if ang==0 else (120,5),mode='wrap');return n/n.std()*.6+m/m.std()*.6
aa=1.2/S;st=lambda d:np.clip(.5-d/aa,0,1)
def over(I,col,a):return I*(1-a[...,None])+(col if np.ndim(col)==3 else np.asarray(col)[None,None])*a[...,None]
def wood(col,g,v=0,k=.075):return np.asarray(col)*(1+k*g+v)[...,None]
def checks(x,y,s,A,B,k=.07):  # boards of two woods, the grain turning from one to the next
    i,j=np.floor(x/s).astype(int),np.floor(y/s).astype(int);e=(i+j)%2==0;g0,g1=grain(x.shape,0),grain(x.shape,1);T=rng.normal(size=(64,64))*.035;v=T[i%int(round(4/s)) if 1 else i,j%int(round(4/s))];I=np.where(e[...,None],wood(A,g0,v,k),wood(B,g1,v,k));u=np.minimum(np.abs((x/s)%1-.5),np.abs((y/s)%1-.5));f=np.maximum(np.abs((x/s)%1-.5),np.abs((y/s)%1-.5));return I*(1-.35*np.clip((f-.494)/.006,0,1))[...,None]
def herring(x,y,col,w=.10,n=5,k=.08,spread=.07):  # herringbone: blocks w wide, n times as long
    i,j=np.floor(x/w).astype(int),np.floor(y/w).astype(int);r=(i-j)%(2*n);hz=r<n;a=np.where(hz,i-r,i);b=np.where(hz,j,j-(2*n-1-r));P=int(round(4/w));T=rng.normal(size=(P,P))*spread;v=T[a%P,b%P];g0,g1=grain(x.shape,0),grain(x.shape,1);fx,fy=(x/w)%1,(y/w)%1
    I=np.where(hz[...,None],wood(col,g0,v,k),wood(col,g1,v,k));ln=np.where(hz,np.minimum(fy,1-fy),np.minimum(fx,1-fx));return I*(1-.35*np.clip(1-ln/.05,0,1))[...,None]
def star(I,x,y,R,n,cols,inner=.42,off=0.,g=None):  # a star of n points, each half light and half dark
    r=np.hypot(x,y);t=(np.arctan2(x,y)-off)%(2*np.pi/n);h=np.pi/n;d=np.where(t>h,2*h-t,t);ri=R*inner;den=np.sin(d)*(R-ri*np.cos(h))+np.cos(d)*ri*np.sin(h);edge=R*ri*np.sin(h)/den;a=st(r-edge)
    for s_,col in((t<=h,cols[0]),(t>h,cols[1])):I=over(I,wood(col,g) if g is not None else col,a*s_)
    return I
def ring(I,r,r0,r1,col):return over(I,col,st(r0-r)*st(r-r1))
def save(I,n):Image.fromarray((I.clip(0,1)*255).astype('uint8')).save('/tmp/bld/%s.png'%n)
x,y=grid(4,4);save(checks(x,y,.5,MAPLE*.97,(MAPLE*.45+OAK*.55),.045),'lf_map');save(herring(x,y,OAK*.80+MAHO*.12),'lf_plain')
X,Y=grid(11.2,11.9);x,y=X-5.6,Y-5.8;r=np.hypot(x,y);ed=np.minimum(5.6-np.abs(x),np.minimum(Y,11.9-Y));g=grain(x.shape,0);g2=grain(x.shape,1)
def border(I,a=MAHO,b=BRAS,w=.34):
    I=over(I,wood(a,np.where(np.abs(x)>np.abs(y),g2,g)),st(ed-w));return over(I,b,st(w+.035-ed)*st(ed-w-.06)) if 0 else over(over(I,b,st(np.abs(ed-w)-.012)),b,st(np.abs(ed-w-.11)-.006))
# 1 inlaid wood: herringbone with a compass star in five woods
I=herring(X,Y,OAK*.86+MAHO*.10);R=2.55;I=over(I,wood(MAPLE*.93,g2),st(r-R));I=ring(I,r,R-.02,R+.14,WALN);I=ring(I,r,R+.03,R+.05,BRAS);I=ring(I,r,R-.16,R-.14,WALN)
for n,q,inn,cols,o in((32,.90,.80,(OAK,OAK*.8),np.pi/32),(16,.93,.55,(MAHO*1.3,OAK),np.pi/16),(8,.94,.42,(MAHO,MAPLE),np.pi/8),(4,1.0,.0,(0,0),0)):
    if inn:I=star(I,x,y,R*q*.97,n,cols,inn,o,g2)
for o,q,cols in((np.pi/4,.80,(MAHO,CREM)),(0,.97,(EBON*1.2,MAPLE*1.03))):I=star(I,x,y,R*q,4,cols,.24,o,g2)
save(border(I),'lf_1')
# 2 wooden checkers, maple and mahogany, a dark round with a small star
I=checks(X+.1,Y+.1,.56,MAPLE*.90+OAK*.08,MAHO*1.08);R=1.75;I=over(I,wood(WALN,g2),st(r-R));I=ring(I,r,R-.09,R-.06,BRAS);I=ring(I,r,R-.02,R+.03,BRAS)
I=star(I,x,y,R*.80,8,(OAK,MAPLE),.40,np.pi/8,g2);I=star(I,x,y,R*.90,4,(MAHO,CREM),.24,0,g2);save(border(I,WALN),'lf_2')
# 3 the Iron Wheel's checkers, green and cream, in a mahogany frame
k=rng.normal(size=x.shape);m=sum(nd.gaussian_filter(k,s)/nd.gaussian_filter(k,s).std() for s in(40,16,6));e=((np.floor((x+.35)/.7)+np.floor((y+.35)/.7))%2==0);I=np.where(e[...,None],GREE*(1+.07*m[...,None]),CREM*.95*(1+.018*m[...,None]));R=1.9;I=over(I,GREE*.8,st(r-R));I=ring(I,r,R-.02,R+.03,BRAS);I=ring(I,r,R-.17,R-.14,CREM);save(border(I),'lf_3')
# 4 dark walnut with lines of inlaid brass: a sunburst over the whole floor
t=np.arctan2(x,y);I=herring(X,Y,WALN*1.12,w=.10,k=.10,spread=.10);R=1.15;k=32;d=np.abs(((t/(2*np.pi/k))+.5)%1-.5)*(2*np.pi/k)*r;ray=(np.floor(t/(2*np.pi/k)+.5)%2==0);L=np.where(ray,5.0,3.9);w=.055*np.clip(1-(r-R)/(L-R),0,1);I=over(I,BRAS*.92,st(d-w)*st(R-r)*st(r-L))
for q,w in((5.05,.012),(3.9,.008),(2.6,.008)):I=over(I,BRAS*.92,st(np.abs(r-q)-w)*st(np.abs(x)-5.25))
I=over(I,wood(EBON*1.25,g2),st(r-R));I=over(I,BRAS*.95,st(np.abs(r-R)-.03));I=star(I,x,y,R*.86,8,(BRAS*.95,OAK*.9),.40,0);I=star(I,x,y,R*.30,16,(WALN,EBON),.9);save(border(I,EBON*1.3),'lf_4')
