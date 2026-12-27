# The deaf old men of the grotto: soft shapes blended together, thinned to a few hundred triangles each, always in bathing suits.
# Head and body are separate, so a head can turn. Every corner carries its colour, already darkened where little light gets in.
# Writes house_men.json for the page. python men.py [view]
import bpy,bmesh,sys,json,base64,numpy as np
from math import pi,sin,cos
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from skimage.measure import marching_cubes
bpy.ops.wm.read_factory_settings(use_empty=True);C=bpy.context.scene.collection
COL=dict(skin=(.80,.47,.33),skin2=(.62,.36,.24),skin3=(.86,.55,.42),white=(.90,.88,.83),grey=(.55,.54,.52),ink=(.02,.02,.025),blue=(.08,.20,.34),coral=(.72,.20,.11),stripe=(.80,.76,.66),cap=(.75,.22,.12),yellow=(.90,.58,.06),beak=(.85,.25,.04))
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def fig(parts,m,tris,k=.05,h=.014):
    lo=[];hi=[]
    for p in parts:
        a=np.array(p[1]);b=np.array(p[2])
        if p[0]=='c':q=max(p[3:]);lo.append(np.minimum(a,b)-q);hi.append(np.maximum(a,b)+q)
        else:lo.append(a-b);hi.append(a+b)
    P0=np.min(lo,0)-.05;P1=np.max(hi,0)+.05;ax=[np.arange(a,b+h,h) for a,b in zip(P0,P1)];X=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32);d=None
    for p in parts:
        if p[0]=='c':a,b=np.array(p[1]),np.array(p[2]);u=b-a;t=np.clip(((X-a)@u)/(u@u),0,1);r=p[3] if len(p)==4 else p[3]+(p[4]-p[3])*t;q=np.linalg.norm(X-a-t[...,None]*u,axis=-1)-r
        else:c,r=np.array(p[1]),np.array(p[2]);q=(np.linalg.norm((X-c)/r,axis=-1)-1)*r.min()
        d=q if d is None else smin(d,q,k)
    V,F,_,_=marching_cubes(d.astype(np.float32),0,spacing=(h,)*3);me=bpy.data.meshes.new('f');me.from_pydata([tuple(v) for v in V+P0],[],[tuple(map(int,f)) for f in F]);o=bpy.data.objects.new('f',me);C.objects.link(o)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    md=o.modifiers.new('d','DECIMATE');md.ratio=min(1,tris/len(F));e=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    e.polygons.foreach_set('use_smooth',[True]*len(e.polygons));e.update();return e,m
def head(m,brow,tache=True,hair=True,cap=None,bun=False):  # the neck joint is at 0,0,0; it looks along +Y
    z=.17;y=.035;o=[fig([('e',(0,y,z),(.115,.122,.148)),('e',(0,y+.05,z-.07),(.092,.082,.072)),('e',(0,y+.132,z-.005),(.034,.047,.038)),('e',(.123,y-.01,z),(.022,.040,.055)),('e',(-.123,y-.01,z),(.022,.040,.055)),('c',(0,.0,-.05),(0,.012,.08),.055)],m,340,.025,.010)]
    for s in(1,-1):
        o.append(fig([('e',(s*.046,y+.106,z+.035),(.019,.015,.022))],'ink',20,.01,.006));o.append(fig([('c',(s*.020,y+.124,z+.078),(s*.084,y+.098,z+.070),.014)],brow,28,.01,.007))
        if tache:o.append(fig([('c',(s*.010,y+.150,z-.050),(s*.074,y+.122,z-.070),.023,.010)],brow,32,.01,.007))
        if hair:o.append(fig([('e',(s*.098,y-.055,z+.01),(.040,.065,.065)),('e',(s*.05,y-.105,z-.02),(.065,.035,.065))],brow,46,.03,.010))
    if cap:o.append(fig([('e',(0,y-.012,z+.088),(.127,.132,.090))],cap,90,.01,.012))
    if bun:o.append(fig([('e',(0,y-.005,z+.125),(.115,.115,.05)),('e',(.02,y,z+.18),(.075,.06,.05))],'white',90,.03,.012))
    return o
legs=lambda s:[('c',(s*.10,.05,.56),(s*.165,.44,.545),.080,.060),('c',(s*.165,.44,.545),(s*.165,.42,.10),.052,.036),('c',(s*.165,.42,.045),(s*.180,.57,.035),.038,.032)]
arms=lambda s,z=0:[('c',(s*.185,-.01,1.115),(s*.335,-.015,.885),.050,.038),('c',(s*.335,-.015,.885),(s*.215,.40,.700),.037,.029),('e',(s*.200,.455,.682),(.044,.064,.026))]
trunk=[('e',(0,.0,.60),(.19,.16,.13)),('e',(0,.075,.79),(.205,.200,.185)),('e',(0,.0,1.03),(.185,.125,.16)),('c',(-.17,-.01,1.12),(.17,-.01,1.12),.062),('c',(0,.0,1.13),(0,.045,1.25),.055)]
shorts=[('e',(0,.0,.585),(.225,.192,.105))]+[('c',(s*.09,.06,.565),(s*.150,.32,.552),.108,.088) for s in(1,-1)]
MEN={
 # sits with his hands on his knees
 'bench':dict(neck=(0,.05,1.27),body=[fig(trunk+legs(1)+legs(-1),'skin',560,.045)]+[fig(arms(s),'skin',120,.02,.012) for s in(1,-1)]+[fig(shorts,'blue',130,.05)],head=head('skin','white')),
 # the same bench posture in a proper old striped bathing suit, arms folded on his belly
 'suit':dict(neck=(0,.05,1.27),body=[fig([trunk[4]]+legs(1)+legs(-1),'skin3',330,.045)]+[fig([('c',(s*.185,-.01,1.115),(s*.30,.06,.90),.056,.042),('c',(s*.30,.06,.90),(s*-.05,.30,.93),.040,.032),('e',(s*-.09,.305,.935),(.05,.035,.035))],'skin3',110,.02,.012) for s in(1,-1)]+[fig([('e',a[1],tuple(q+.012 for q in a[2])) for a in trunk[:3]]+[('c',(-.15,-.01,1.12),(.15,-.01,1.12),.072)]+shorts[1:],'stripe',330,.05)],head=head('skin3','grey',cap='blue')),
 # in the bath: nothing below the water, so there is nothing to model
 'bath':dict(neck=(0,.03,.42),body=[fig([('e',(0,.0,.10),(.20,.14,.22)),('c',(-.18,0,.27),(.18,0,.27),.064),('c',(0,.0,.28),(0,.03,.42),.055)]+[('c',(s*.20,0,.26),(s*.30,.05,-.06),.050,.042) for s in(1,-1)],'skin2',240,.045)],head=head('skin2','white',tache=False,hair=False,cap='cap')),
 # stands under the trickle and washes hair he does not have much of
 'shower':dict(neck=(0,.03,1.47),body=[fig([('e',(0,.03,.98),(.20,.20,.24)),('e',(0,0,1.24),(.20,.13,.16)),('c',(-.17,0,1.34),(.17,0,1.34),.065),('c',(0,0,1.34),(0,.03,1.46),.055)]+[q for s in(1,-1) for q in(('c',(s*.21,0,1.32),(s*.37,.08,1.52),.05,.042),('c',(s*.37,.08,1.52),(s*.12,.06,1.79),.040,.034),('c',(s*.10,0,.80),(s*.12,0,.08),.085,.045),('c',(s*.12,0,.045),(s*.13,.15,.035),.04,.034))],'skin',620,.05,.016),fig([('e',(0,.015,.80),(.212,.185,.12))]+[('c',(s*.10,0,.78),(s*.112,.005,.56),.108,.098) for s in(1,-1)],'coral',130,.05)],head=head('skin','grey',hair=False,bun=True)),
 'duck':dict(neck=(0,.035,.075),body=[fig([('e',(0,0,.03),(.052,.070,.040)),('e',(0,-.06,.055),(.022,.032,.022))],'yellow',90,.02,.006)],head=[fig([('e',(0,.0,.035),(.037,.037,.036))],'yellow',50,.01,.005),fig([('e',(0,.042,.026),(.017,.020,.008))],'beak',20,.005,.004)]+[fig([('e',(s*.019,.027,.046),(.0065,.0065,.0065))],'ink',10,.002,.002) for s in(1,-1)])}
def dirs(n):i=np.arange(n)+.5;z=1-2*i/n;a=i*2.399963;q=np.sqrt(1-z*z);return np.stack([q*np.cos(a),q*np.sin(a),z],1)
D=[Vector(d) for d in dirs(48)];out={};tot=0
for k,M in MEN.items():
    nk=Vector(M['neck']);AV=[];AF=[]
    for part in('body','head'):
        for e,_ in M[part]:b=len(AV);AV+=[v.co+(nk if part=='head' else Vector()) for v in e.vertices];AF+=[tuple(b+i for i in p.vertices) for p in e.polygons]
    T=BVHTree.FromPolygons(AV,AF);r={'neck':list(M['neck'])}
    for part in('body','head'):
        P=[];N=[];K=[];I=[];off=nk if part=='head' else Vector()
        for e,m in M[part]:
            b=len(P);c=COL[m]
            for v in e.vertices:
                n=v.normal;p=v.co+off+n*.012;h=[(max(0,d.dot(n)),T.ray_cast(p,d,.45)[0] is None) for d in D];ao=sum(w*q for w,q in h)/max(1e-6,sum(w for w,_ in h));ao=.35+.65*ao;P.append((v.co.x,v.co.z,-v.co.y));N.append((n.x,n.z,-n.y));K.append([min(1,x*ao)**.5 for x in c]+[1. if m=='stripe' else 0.])
            for p in e.polygons:
                q=p.vertices
                for i in range(1,len(q)-1):I+=[b+q[0],b+q[i],b+q[i+1]]
        en=lambda a,t:base64.b64encode(np.array(a,t).tobytes()).decode()
        r[part]=dict(p=en(np.round(np.array(P)*8192),np.int16),n=en(np.round(np.array(N)*127),np.int8),c=en(np.round(np.array(K)*255),np.uint8),i=en(I,np.uint16));tot+=len(I)//3
    out[k]=r;print(k,sum(len(e.polygons) for e,_ in M['body']),sum(len(e.polygons) for e,_ in M['head']))
print('men triangles',tot);json.dump(out,open('/tmp/w/site/house_men.json','w'))
