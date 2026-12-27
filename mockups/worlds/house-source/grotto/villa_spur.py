# ================= the shoulder of the mountain it all stands on =================
PC=6
def land(X,Y):  # how far outside the buildings a point is
    f=np.hypot(X,Y)-HR-.05
    f=np.minimum(f,np.maximum(np.abs(X-GX)-GA+.2,np.abs(Y-GY)-GB+.25));f=np.minimum(f,np.hypot(X-QX-1.6,(Y-QY)/1.7)-4.8);f=np.minimum(f,np.maximum(np.abs(X-CX)-2.5,np.abs(Y-YF+1.0)-3.6));f=np.minimum(f,np.hypot(X-LK[0],Y-LK[1])-LKR+.05);return f
def spur(X,Y,Z):
    f=land(X,Y);back=np.clip((-Y-9.)/9.,0,1)*np.clip(1-np.abs(X-7)/26.,0,1)
    t=-.42-Z;f=smax(f,-np.hypot(X-JX+.6,Y-JY+4.6)+3.3,1.2) # a bite out of the edge under the floating steps
    w=f-.35-.62*np.maximum(t,0)**.86-1.9*vnoise(X,Y,Z*.6,3.8,41)*np.clip(t/1.2,0,1)-.9*vnoise(X,Y,Z*.5,1.4,42)*np.clip(t/.8,0,1)-3.0*vnoise(X,Y,Z*.3,9.,44)*np.clip(t/4.,0,1)
    st=np.abs((Z/2.1+.7*vnoise(X,Y,Z,6.,8))%1-.5)*2;w=w+.7*np.clip((st-.6)/.4,0,1)*np.clip(t/2.,0,1)          # broken into beds, like the cliff of the grotto
    s=smax(w*.8,Z+.50+.30*vnoise(X,Y,Z,1.5,43),.5)
    ridge=Z+.9-(np.clip(-Y-14.,0,30)*.30+2.6*vnoise(X,Y,Z*0,5.,45)+1.2*vnoise(X,Y,Z*0,2.,46))*np.clip((-Y-12.)/5.,0,1);ridge=np.maximum(ridge,np.maximum(np.abs(X-7-3*vnoise(X,Y,Z,7.,47))-15+.45*np.maximum(Z,0)-.62*np.maximum(-Z,0)**.86,Y+13.));ridge=np.maximum(ridge,-Y-34.)
    return np.maximum(smin(s,ridge*.7,1.2),-np.maximum(np.hypot(X-PI_[0],Y-PI_[1])-2.75,-1.25-Z))  # room for the conversation pit
solid(spur,(-30,-36,-20),(44,26,11),.42,.042,.50)
# trees and rocks on the slopes, stood on the ground by dropping a line onto it
bpy.context.view_layer.update();_s=OBJ[-1];_T=BVHTree.FromPolygons([v.co for v in _s.data.vertices],[tuple(p.vertices) for p in _s.data.polygons])
def ground(x,y):h=_T.ray_cast(Vector((x,y,14)),Vector((0,0,-1)));return h[0].z if h[0] else None
def firs(L,h0,h1,seed):
    r=np.random.default_rng(seed)
    for i,(x,y) in enumerate(L):
        z=ground(x,y)
        if z is not None:pine(x,y,z-.15,r.uniform(h0,h1),100+seed+i,8,7)
_o=lambda q,a:P(q,rad(a))
firs([_o(12.2,-104),_o(13.4,-112),_o(12.4,-124),_o(14.5,-133),_o(12.6,-146),_o(15.5,-152),_o(13.5,-165),_o(16.5,-170)],3.4,5.2,1)       # behind on the left
firs([(8.2,-15.2),(11.2,-13.0),(13.8,-15.6),(17.0,-13.2),(6.6,-18.5),(10.4,-19.5),(1.0,-17.6),(-3.4,-18.8),(15.5,-19.5)],4.0,6.4,2)      # on the slope behind
firs([_o(12.8,-24),_o(13.6,-8),_o(13.0,10),_o(14.6,-36),_o(12.8,48),(13.4,6.8),(16.4,6.6),(19.2,7.4),(-14.8,9.4),(-16.0,1.0)],2.6,3.9,3) # below the front edge: their tops stay under the view
for x,y,s,sd in((*_o(10.9,-100),1.15,5),(*_o(11.2,-108),.8,8),(*_o(10.7,-92),.75,3),(*_o(11.3,176),1.2,7),(*_o(11.0,196),1.0,12),(*_o(11.1,-10),1.0,14),(*_o(11.2,20),1.2,16),(13.2,-9.6,1.3,17),(8.8,-10.6,1.1,18)):
    z=ground(x,y);rock(x,y,(z if z is not None else -1)+.05,s,sd,.7)

EYES=[]
def eyes_():
    E=[]
    for h in(1.1,1.75):
        E+=[Vector((*P(q,a),h)) for q in(2.4,5.2,8.6) for a in np.linspace(0,2*pi,10,endpoint=False)]+[Vector((*P(q,rad(a)),BZ+h)) for q in(6.9,9.2) for a in(92,120,150,180,210,240,258)]+[Vector((*P(8.7,A0+(A1-A0)*t),BZ*t+h)) for t in(.2,.5,.8)]
        E+=[Vector((LK[0]+q*cos(a),LK[1]+q*sin(a),h)) for q in(.8,2.4) for a in np.linspace(0,2*pi,6,endpoint=False)]+[Vector((*P(9.6,rad(-66)),h+.3))]
        E+=[Vector((GX+x,GY+y,h)) for x in(-2.85,-.95,1.05,2.95) for y in(-3.5,-1.1,1.15,3.4)]+[Vector((QX-5.55,QY+y,h)) for y in(-.6,.7)]+[Vector((CX+x,YF+1.2,h)) for x in(-1.2,0,1.2)]
        E+=[Vector((*JP(q,a),JZ+h)) for q in(.3,1.1,2.2) for a in np.linspace(0,2*pi,6,endpoint=False)]+[Vector((*JP(4.45),JZ+h)),Vector((*JP(6),JZ+h-.3)),Vector((GX-.85,GY+6.35,h+.5)),Vector((*JP(8),JZ+h-.8))]
        E+=[Vector((QX+q*cos(a),QY+q*sin(a),h)) for q in(.8,2.75) for a in np.linspace(0,2*pi,9,endpoint=False)]+[Vector((QX-3.55,MY,h)),Vector((NX,NY,h)),Vector((NX-.6,NY+.7,h))]
    return E+[Vector((*P(q,a),4.2)) for q in(3.,5.) for a in np.linspace(0,2*pi,6,endpoint=False)]  # the last ones: looking down on the table
def cull(M,name):
    """drop every face that nobody can see from anywhere they can stand: rays from many eyes to each corner, stopped by everything else that is solid"""
    bm=bmesh.new();bm.from_mesh(M);bm.faces.ensure_lookup_table();T=BVHTree.FromBMesh(bm,epsilon=0.);eyes=eyes_();two={i for i,m in enumerate(M.materials) if m.name in('leaf','leaf2','maple','blossom','pine')};vis=set();big={'A':.02,'X':.5,'G':.12}[name]
    for f in bm.faces:
        ar=f.calc_area()
        if f.material_index in two or ar>big and name!='X':vis.add(f.index);continue
        n=f.normal;c=f.calc_center_median();pts=[c]+[c.lerp(v.co,.8) for v in f.verts[:6]]+([c.lerp(v.co,.4) for v in f.verts[:6]] if ar>.1 else [])
        for e in eyes:
            if (e-c).dot(n)<=0:continue
            for p in pts:
                q=p+n*.012;d=e-q;L=d.length
                if T.ray_cast(q,d/L,L-.05)[0] is None:vis.add(f.index);break
            else:continue
            break
    ring={g.index for i in vis for v in bm.faces[i].verts for g in v.link_faces if bm.faces[i].material_index not in two and name!='A'};dead=[f for f in bm.faces if f.index not in vis and f.index not in ring];n0=sum(len(f.verts)-2 for f in bm.faces);nd=sum(len(f.verts)-2 for f in dead);bmesh.ops.delete(bm,geom=dead,context='FACES');bm.to_mesh(M);bm.free();print('cull',n0,'->',n0-nd,flush=True)
