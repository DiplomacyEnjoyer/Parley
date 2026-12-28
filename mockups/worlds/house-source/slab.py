"""The calm board as a light mesh: a fine grid thinned out where the tiles are flat. Needs <base>_height.png. python slab.py <triangles> [base]"""
import bpy,json,base64,numpy as np,sys
from PIL import Image
S='/tmp/w/site/';BASE=(sys.argv+['calm'])[2] if len(sys.argv)>2 else 'calm';F=(np.array(Image.open(S+BASE+'_height.png').convert('RGB'))[...,0]/255.)**2;hh,hw=F.shape
for _ in range(2):
    G=np.pad(F,1,mode='edge');K=(4*G[1:-1,1:-1]+2*(G[1:-1,:-2]+G[1:-1,2:]+G[:-2,1:-1]+G[2:,1:-1])+G[:-2,:-2]+G[:-2,2:]+G[2:,:-2]+G[2:,2:])/16;K[0]=F[0];K[-1]=F[-1];K[:,0]=F[:,0];K[:,-1]=F[:,-1];F=K
nx=300;nz=int(nx*hh/hw);u,v=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,nz+1))
x=np.clip(u*hw-.5,0,hw-1.001);y=np.clip(v*hh-.5,0,hh-1.001);a=x.astype(int);b=y.astype(int);s=x-a;t=y-b
h=(F[b,a]*(1-s)+F[b,a+1]*s)*(1-t)+(F[b+1,a]*(1-s)+F[b+1,a+1]*s)*t
W=1.;D=hh/hw;R=.042/3.4;V=np.stack([u.ravel(),v.ravel()*D,h.ravel()*R],-1);n=nx+1
Q=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(nz) for i in range(nx)]
m=bpy.data.meshes.new('b');m.from_pydata(V.tolist(),[],Q);o=bpy.data.objects.new('b',m);bpy.context.scene.collection.objects.link(o);md=o.modifiers.new('d','DECIMATE');md.ratio=float(sys.argv[1])/(2*len(Q));md.use_collapse_triangulate=True
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;P=np.array([v.co for v in e.vertices]);T=np.array([p.vertices for p in e.polygons])
P=np.stack([P[:,0],P[:,1]/D,P[:,2]/R],-1);print('tris',len(T),'verts',len(P),P.min(0),P.max(0),h.max())
c=P[T];ar=(c[:,1,0]-c[:,0,0])*(c[:,2,1]-c[:,0,1])-(c[:,2,0]-c[:,0,0])*(c[:,1,1]-c[:,0,1]);T[ar>0]=T[ar>0][:,::-1] # face up in the page's axes
from scipy.interpolate import LinearNDInterpolator as L
g=L(P[:,:2],P[:,2])(np.stack([u.ravel(),v.ravel()],-1));print('height error mm at 3.4 m wide: 99%%=%.2f max=%.2f'%tuple(np.nanpercentile(abs(g-h.ravel()),[99,100])*42))
q=np.clip(P*[1,1,1/max(1,P[:,2].max())]*65535+.5,0,65535).astype('<u2');assert len(P)<65536
json.dump({'k':max(1,float(P[:,2].max())),'v':base64.b64encode(q.tobytes()).decode(),'i':base64.b64encode(T.astype('<u2').tobytes()).decode()},open(S+BASE+'_mesh.json','w'))
