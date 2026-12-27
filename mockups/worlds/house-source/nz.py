import numpy as np, numba as nb
rng=np.random.default_rng(7); P=np.concatenate([rng.permutation(256)]*2).astype(np.int64); A=rng.random(256)*2*np.pi; GX=np.cos(A); GY=np.sin(A)
@nb.njit(fastmath=True)
def n2(x,y):  # gradient noise with derivatives
    ix=int(np.floor(x));iy=int(np.floor(y));fx=x-ix;fy=y-iy;ix&=255;iy&=255
    a=P[P[ix]+iy];b=P[P[(ix+1)&255]+iy];c=P[P[ix]+((iy+1)&255)];d=P[P[(ix+1)&255]+((iy+1)&255)]
    va=GX[a]*fx+GY[a]*fy;vb=GX[b]*(fx-1)+GY[b]*fy;vc=GX[c]*fx+GY[c]*(fy-1);vd=GX[d]*(fx-1)+GY[d]*(fy-1)
    u=fx*fx*fx*(fx*(fx*6-15)+10);v=fy*fy*fy*(fy*(fy*6-15)+10);du=30*fx*fx*(fx*(fx-2)+1);dv=30*fy*fy*(fy*(fy-2)+1)
    k=va-vb-vc+vd
    return (va+u*(vb-va)+v*(vc-va)+u*v*k, GX[a]+u*(GX[b]-GX[a])+v*(GX[c]-GX[a])+u*v*(GX[a]-GX[b]-GX[c]+GX[d])+du*(v*k+vb-va), GY[a]+u*(GY[b]-GY[a])+v*(GY[c]-GY[a])+u*v*(GY[a]-GY[b]-GY[c]+GY[d])+dv*(u*k+vc-va))
@nb.njit(fastmath=True)
def fbm(x,y,o):
    s=0.;a=.5
    for i in range(o):
        s+=a*n2(x,y)[0];x,y=1.6*x-1.2*y+3.1,1.2*x+1.6*y-1.7;a*=.5
    return s
@nb.njit(fastmath=True)
def eroded(x,y,o,k):  # slopes damp finer detail: gives ridges and gullies like worn mountains
    s=0.;a=.5;dx=0.;dy=0.
    for i in range(o):
        v,gx,gy=n2(x,y);dx+=gx;dy+=gy;s+=a*v/(1+k*(dx*dx+dy*dy));x,y=1.6*x-1.2*y,1.2*x+1.6*y;a*=.5
    return s
@nb.njit(fastmath=True)
def ridge(x,y,o):
    s=0.;a=.5;w=1.
    for i in range(o):
        v=1-abs(n2(x,y)[0])*1.7
        if v<0:v=0
        v=v*v*w;w=min(1.,v*1.7);s+=a*v;x,y=1.6*x-1.2*y+1.3,1.2*x+1.6*y+.7;a*=.5
    return s
@nb.njit(fastmath=True)
def ss(a,b,x):
    t=(x-a)/(b-a);t=0. if t<0 else 1. if t>1 else t
    return t*t*(3-2*t)
