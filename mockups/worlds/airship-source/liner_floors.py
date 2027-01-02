# Paints floors for the liner saloon, seen from above: x -8.2..8.2, y -10.2..9.6 (bow at the top) -> /tmp/bld/floor_1..4.png. All could be real and light: thin veneer, inlaid linoleum, painted canvas.
import numpy as np
from PIL import Image
S=140;X0,X1,Y0,Y1=-8.2,8.2,-10.2,9.6;W,H=int((X1-X0)*S),int((Y1-Y0)*S);x,y=np.meshgrid(np.linspace(X0,X1,W),np.linspace(Y1,Y0,H));y=y-.35
rng=np.random.default_rng(4);aa=1.4/S
c=lambda *v:np.array(v,float)/255
def noise(fx,fy,o=5):
    n=np.zeros((H,W))
    for k in range(o):
        a,b=int(fy*2**k)+2,int(fx*2**k)+2;n+=np.asarray(Image.fromarray(rng.random((a,b)).astype(np.float32)).resize((W,H),Image.BICUBIC))/1.8**k
    return (n-n.mean())/n.std()
def over(I,col,a):return I*(1-a[...,None])+(col if np.ndim(col)==3 else np.asarray(col)[None,None])*a[...,None]
step=lambda d:np.clip(.5-d/aa,0,1)   # inside where d<0
r=np.hypot(x,y);t=np.arctan2(x,y)
gA,gB=noise(6,90),noise(90,6)
wood=lambda col,g,k=.07:np.clip(col[None,None]*(1+k*g[...,None]),0,1)
PALE,HONEY,OAK,WAL,EBO=c(214,180,128),c(188,140,84),c(150,100,56),c(92,52,28),c(48,28,18);PEARL=c(214,222,214)
def save(n,I):Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)).save('/tmp/bld/floor_%d.png'%n);print(n)
def ring(I,r0,w,col):return over(I,col,step(np.abs(r-r0)-w/2))
def star(n,R,r_in,off=0):  # signed distance-like: a star with n points; also which half of the point (for the two-tone facets)
    a=(t-off)%(2*np.pi/n)-np.pi/n;a=np.pi/n-np.abs(a);# angle from the nearest point's axis, 0 on the axis
    A=np.pi/n;px,py=r*np.cos(a),r*np.sin(a);bx,by=r_in*np.cos(A),r_in*np.sin(A);nx,ny=by,R-bx;L=np.hypot(nx,ny)
    return (px*nx+py*ny-R*nx)/L,((t-off+np.pi/n)%(2*np.pi/n)>np.pi/n)

# 1 marquetry: herringbone parquet and a great compass rose of veneers under the table
u,v=(x+y)/np.sqrt(2),(x-y)/np.sqrt(2);w=.16;k=5;iu,iv=np.floor(u/w),np.floor(v/w);m=(iu-iv)%(2*k);hor=m<k
idx=np.where(hor,iv*7.13+np.floor((iu-iv)/(2*k))*3.7,iu*5.91+np.floor((iu-iv)/(2*k))*2.3);tone=np.sin(idx*12.9898)*43758.5453;tone-=np.floor(tone)
g=np.where(hor,noise(40,40),noise(41,41));I=np.clip((HONEY[None,None]*(1-tone[...,None])*1.0+OAK[None,None]*1.12*tone[...,None])*(1+.05*g[...,None]),0,1)
e=np.minimum(np.where(hor,v/w-iv,u/w-iu),1-np.where(hor,v/w-iv,u/w-iu))*w;I=over(I,EBO,step(e-.004)*.6)
I=over(I,wood(WAL,gA),step(r-5.3));I=ring(I,5.3,.06,PEARL);I=ring(I,5.12,.03,PALE);I=over(I,wood(HONEY,gB),step(r-4.95))
for n,R,ri,of,c1,c2 in((32,4.9,2.6,np.pi/32,OAK,PALE),(16,4.8,2.0,0,WAL,HONEY),(8,4.9,1.6,np.pi/8,OAK,PALE),(4,5.1,1.25,0,EBO,PALE)):
    d,h_=star(n,R,ri,of);I=over(I,np.where(h_[...,None],wood(c1,gA),wood(c2,gB)),step(d))
save(1,I)
# 2 a painted canvas floor like an old wind chart: deep blue, ivory lines of the winds, no land on it (maps are only ever the live one)
N1,N2,IV,GO,RE=c(20,44,78),c(30,60,98),c(228,216,184),c(196,152,74),c(150,52,38);I=np.clip(N1[None,None]*(1+.10*noise(5,6)[...,None])+.0,0,1)
f=.5+.5*np.sin(r*22);I=over(I,N2,f*.25)
for q in range(8):
    cx,cy=5.6*np.sin(q*np.pi/4+np.pi/8),5.6*1.05*np.cos(q*np.pi/4+np.pi/8)
    for k_ in range(16):
        a=k_*np.pi/16;d=np.abs((x-cx)*np.cos(a)-(y-cy)*np.sin(a));I=over(I,IV if k_%4==0 else GO if k_%2==0 else IV,step(d-(.014 if k_%4==0 else .008))*(.55 if k_%4==0 else .30))
I=over(I,np.clip(N1[None,None]*.92,0,1)*np.ones_like(I),step(r-3.6));I=ring(I,3.6,.10,IV);I=ring(I,3.42,.03,GO);b=step(np.abs(r-3.78)-.10);I=over(I,np.where((np.floor(t/(np.pi/36))%2==0)[...,None],IV[None,None],RE[None,None]),b)
for n,R,ri,of,c1,c2 in((32,3.3,2.2,np.pi/32,GO,N2),(16,3.2,1.7,0,IV,N2),(8,3.35,1.2,np.pi/8,GO,RE),(4,3.55,.95,0,IV,RE)):d,h_=star(n,R,ri,of);I=over(I,np.where(h_[...,None],c1[None,None],c2[None,None]),step(d))
ed=np.minimum(8.05-np.abs(x),9.0-np.abs(y));I=over(I,IV,step(np.abs(ed-.75)-.02));I=over(I,GO,step(np.abs(ed-.62)-.008))
save(2,I)
# 3 inlaid linoleum: clouds in long Art Nouveau curls, parted round the table
C0,C1,C2,C3=c(234,224,200),c(150,184,178),c(74,120,122),c(196,156,84);I=np.clip(C0[None,None]*(1+.015*noise(8,9)[...,None]),0,1)
lay=[]
for row in range(-8,9):
    for q in range(-6,7):
        cx=(q+.5*(row%2))*2.6;cy=row*1.30
        if np.hypot(cx,cy)<3.9:continue
        lay.append((cy,cx))
for cy,cx in sorted(lay,reverse=True):
    s=1 if (int(round(cx*10+cy*10)))%2 else -1;i0,i1=np.clip([int((Y1-.35-cy-1.4)*S),int((Y1-.35-cy+1.4)*S)],0,H);j0,j1=np.clip([int((cx-1.4-X0)*S),int((cx+1.4-X0)*S)],0,W)
    if i1<=i0 or j1<=j0:continue
    X,Y=(x[i0:i1,j0:j1]-cx)*s,y[i0:i1,j0:j1]-cy;R_=np.hypot(X,Y);J=over(I[i0:i1,j0:j1],C0,step(R_-1.30))
    th=np.arctan2(Y,X);sp=(R_-(.34*((th-1.2)%(2*np.pi))/(2*np.pi)))/.34;fr=sp-np.floor(sp)
    J=over(J,C1,step(R_-1.30)*step(1.02-R_));J=over(J,C2,step(np.abs(R_-1.30)-.035));J=over(J,C2,step(np.minimum(fr,1-fr)*.34-.028)*step(R_-1.0));I[i0:i1,j0:j1]=over(J,C3,step(np.abs(R_-1.04)-.012))
I=over(I,np.clip(C2[None,None]*(1+.02*noise(8,8)[...,None]),0,1)*.8,step(r-4.5));I=ring(I,4.5,.09,C3);I=ring(I,4.32,.025,C0);I=over(I,np.clip(C0[None,None],0,1)*np.ones_like(I),step(r-4.0));I=ring(I,4.0,.05,C3)
for q in range(24):
    a=q*np.pi/12;p=r*np.sin(t-a);l=r*np.cos(t-a);d=np.hypot(p*3.2,(l-3.15))-.75;I=over(I,C1 if q%2 else C2,step(d)*(l>0));I=over(I,C3,step(np.abs(d)-.03)*(l>0))
I=over(I,C2,step(r-2.3));I=ring(I,2.3,.05,C3);save(3,I)
# 4 the Iron Wheel's checkers, but in the ship's own woods and colours: lozenges along the ship, small navy squares at the crossings
a_=1.05;b_=1.5;u,v=x/a_+y/b_,x/a_-y/b_;iu,iv=np.floor(u),np.floor(v);tn=np.sin((iu*3.1+iv*17.7)*12.9898)*43758.5453;tn-=np.floor(tn);dk=((iu+iv)%2==0)[...,None]
I=np.where(dk,np.clip(WAL[None,None]*(1.18+.25*tn[...,None])*(1+.06*gB[...,None]),0,1),np.clip(PALE[None,None]*(.93+.12*tn[...,None])*(1+.05*gA[...,None]),0,1))
e=np.minimum(np.minimum(u-iu,1-(u-iu)),np.minimum(v-iv,1-(v-iv)));I=over(I,GO,step((e-.018)*.6)*.9);ru,rv=u-np.round(u),v-np.round(v);d=np.abs(ru+rv)*a_/2+np.abs(ru-rv)*b_/2;I=over(I,GO,step(d-.215));I=over(I,N1,step(d-.185))
I=over(I,wood(N1,noise(30,30),.03),step(r-4.55));I=ring(I,4.55,.09,GO);I=ring(I,4.30,.03,IV);I=ring(I,4.18,.012,IV)
d,h_=star(16,4.05,3.2,0);I=over(I,GO,step(np.abs(d)-.012));save(4,I)
