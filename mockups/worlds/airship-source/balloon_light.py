# The outside of the new airship for the headset: Ville de Paris balloon, its cushions, rudder and screws, the closed upper deck and the roof between them. Plain materials, no textures. python3 balloon_light.py -> balloon_light.blend
#   Same shape as LUX=1 in balloons.py. Metres, +y the bow, z=0 the cabin floor. Collections: hull, props (each screw turns round its own y axis), deck, roof. STRIPE=1 puts the brown side band back (object 'stripe', 2 x 32 faces).
import bpy,bmesh,os,numpy as np
from math import *
from mathutils import Vector as V,Matrix as M
from mathutils.geometry import delaunay_2d_cdt
HERE=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.read_factory_settings(use_empty=True)
HL,HY,R,HZ=68.,-15.5,6.9,11.8;PR=[(0,-.5),(.24,-.482),(.52,-.425),(.77,-.335),(.93,-.245),(.99,-.17),(1,-.10),(1,.04),(.985,.11),(.90,.215),(.74,.325),(.55,.42),(.30,.488),(0,.5)]
def spl(P,n):
    P=[V(p) for p in P];Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for k in range(n):t=k/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]
S_=spl(PR,8);hr=lambda y:float(np.interp(HY-y,[p[1]*HL for p in S_],[max(0,p[0])*R for p in S_]))
pt=lambda a,y,d=0.:V(((hr(y)+d)*sin(a),y,HZ-(hr(y)+d)*cos(a)))   # a=0 is the belly, a=pi the crown
W,YF,YB,YE,NO,TY=6.5,6.6,-6.5,-41.5,8.5,-17.6
MT={}
def mat(n,c,r,e=0,m=0):
    k=bpy.data.materials.new(n);k.use_nodes=True;b=k.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;k.diffuse_color=(*c,1);MT[n]=k
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
for q in(('silk',(.78,.58,.24),.75),('silk_patch',(.68,.48,.18),.75),('seam',(.44,.33,.19),.9),('mahogany',(.17,.066,.026),.3),('cream',(.78,.71,.57),.45),('gilt',(.80,.52,.18),.3,0,1),('pane',(.05,.065,.08),.08),('pane_lit',(1,.66,.34),.4,1.3),('canvas',(.80,.72,.56),.9),('bamboo',(.55,.36,.15),.5),('band',(.22,.10,.04),.5)):mat(*q)
CO={}
def put(col,name,verts,faces,m,out=None,smooth=True,mi=None,at=None):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in verts],[],[tuple(f) for f in faces]);ms=m if isinstance(m,(list,tuple)) else[m];[me.materials.append(MT[x]) for x in ms];bm=bmesh.new();bm.from_mesh(me)
    if mi is not None:
        bm.faces.ensure_lookup_table()
        for f,i in zip(bm.faces,mi):f.material_index=i
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
    if out is None:bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    else:
        bm.normal_update();fl=[f for f in bm.faces if f.normal.dot(out(f.calc_center_median()))<0];bmesh.ops.reverse_faces(bm,faces=fl)
    for f in bm.faces:f.smooth=smooth
    bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me)
    if col not in CO:CO[col]=bpy.data.collections.new(col);bpy.context.scene.collection.children.link(CO[col])
    CO[col].objects.link(o)
    if at:o.location=at
    return o
def tube(P,r,n=4):  # returns verts, faces; open ends
    P=[V(p) for p in P];VV=[];F=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=d.cross(V((0,0,1)) if abs(d.z)<.9 else V((1,0,0))).normalized();w=d.cross(u);rr=r(i/(len(P)-1)) if callable(r) else r;VV+=[p+(u*cos(2*pi*k/n+pi/4)+w*sin(2*pi*k/n+pi/4))*rr for k in range(n)]
    for i in range(len(P)-1):F+=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n)]
    return VV,F
def many(L):
    VV=[];F=[]
    for v,f in L:k=len(VV);VV+=v;F+=[tuple(i+k for i in q) for q in f]
    return VV,F
def box(x0,x1,y0,y1,z0,z1,T=M()):v=[T@V((x,y,z)) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];return v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
# ---------------- the outline of the roof: where it starts at the eaves, and where it meets the balloon
hw=lambda y:6.05*sqrt(max(0,1-max(0,(YE+NO-y)/NO)**2)) if y<YE+NO else 6.05
lift=lambda y:1.5*max(0,(YE+NO+2-y)/(NO+2))**1.6
ST=[YB,-14.,-21.9,-26.,-30.,YE+NO]+[YE+NO-NO*sin(t) for t in np.linspace(0,pi/2,9)[1:]];PD=[(-hw(y),y) for y in ST]+[(hw(y),y) for y in ST[::-1][1:]]
T_=((0,0),(.35,.10),(.68,.28),(.90,.60),(1.,1.))
def inner(p,stern):
    if stern:cy=YE+NO;y=cy+(p[1]-cy)*.78 if p[1]<cy else p[1];x=p[0]*.885
    else:y=.4+(p[1]-.4)*.945 if p[1]>.4 else p[1];x=p[0]*.79
    r=hr(y);return max(-r*.9,min(r*.9,x)),y
def on_hull(q):r=hr(q[1]);return V((q[0],q[1],HZ-sqrt(max(0,r*r-q[0]**2))))
def skirt(name,P,ez,stern):
    VV=[];C=[]
    for p in P:
        z=ez(p[1]);q=on_hull(inner(p,stern));q.z=max(q.z,z+.06);C.append(V((p[0],p[1],z)));VV+=[V((p[0]+(q.x-p[0])*a,p[1]+(q.y-p[1])*a,z+(q.z-z)*b)) for a,b in T_]
    m=5;put('roof',name,VV,[(m*i+j,m*i+m+j,m*i+m+1+j,m*i+1+j) for i in range(len(P)-1) for j in range(m-1)],'silk',lambda c:V((c.x,max(0,c.y-.4) if not stern else min(0,c.y+33),4)))
    put('roof',name+'_cornice',*tube(C,.14,5),'mahogany');put('roof',name+'_gilt',*tube([c+V((0,0,.15)) for c in C],.05,3),'gilt')
    return [V((VV[m*i+4].x,VV[m*i+4].y)) for i in range(len(P))]
GL=[(-W,y) for y in(YB,-3.,.4)]+[(-W*cos(t),.4+(YF-.4)*sin(t)) for t in np.linspace(0,pi,23)[1:-1]]+[(W,y) for y in(.4,-3.,YB)]
GL=[(p[0]+(.15 if p[0]>0 else -.15 if p[0]<0 else 0)*min(1,abs(p[0])/3),p[1]+(.15*max(0,p[1]-.4)/6.2)) for p in GL]
LA=skirt('roof_bow',GL,lambda y:6.40,False);LB=skirt('roof_stern',PD,lambda y:6.2+lift(y),True)
for s in(-1,1):   # gables where the two roofs meet
    a=[(s*6.65,6.40),(s*6.16,6.48),(s*5.70,6.72),(s*5.39,7.15),(s*5.25,7.55),(s*5.25,6.2),(s*6.05,6.2)];put('roof','gable',[(x,YB,z) for x,z in a],[tuple(range(len(a)))],'silk',lambda c:V((0,-1,0)),False)
# ---------------- the balloon: one skin, cut open where the roof meets it and where the terrace sits
OX,OY=3.08,5.04;ov=[(OX*np.sign(cos(t))*abs(cos(t))**(2/2.3),TY+OY*np.sign(sin(t))*abs(sin(t))**(2/2.3)) for t in np.linspace(0,2*pi,41)[:-1]+.003]
inov=lambda x,y:(abs(x)/OX)**2.3+(abs(y-TY)/OY)**2.3<1
NA=32;AA=[-pi/2+2*pi*i/NA for i in range(NA+1)];y0,y1=HY+HL/2,HY-HL/2;YY=[y0-.35,y0-1.2,y0-3,y0-5.3,y0-8,y0-11]+list(np.linspace(5.5,-26,12))+list(np.linspace(-29.5,y1+3.,8))+[y1+1.2,y1+.3];K=6.
ang=lambda x,y,top:(pi-asin(max(-1,min(1,x/hr(y))))) if top else asin(max(-1,min(1,x/hr(y))))
loop=[p for p in LA if p.y>YB+.01 or p.x<0 or 1];loop=LA+LB[::-1]   # port bow round to starboard, then back along the deck's side round the stern
hole1=[(ang(p.x,p.y,0)*K,p.y) for p in loop];hole1=[q for i,q in enumerate(hole1) if i==0 or (V(q)-V(hole1[i-1])).length>1e-3]
hole2=[(ang(x,y,1)*K,y) for x,y in ov]
from mathutils.geometry import intersect_point_line
def inside(q,H):
    c=False;n=len(H)
    for i in range(n):
        (xa,ya),(xb,yb)=H[i],H[i-1]
        if (ya>q[1])!=(yb>q[1]) and q[0]<(xb-xa)*(q[1]-ya)/(yb-ya)+xa:c=not c
    return c
def near(q,H,d):return any((V(q)-intersect_point_line(V(q),V(H[i-1]),V(H[i]))[0].to_2d()).length<d and -.01<=intersect_point_line(V(q),V(H[i-1]),V(H[i]))[1]<=1.01 for i in range(len(H)))
P=[];E=[]
for y in YY:
    for i,a in enumerate(AA):
        q=(a*K,y)
        if i in(0,NA) or not any(inside(q,H) or near(q,H,.45) for H in(hole1,hole2)):P.append(V(q))
for H in(hole1,hole2):k=len(P);P+=[V(q) for q in H];E+=[(k+i,k+(i+1)%len(H)) for i in range(len(H))]
v,_,F,*_r=delaunay_2d_cdt(P,E,[],0,1e-6)
F=[f for f in F if not any(inside(tuple(sum((v[i] for i in f),V((0,0)))/len(f)),H) for H in(hole1,hole2))]
VV=[pt(q.x/K,q.y) for q in v];k=len(VV)
for Y,yt in((YY[0],y0),(YY[-1],y1)):
    b=len(VV);VV.append(V((0,yt,HZ)));VV+=[pt(a,Y) for a in AA[:-1]];F+=[(b,b+1+i,b+1+(i+1)%NA) for i in range(NA)]
g=np.random.default_rng(4);out=lambda c:V((c.x,0,c.z-HZ)) if y1+2<c.y<y0-2 else V((c.x,(c.y-HY)*.3,c.z-HZ))
put('hull','balloon',VV,F,'silk',out)
if os.environ.get('STRIPE'):
    L=[]
    for s in(-1,1):L.append(tube([pt(s*1.2,y,.05) for y in np.linspace(y0-7,y1+12,17)],.11,4))
    put('hull','stripe',*many(L),'band')
def strip(L,w,d=.02):  # a flat seam on the skin: two edges, no thickness
    VV=[];F=[]
    for a,y,da,dy in L:VV+=[pt(a-da*w/max(.4,hr(y)),y-dy*w,d),pt(a+da*w/max(.4,hr(y)),y+dy*w,d)]
    return VV,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(L)-1)]
ok=lambda a,y:not(inside((((a+pi/2)%(2*pi)-pi/2)*K,y),hole1) or inside((((a+pi/2)%(2*pi)-pi/2)*K,y),hole2))
def runs(L):
    o=[];c=[]
    for q in L+[None]:
        if q and ok(q[0],q[1]):c.append(q);continue
        if len(c)>1:o.append(strip(c,.05,.03))
        c=[]
    return o
L=[]
for y in np.arange(y0-4,y1+4,-5.4):L+=runs([(a,y,0,1) for a in np.linspace(0,2*pi,2*NA+1)])
for i in range(8):L+=runs([(2*pi*(i+.5)/8,y,1,0) for y in np.linspace(y0-1.2,y1+6,30)])
put('hull','seams',*many(L),'seam',out,False)
CU=spl([(0,0),(.55,.04),(1.05,.20),(1.35,.50),(1.30,.80),(.75,.97),(0,1)],1);L=[]
for i in range(4):
    for k in(-1,1):
        b=pi/4+i*pi/2+k*.30;yy=y1+6.5;r=hr(yy)*.72+.95;c=V((sin(b)*r,yy+3.5,HZ-cos(b)*r));n=12;PP=[(q[0],q[1]*11.5) for q in spl([(0,0),(.55,.04),(1.05,.20),(1.35,.50),(1.30,.80),(.75,.97),(0,1)],2)];VV=[c+V((a*cos(2*pi*j/n),-z,a*sin(2*pi*j/n))) for a,z in PP for j in range(n)];L.append((VV,[(u*n+j,u*n+(j+1)%n,u*n+n+(j+1)%n,u*n+n+j) for u in range(len(PP)-1) for j in range(n)]))
for i,(a,b) in enumerate(L):put('hull','cushion_%d'%i,a,b,'silk_patch')
ya,yb,za,zb=-38.5,y1+1,4.7,5.2;BL=ya-yb;put('hull','spar',*tube([V((0,ya-BL*t,za+(zb-za)*t)) for t in(0,.05,.25,.6,.95,1)],lambda t:float(np.interp(t,[0,.2,.4,.6,.8,1],[.06,.30,.55,.44,.19,.05])),8),'mahogany')
put('hull','rudder',*many([box(-.03,.03,yb,yb+3.4,zb+.3,zb+3.2),box(-.03,.03,yb,yb+3.4,zb-2.5,zb-.3)]),'canvas',None,False);put('hull','rudder_post',*tube([(0,yb+1.7,zb-2.5),(0,yb+1.7,HZ-hr(yb+1.7)+.2)],.06,4),'bamboo')
# ---------------- the screws, each on its own, and the struts that carry them
L=[]
for s in(-1,1):
    c=pt(s*1.25,-31,3.0);L.append(tube([c+V((0,-.3,0)),c+V((0,1.5,0))],.09,5))
    for da in(-.22,.22):
        for d in(-1.3,1.6):L.append(tube([c+V((0,d*.5+.4,0)),pt(s*(1.25+da),-31+d)],.07,4))
    B=[box(-.17,.17,-.22,.12,-.17,.17)]
    for sg in(-1,1):
        VV=[];X=(.12,.7,1.5,2.3,2.7);WD=(.12,.24,.30,.24,.08);TW=(1.0,.75,.5,.36,.3)
        for x,w,t in zip(X,WD,TW):
            for e in(-1,1):VV.append(V((e*w*cos(t),-.05+e*w*sin(t)*sg,sg*x)))
        B.append((VV,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(4)]));B.append(([q+V((0,.05,0)) for q in VV],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(4)]))
    VV,F=many(B);put('props','screw_'+('port' if s<0 else 'starboard'),VV,F,'mahogany',lambda c:V((0,c.y+.025,0)) if abs(c.z)>.18 else V((c.x,c.y+.05,c.z)),False,at=c)
put('hull','screw_struts',*many(L),'bamboo')
# ---------------- the closed upper deck
UD=3.45;side=lambda p,z:V((p[0]*(1-.16*max(0,(.95-z)/.95)*(1 if p[1]<-32 else 0)),p[1],UD+z+lift(p[1])));dout=lambda c:V((c.x,min(0,c.y+33),0));n=len(PD)
for z0,z1,m in((0,.95,'mahogany'),(.95,2.38,'cream'),(2.38,2.52,'mahogany'),(2.52,2.75,'cream')):put('deck','deck_%s_%d'%(m,z0*100),[side(p,z) for p in PD for z in(z0,z1)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)],m,dout)
for z,r in((0,.07),(.95,.06)):put('deck','deck_gilt_%d'%(z*100),*tube([side(p,z) for p in PD],r,3),'gilt')
VV=[];F=[];iw=lambda y:5.76 if y>-26.4 else 5.72*sqrt(max(0,1-((-26.4-y)/4.72)**2))   # the inside of the round stern (one tall space with a stair) stays free
YS=[YB,-14.,-21.9,-26.4]+[-26.4-4.72*sin(t) for t in np.linspace(0,pi/2,9)[1:]];g_=lambda y:hw(y)*(.84 if y<-32 else 1)
for s in(-1,1):
    b=len(VV);VV+=[V((s*q,y,UD+lift(y))) for y in YS for q in(iw(y),g_(y))];F+=[(b+2*i,b+2*i+1,b+2*i+3,b+2*i+2) for i in range(len(YS)-1)]
US=[YS[-1],-32.,YE+NO]+ST[6:]
for a,c in zip(US,US[1:]):b=len(VV);VV+=[V((-g_(a),a,UD+lift(a))),V((g_(a),a,UD+lift(a))),V((g_(c),c,UD+lift(c))),V((-g_(c),c,UD+lift(c)))];F.append((b,b+1,b+2,b+3))
put('deck','deck_belly',VV,F,'mahogany',lambda c:V((0,0,-1)),False)
cum=[0]
for a,b in zip(PD,PD[1:]):cum.append(cum[-1]+hypot(b[0]-a[0],b[1]-a[1]))
k=int((cum[-1]-1.6)/1.72);pan=[];lit=[];fr=[];cu=[];bl=[]
for i in range(k+1):
    d=.8+(cum[-1]-1.6)*i/k;j=max(0,min(n-2,next(q for q in range(n) if cum[q]>d)-1));a,b=PD[j],PD[j+1];t=(d-cum[j])/(cum[j+1]-cum[j]);x,y=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
    T=M.Translation((x,y,UD+1.07+lift(y)))@M.Rotation(atan2(b[1]-a[1],b[0]-a[0]),4,'Z');o=-1 if (T.to_3x3()@V((0,1,0))).dot(dout(V((x,y,0))))<0 else 1
    def ring(A,w,dd):m=len(A);c=sum((V(q) for q in A),V((0,0)))/m;VV=[T@V((q[0],o*dd,q[1])) for q in A]+[T@V((c.x+(q[0]-c.x)*(1+w/abs(V(q).x-c.x+1e-9)*0+w),o*dd,c.y+(q[1]-c.y)*(1+w))) for q in A];return VV,[(u,(u+1)%m,m+(u+1)%m,m+u) for u in range(m)]
    if y>-22.5:bl.append(ring([(-.72,.05),(.72,.05),(.72,1.16),(-.72,1.16)],.05,.02));continue
    A=[(-.40,0),(.40,0)]+[(.40*cos(t_),.80+.34*sin(t_)) for t_ in np.linspace(0,pi,6)];q=([T@V((u,o*.02,w)) for u,w in A],[tuple(range(len(A)))]);(lit if i%5==2 else pan).append(q);fr.append(ring(A,.16,.03));fr.append(([T@V(p) for p in((-.022,o*.03,0),(.022,o*.03,0),(.022,o*.03,1.12),(-.022,o*.03,1.12))],[(0,1,2,3)]))
    if i%5!=2:
        for f in(-1,1):cu.append(([T@V((f*a_,o*.025,z)) for a_,z in((.38,.02),(.17,.02),(.10,.85),(.30,.98),(.38,.85))],[(0,1,2,3,4)]))
for nme,L,m in(('windows',pan,'pane'),('windows_lit',lit,'pane_lit'),('window_frames',fr,'gilt'),('curtains',cu,'cream'),('blind_panels',bl,'gilt')):put('deck',nme,*many(L),m,dout,False)
# ---------------- count and check
tot=0
for c,C in CO.items():
    q=0
    for o in C.objects:o.data.calc_loop_triangles();q+=len(o.data.loop_triangles)
    print(c,len(C.objects),q);tot+=q
print('TRIANGLES',tot)
def samples(o):
    me=o.data;me.calc_loop_triangles()
    for t in me.loop_triangles:
        a,b,c=[o.matrix_world@me.vertices[i].co for i in t.vertices];n=max(1,int(max((a-b).length,(b-c).length,(a-c).length)/.25))
        for i in range(n+1):
            for j in range(n+1-i):yield a+(b-a)*(i/n)+(c-a)*(j/n)
bpy.context.view_layer.update();bad={}
vault=lambda x:6.15+.95*sqrt(max(0,1-(x/5.66)**2))
for C in CO.values():
    for o in C.objects:
        for p in samples(o):
            if -25.6<p.y<-6.52 and abs(p.x)<5.6 and 3.4<p.z<(vault(p.x) if p.y>-18.4 else 6.25)+.05:bad.setdefault(o.name,['rooms',0,p.copy()])[1]+=1
            if -25.6<p.y<-6.52 and abs(p.x)<5.75 and 3.4<p.z<7.35:bad.setdefault(o.name+' (full box)',['box',0,p.copy()])[1]+=1
            if p.y<=-25.6 and 3.4<p.z<6.4 and (p.x/5.65)**2+(max(0,-26.4-p.y)/4.65)**2<1:bad.setdefault(o.name+' (stern)',['stern',0,p.copy()])[1]+=1
            if p.z<6.33 and p.y>-6.45 and (abs(p.x)/6.5)**2+(max(0,p.y-.4)/6.2)**2<1:bad.setdefault(o.name+' (globe)',['globe',0,p.copy()])[1]+=1
print('INSIDE THE ROOMS',bad or 'nothing')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'balloon_light.blend'),compress=True)
if os.environ.get('LOOK'):   # a quick look: LOOK=three,aft,near
    S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=1000,563;w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.62,.85,1);l=bpy.data.lights.new('s','SUN');l.energy=3.5;o=bpy.data.objects.new('s',l);o.rotation_euler=(.7,-.5,0);S.collection.objects.link(o);c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co
    for n_ in os.environ['LOOK'].split(','):e,t,f=dict(three=((-80,50,3),(0,-20,9.4),50),aft=((-50,-72,14),(0,-28,9.4),50),near=((-31,20,5.0),(0,-13,6.0),62),below=((-25,22,-12),(0,-10,7),62),top=((-12,-5,30),(0,-18,17),60))[n_];co.location=e;c.angle=radians(f);co.rotation_euler=(V(t)-V(e)).to_track_quat('-Z','Y').to_euler();S.render.filepath='/tmp/bld/out/light_%s.png'%n_;bpy.ops.render.render(write_still=True)
