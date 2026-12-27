# Europe at night from the lounge window over three sample turns, with the fires flickering. Writes /tmp/bld/out/war-changes.gif
import numpy as np
from math import *
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
import war3 as w
X,Y=800,450;fov=radians(50);D=1.7;cr=np.radians
def unit(lo,la):return np.array([cos(cr(la))*cos(cr(lo)),cos(cr(la))*sin(cr(lo)),sin(cr(la))])
n=unit(14,36);e=np.array([-sin(cr(14)),cos(cr(14)),0]);t=np.cross(n,e);u,v=np.meshgrid((np.arange(X)-X/2+.5)/(X/2)*tan(fov/2),-(np.arange(Y)-Y/2+.5)/(X/2)*tan(fov/2));k=tan(radians(13)) # look up towards Europe
f=-n+t*k;f/=np.linalg.norm(f);up=t+n*k;up/=np.linalg.norm(up);d=f+u[...,None]*e+v[...,None]*up;d/=np.linalg.norm(d,axis=-1,keepdims=True);o=n*D;b=d@o;q=b*b-(D*D-1);hit=q>0;p=o+d*(-b-np.sqrt(np.maximum(q,0)))[...,None];lo=np.degrees(np.arctan2(p[...,1],p[...,0]));la=np.degrees(np.arcsin(np.clip(p[...,2],-1,1)));mu=np.clip(-(p*d).sum(-1),0,1)
near=np.sqrt(np.maximum(D*D-b*b,0));air=np.where(hit,(1-mu)**5*.55,np.exp(-(near-1)/.012)*.75)[...,None]*np.array([.05,.16,.45])
G=w.lin('/tmp/bld/globe_night.jpg');ap=lambda a,x,y:np.stack([nd.map_coordinates(a[...,i],[y,x],order=1,mode='nearest') for i in range(3)],-1)
g=ap(G,(lo+180)/360*4096-.5,(90-la)/180*2048-.5);x=(lo+40)/115*w.W-.5;y=(75-la)/55*w.H-.5;fd=np.clip(np.minimum(np.minimum(x,w.W-x)/w.W,np.minimum(y,w.H-y)/w.H)/.06,0,1)[...,None]
r=np.random.default_rng(2);font=ImageFont.truetype('/tmp/bld/sign.ttf',22);F=[];du=[];last=None
def show(i,ph):
    m=dict(M[i]);z=r.random((w.H//14+2,w.W//14+2)).astype(np.float32);z=np.clip(np.asarray(Image.fromarray(z).resize((w.W,w.H),Image.BICUBIC)),0,1);m['fire']=m['fire']*np.clip(.25+1.6*z**1.5,0,2);a=ap(nd.gaussian_filter(np.clip(w.night(m),0,1),(1.1,1.1,0)),x,y);a=(g*(1-fd)+a*fd)*hit[...,None]*1.5+air;return np.clip(a,0,1)**(1/2.2)
M=[w.warmap(t) for t in w.TURNS];S=[[show(i,j) for j in range(4)] for i in range(3)];cap=('Before the war','A few turns later','Later still')
def add(a,c,ms):im=Image.fromarray((a*255).astype(np.uint8));ImageDraw.Draw(im).text((18,Y-38),c,font=font,fill=(235,235,240));F.append(im);du.append(ms)
for i in range(3):
    for j in range(8):add(S[i][j%4],cap[i],160)
    N=S[(i+1)%3][0]
    for j in range(1,4):add(S[i][3]*(1-j/4)+N*j/4,cap[i],110)
Q=[a.quantize(256,method=Image.Quantize.MAXCOVERAGE,kmeans=2,dither=Image.Dither.FLOYDSTEINBERG) for a in F];Q[0].save('/tmp/bld/out/war-changes.gif',save_all=True,append_images=Q[1:],duration=du,loop=0)
P=Image.new('RGB',(X,Y*3));[P.paste(Q[11*i].convert('RGB'),(0,Y*i)) for i in range(3)];P.save('/tmp/bld/out/war3.png')
