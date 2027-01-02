# The deaf old men with far fewer triangles, for rooms that hold many of them: house_men.json -> night_men.json. Each closed piece (trunk, arm, eye, brow) is thinned by itself, so that no face is lost.
#   python3 night_men.py      (NEAR, FAR: triangles of a body and of a head; _far is for men nobody gets close to)
import bpy,bmesh,json,base64,sys,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/../';D=json.load(open(H+'house_men.json'));NEAR,FAR=(400,270),(170,170)
raw=lambda s,t:np.frombuffer(base64.b64decode(s),t);b64=lambda a:base64.b64encode(a.tobytes()).decode();out={}
def thin(q,want,keep=False):
    p=raw(q['p'],np.int16).reshape(-1,3)/8192.;c=raw(q['c'],np.uint8).reshape(-1,4);i=raw(q['i'],np.uint16).reshape(-1,3);key=np.c_[np.round(p,4),c];u,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();f=inv[i];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    par=list(range(len(u)))
    def r(x):
        while par[x]!=x:par[x]=par[par[x]];x=par[x]
        return x
    for a,b,d in f:par[r(a)]=r(b);par[r(b)]=r(d)
    g={}
    for t in f:g.setdefault(r(t[0]),[]).append(t)
    tot=len(f);mid=lambda k:abs(u[np.unique(np.array(g[k])),0].mean())<.04;most=max(len(t) for t in g.values());small=[k for k in g if len(g[k])<=14 or keep and len(g[k])<most and mid(k)];  # the trunks keep their shape: thinned, they fray
    left=want-sum(len(g[k]) for k in small);big=sum(len(g[k])**.62 for k in g if k not in small);P,N,K_,I=[],[],[],[]
    for k,t in g.items():
        t=np.array(t);vs,ix=np.unique(t,return_inverse=True);me=bpy.data.meshes.new('m');me.from_pydata([tuple(u[v][:3]) for v in vs],[],[tuple(map(int,x)) for x in ix.reshape(-1,3)]);me.update();o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o)
        if k not in small:
            n=max(12,left*len(t)**.62/big)
            if n<len(t):m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(t);m.use_collapse_triangulate=True
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.polygons.foreach_set('use_smooth',[True]*len(e.polygons));e.update();b=sum(len(x) for x in P);P.append(np.array([v.co for v in e.vertices]));N.append(np.array([v.normal for v in e.vertices]));Q=u[vs];K_.append(np.array([Q[((Q[:,:3]-np.array(v.co))**2).sum(1).argmin(),3:] for v in e.vertices]));e.calc_loop_triangles();I.append(np.array([tuple(x.vertices) for x in e.loop_triangles])+b)
    P,N,K_,I=map(np.concatenate,(P,N,K_,I));return dict(p=b64(np.clip(np.round(P*8192),-32768,32767).astype(np.int16)),n=b64(np.round(N*127).astype(np.int8)),c=b64(K_.astype(np.uint8)),i=b64(I.astype(np.uint16))),len(I),len(g)
for k,q,(B,HD) in(('bench','bench',NEAR),('suit','suit',NEAR),('shower','shower',NEAR),('bench_far','bench',FAR),('suit_far','suit',FAR)):
    b,nb,gb=thin(D[q]['body'],B,B>200);h,nh,gh=thin(D[q]['head'],HD);out[k]=dict(neck=D[q]['neck'],body=b,head=h);print(k,nb,nh,'pieces',gb,gh)
json.dump(out,open(H+'night_men.json','w'),separators=(',',':'))
