# The Iron Wheel as a world of its own, about the villa's size: one walkable stretch of the rim, all in one rough model, so the layout and the pictures agree.
# A proposal by Claude for the owner to react to (2026-12-27). Rough: nothing is slimmed, baked or playable.
# TAKE=hall|gallery|garden|tub|bath|dining|dinner|shell|vault|prow|outside|plan [SPP=20] [SIZE=1280] python wheelworld.py view   (setup: README; also /tmp/men2.json = house_men.json with the small trunks)
# Metres. +Y looks at the Earth and the hub; the war table stands at the origin. The rim curves gently round the hub, 118 m away. s runs along the rim (east +), t towards the Earth.
import os
TA=os.environ.get('TAKE','hall');os.environ['TAKE']='garden'
_p=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'periods.py')).read();_i=_p.index('{k:v for k,v in globals().items() if callable(v)}[TK]()');exec(compile(_p[:_i],'periods.py','exec'));TK=TA
MEN.update(json.load(open('/tmp/men2.json')))
def metal(n,c,r,m=.85):mat(n,c,r);MATS[n].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=m
metal('copper',(.62,.25,.11),.33);mat('oak2',(.21,.095,.042),.38);mat('coal',(1,.24,.03),.5,4);mat('velvet',(.018,.085,.060),.9);mat('sandm',(.56,.47,.33),.95);mat('enam',(.86,.85,.79),.25);mat('citrus',(.85,.36,.03),.5);mat('rosef',(.62,.10,.12),.7);mat('paperw',(.80,.74,.60),.9);mat('teal2',(.05,.22,.20),.35)
def speckle(n,c0,c1,sc,bands=0.):  # a surface that is not one flat colour
    m=MATS[n];N=m.node_tree.nodes;L=m.node_tree.links;g=N.new('ShaderNodeNewGeometry');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=6;L.new(g.outputs['Position'],t.inputs['Vector']);r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;L.new(t.outputs[0],r.inputs[0]);q=N.new('ShaderNodeMix');q.data_type='RGBA';L.new(r.outputs[0],q.inputs[0]);q.inputs[6].default_value=c0+(1,);q.inputs[7].default_value=c1+(1,);L.new(q.outputs[2],N['Principled BSDF'].inputs['Base Color'])
speckle('lawn',(.030,.075,.018),(.085,.150,.040),7);speckle('oak2',(.125,.062,.032),(.200,.105,.056),1.3);speckle('trav',(.46,.40,.31),(.62,.55,.44),2.2)
glazed('hamm',(.05,.20,.17),(.035,.15,.14),(.30,.36,.32),(.16,.16));glazed('hammf',(.66,.64,.56),(.58,.57,.50),(.36,.36,.32),(.30,.30))
glazed('enc',(.70,.68,.60),(.10,.20,.16),(.5,.47,.40),(.5,.5))
N=MATS['enc'].node_tree;ck=N.nodes.new('ShaderNodeTexChecker');ck.inputs[1].default_value=(.66,.63,.55,1);ck.inputs[2].default_value=(.12,.22,.17,1);ck.inputs['Scale'].default_value=1.7;ge=N.nodes.new('ShaderNodeNewGeometry');ro=N.nodes.new('ShaderNodeMapping');ro.inputs['Rotation'].default_value=(0,0,pi/4);ro.inputs['Location'].default_value=(0,0,.31);N.links.new(ge.outputs['Position'],ro.inputs[0]);N.links.new(ro.outputs[0],ck.inputs[0]);N.links.new(ck.outputs[0],N.nodes['Principled BSDF'].inputs['Base Color'])
R0=119.;ROOF=[];SIZES={}
# ---- lighter shapes than the other models use: as many sides as the thickness of a thing deserves, because a headset draws all of this twice
_tube,_lathe,_slab,_leafy=tube,lathe,slab,leafy
def tube(pts,r,mat,n=8):q=r(0) if callable(r) else r;return _tube(pts,r,mat,min(n,4 if q<.02 else 5 if q<.032 else 6 if q<.08 else 7))
def lathe(prof,mat,at=(0,0,0),n=22,sx=1,sy=1):q=max(p[0] for p in prof);return _lathe(prof,mat,at,n if mat in('scope','scopec') else min(n,7 if q<.045 else 10 if q<.1 else 18 if q<.36 else 28 if q<1.2 else 36),sx,sy)
def slab(pts,z0,z1,mat,bev=.03,seg=3,hole=None):return _slab(pts,z0,z1,mat,bev,min(seg,1 if bev<.045 else 2),hole)
def leafy(x,y,z,n,L,W,h,seed,mt='leaf'):
    if L>1.2:return _leafy(x,y,z,n,L,W,h,seed,mt)
    q=np.random.default_rng(seed);K=5
    for i in range(n):
        a=i*2.4+q.uniform(-.3,.3);V=[];l=L*q.uniform(.75,1.15);t0=1.40-.95*i/n
        for j in range(K+1):
            t=j/K;g=t0-1.25*t*t;c=Vector((0,0,z+h*(1-.7*i/n))) if j==0 else c+Vector((cos(g),0,sin(g)))*l/K;w=W*sin(pi*min(1,t*.93+.05))**.7;V+=[c+Vector((0,-w,.25*w)),c,c+Vector((0,w,.25*w))]
        o=reg(new('leaf',V,[f for j in range(K) for f in((j*3,j*3+1,j*3+4,j*3+3),(j*3+1,j*3+2,j*3+5,j*3+4))]),mt);o.matrix_world=Tr(x,y,0)@Rz(math.degrees(a))
def globe(x,y,z,r=.12,m='gas',top=None):
    lathe([(sin(t)*r,-cos(t)*r) for t in np.linspace(0,pi,8)],m,(x,y,z),n=12);lathe([(r*.45,r*.85),(r*.3,r*1.35),(0,r*1.4)],'brass',(x,y,z),n=9)
    if top:tube([(x,y,z+r),(x,y,top)],.012,'brass',4)
def chairb(M,wood='ebony',seat='wicker'):  # the bentwood chair of periods.py, for the headset
    L_(M,[(0,.43),(.205,.43),(.215,.45),(.20,.475),(0,.47)],seat,13);put(tube([(x,y,.44) for x,y in((-.15,.14),(.15,.14))],.014,wood,4),M)
    for x in(-.15,.15):put(tube([(x,.14,.44),(x*1.25,.18,0)],.014,wood,4),M)
    put(tube([(-.21,-.24,0),(-.17,-.17,.44),(-.18,-.24,.78),(-.10,-.27,.92),(0,-.275,.95),(.10,-.27,.92),(.18,-.24,.78),(.17,-.17,.44),(.21,-.24,0)],.015,wood,5),M);put(tube([(-.10,-.19,.46),(-.10,-.24,.74),(0,-.26,.84),(.10,-.24,.74),(.10,-.19,.46)],.010,wood,4),M)
    put(tube([(.15*cos(t),.15*sin(t),.22) for t in np.linspace(0,2*pi,9)],.009,wood,3),M)
def dome_(R,c,holes,m,na=72,ne=36,lo=-90):  # as in periods.py, but the edge of every opening is pulled onto its circle, so far fewer tiles do
    D=[(Vector((sin(rad(a))*cos(rad(e)),cos(rad(a))*cos(rad(e)),sin(rad(e)))),rad(s)) for a,e,s in holes];A=[[[2*pi*i/na,-pi/2+pi*j/ne] for i in range(na+1)] for j in range(ne+1)];dr=lambda a,e:Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)));F=[]
    for j in range(ne):
        if math.degrees(-pi/2+pi*(j+.5)/ne)<lo:continue
        for i in range(na):
            if all(dr(2*pi*(i+.5)/na,-pi/2+pi*(j+.5)/ne).angle(d)>=s for d,s in D):F.append(((j,i),(j,i+1),(j+1,i+1),(j+1,i)))
    P_={}
    for q in F:
        for j,i in q:
            d=dr(*A[j][i])
            for h,s in D:
                g=d.angle(h)
                if g<s+pi/ne*.30:ax=h.cross(d).normalized();d=Matrix.Rotation(s,3,ax)@h
            P_[j,i]=d
    k={q:n for n,q in enumerate(P_)};o=new('dome',[c+R*d for d in P_.values()],[tuple(k[v] for v in q) for q in F]);U=[]
    for q in F:
        for j,i in q:d=P_[j,i];a=math.atan2(d.x,d.y);b=2*pi*i/na;a+=2*pi*round((b-a)/(2*pi));U.append(((a if abs(d.z)<.98 else b)*R,math.asin(max(-1,min(1,d.z)))*R))
    u=o.data.uv_layers.new(name='u');u.data.foreach_set('uv',np.array(U,np.float32).ravel());return reg(o,m)
def hoop(R,c,az,el,sz,w,m,n=34):  # a true ring round an opening, closed without a seam
    d=Vector((sin(rad(az))*cos(rad(el)),cos(rad(az))*cos(rad(el)),sin(rad(el))));K=7;q=R*sin(rad(sz));return put(_lathe([(q+w*cos(2*pi*k/K),w*sin(2*pi*k/K)) for k in range(K+1)],m,n=n),Matrix.Translation(c+d*R*cos(rad(sz)))@d.to_track_quat('Z','Y').to_matrix().to_4x4())
for a,b in(('scope','brass'),('scopec','copper')):MATS[a]=MATS[b].copy();MATS[a].name=a # the telescope gets more of the picture than other brass
def WP(s,t,z=0):a=s/R0;r=R0-t;return Vector((r*sin(a),118-r*cos(a),z))
def WM(s,t,z=0,rot=0):return Matrix.Translation(WP(s,t,z))@Rz(math.degrees(s/R0)+rot)
def strip(s0,s1,t0,t1,z0,z1,m,n=16):return slab([tuple(WP(s0+(s1-s0)*i/n,t0)[:2]) for i in range(n+1)]+[tuple(WP(s1+(s0-s1)*i/n,t1)[:2]) for i in range(n+1)],z0,z1,m,0)
class roof:  # what is lifted off for the plan
    def __enter__(s):s.k=len(OBJ)
    def __exit__(s,*a):ROOF.extend(OBJ[s.k:])
class part:  # counts the triangles of each place
    def __init__(s,n):s.n=n
    def __enter__(s):s.k=len(OBJ)
    def __exit__(s,*a):SIZES.setdefault(s.n,[]).extend(OBJ[s.k:])
def rail(pts,m='brass',post='white2',h=1.02,gap=.45):
    pts=[Vector(p) for p in pts];up=Vector((0,0,1));tube([p+up*h for p in pts],.035,m,8);tube([p+up*.10 for p in pts],.018,post,5)
    for a,b in zip(pts,pts[1:]):
        k=max(1,round((b-a).length/gap))
        for i in range(k):p=a.lerp(b,i/k);tube([p,p+up*h],.013,post,5)
    tube([pts[-1],pts[-1]+up*h],.013,post,5)
def rayhit(c,d,poly):
    best=1e9
    for a,b in zip(poly,poly[1:]+poly[:1]):
        ex,ey=b[0]-a[0],b[1]-a[1];k=d[0]*ey-d[1]*ex
        if abs(k)<1e-9:continue
        t=((a[0]-c[0])*ey-(a[1]-c[1])*ex)/k;u=((a[0]-c[0])*d[1]-(a[1]-c[1])*d[0])/k
        if t>0 and -1e-6<=u<=1+1e-6:best=min(best,t)
    return c[0]+d[0]*best,c[1]+d[1]*best
def wallh(M,out,hole,c,m,th=.3,n=48):  # an upright wall in M's xz plane with one opening
    cr=lambda p:[b for a,b,d in zip(p[-1:]+p[:-1],p,p[1:]+p[:1]) if abs(Vector((b[0]-a[0],b[1]-a[1])).angle_signed(Vector((d[0]-b[0],d[1]-b[1])),0))>1.];K=[math.atan2(z-c[1],x-c[0])%(2*pi) for x,z in cr(out)+cr(hole)];A=sorted([a for a in(2*pi*i/n for i in range(n)) if all(abs(a-k)>.03 for k in K)]+K);n=len(A);o=[rayhit(c,(cos(a),sin(a)),out) for a in A];h=[rayhit(c,(cos(a),sin(a)),hole) for a in A];V=[M@Vector((x,y,z)) for y in(0,th) for x,z in o]+[M@Vector((x,y,z)) for y in(0,th) for x,z in h];F=[]
    for i in range(n):j=(i+1)%n;F+=[(i,j,2*n+j,2*n+i),(2*n+i,2*n+j,3*n+j,3*n+i),(n+j,n+i,3*n+i,3*n+j),(j,i,n+i,n+j)]
    return reg(new('wall',V,F),m,smooth=False)
circ=lambda r,x=0,z=0,n=48:[(x+r*cos(2*pi*i/n),z+r*sin(2*pi*i/n)) for i in range(n)]
door_=lambda w=.6,h=2.15:[(-w,0),(w,0),(w,h-w)]+[(w*cos(t),h-w+w*sin(t)) for t in np.linspace(0,pi,13)[1:-1]]+[(-w,h-w)]
def lamp(p,e=22,top=None,r=.12,c=(1,.78,.48)):globe(*p,r,top=top);light((p[0],p[1],p[2]-.2),e,c,.2)
def bush(p,h,m):o=lathe([(0,0),(.5,.25),(.55,.55),(.3,.85),(0,1)],m,n=8);o.matrix_world=Matrix.Translation(p)@Matrix.Scale(h,4)
def armch(M,m='wicker'):
    put(arc(.33,.40,rad(65),rad(295),.05,.72,m,.03,n=14),M);L_(M,[(.33,.05),(.33,.36),(0,.40)],m,16);L_(M,[(.29,.38),(.31,.44),(.26,.49),(0,.50)],'canvas',16)
def sign(M,w=1.15,h=.36):B_(M,-w/2,w/2,-h/2,h/2,0,.02,'enam',bev=0);B_(M,-w/2-.02,w/2+.02,-h/2-.02,h/2+.02,-.01,.012,'ink',bev=0);text('THESE MEN\nARE DEAF',M@Tr(0,.035,.022),.125,'ink','sign',.002)
def folk(x,y,m,z=0,a=0):person(x,y,a,m,z)
DOORS={}
class leaf:  # a part that moves: made shut, then turned open round its hinge for the baking; the page turns it shut again
    def __init__(s,n,hinge,deg):s.n,s.h,s.d=n,Vector(hinge),deg
    def __enter__(s):s.k=len(OBJ)
    def __exit__(s,*a):
        bpy.context.view_layer.update();T=Matrix.Translation(s.h)@Rz(s.d)@Matrix.Translation(-s.h);DOORS[s.n]=(list(s.h),s.d)
        for o in OBJ[s.k:]:o.matrix_world=T@o.matrix_world;o['door']=s.n
def ringhole(r,c,x=0,z=0,n=16):return circ(r,x,z,n)
W,SP,Y0,Y1,WS,WC=7.5,4.9,-10.,10.,4.,.8   # hall half-width, spring height, ends; wing half-width and spring height
def hall():
    slab([(-W-.3,Y0-.2),(W+.3,Y0-.2),(W+.3,Y1+.2),(-W-.3,Y1+.2)],-.4,0,'enc',0);slab([(-W-.5,Y0-.4),(W+.5,Y0-.4),(W+.5,Y1+.4),(W*.6,Y1+2.2),(-W*.6,Y1+2.2),(-W-.5,Y1+.4)],-3.6,-.41,'hull',0);slab(ring_o(3.5),0,.012,'velvet',0);slab(ring_o(3.3),0,.016,'creamc' if 'creamc' in MATS else 'canvas',0);slab(ring_o(3.2),0,.02,'velvet',0)
    Y=np.linspace(Y0,Y1,9)
    with roof():
        for y in Y:
            tube([Vector((-W*cos(t),y,SP+W*sin(t))) for t in np.linspace(0,pi,26)],.10,'white2',7);tube([Vector((-(W-.7)*cos(t),y,SP+(W-.7)*sin(t))) for t in np.linspace(0,pi,26)],.045,'white2',5);[tube([(-(W-.05)*cos(t),y,SP+(W-.05)*sin(t)),(-(W-.7)*cos(t+.07),y,SP+(W-.7)*sin(t+.07))],.024,'white2',4) for t in np.linspace(.05,pi-.12,20)]
        for t in np.linspace(0,pi,17):tube([(-W*cos(t),Y0,SP+W*sin(t)),(-W*cos(t),Y1,SP+W*sin(t))],.035 if 0<t<3.1 else .09,'white2',5)
        for y in(Y0,Y1):
            for t in np.linspace(pi/10,pi*9/10,9):tube([(-2.4*cos(t),y,SP+2.4*sin(t)),(-W*cos(t),y,SP+W*sin(t))],.045,'white2',5)
            for r in(2.4,5.0):tube([(-r*cos(t),y,SP+r*sin(t)) for t in np.linspace(0,pi,28)],.05,'white2',6)
            tube([(-W,y,SP),(W,y,SP)],.09,'white2',7)
    J=(-5.6,3.6)  # the wings open here
    for s in(-1,1):
        for y in Y:
            if not(J[0]<y<J[1]):tube([(s*W,y,0),(s*W,y,SP)],.10,'white2',7);rivets([(s*(W-.11),y+d,z) for z in np.arange(.2,SP,.3) for d in(-.05,.05)],r=.03)
        for a,b in((Y0,J[0]+.1),(J[1]+.1,Y1)):B_(I4,min(s*W,s*(W+.2)),max(s*W,s*(W+.2)),a,b,-.4,.9,'hull',bev=0);[tube([(s*W,a,z),(s*W,b,z)],.03,'white2',5) for z in(.95,2.3,3.6)]
        tube([(s*W,J[0]+.1,0),(s*W,J[0]+.1,SP)],.12,'white2',8);tube([(s*W,J[1]+.1,0),(s*W,J[1]+.1,SP)],.12,'white2',8)
        for y0,y1 in((5.2,9.3),):  # beds with palms, kept low so the view stays open
            B_(I4,min(s*4.9,s*7.2),max(s*4.9,s*7.2),y0,y1,0,.42,'white2',bev=.04);B_(I4,min(s*5.0,s*7.1),max(s*5.0,s*7.1),y0+.1,y1-.1,.40,.435,'soil',bev=0)
            for i,y in enumerate((6.0,8.4)):palm(s*(6.0+.5*i),y,2.6+1.3*i,13,1.9,i+(s>0)*2,.4)
            for i in range(12):leafy(s*nz_.uniform(5.2,6.9),nz_.uniform(y0+.3,y1-.3),.4,8,nz_.uniform(.5,1.0),.10,.35,300+i,['leaf','leaf3','leaf2'][i%7%3])
    for x in(1.3,4.4):
        for s in(-1,1):tube([(s*x,Y1,0),(s*x,Y1,SP)],.05,'white2',6)
    for s in(-1,1):rail([(s*1.3,Y1,0),(s*W,Y1,0)],'brass')
    dinner('smoked','iron',seat='wicker',wood='ebony')
    for x,y in((-2.0,-.8),(2.0,-.8),(0,2.2)):globe(x,y,3.5,.15,top=11.5);light((x,y,3.3),30,(1,.80,.52),.3)
    M=Tr(-5.75,4.25,0)@Rz(62)@Matrix.Scale(.72,4);B_(M,-1.5,1.5,.05,.13,.82,3.62,'smoked',bev=0);board([tuple(M@Vector(p)) for p in((-1.42,.045,.90),(1.42,.045,.90),(1.42,.045,3.52),(-1.42,.045,3.52))]);[put(tube([(x,.10,0),(x,.10,3.62)],.05,'smoked',7),M) for x in(-1.2,1.2)];put(tube([(0,.10,3.4),(0,1.3,0)],.04,'smoked',6),M)  # the big copy of the map
def gallery():
    G=3.3;e=[(-W+.05,-6.4),(-3.2,-6.2)]+[(3.2*sin(t),-6.2+1.1*cos(t)) for t in np.linspace(-pi/2,pi/2,15)][1:-1]+[(3.2,-6.2),(W-.05,-6.4)];slab(([(-W+.05,Y0+.05)]+[(W-.05,Y0+.05)]+e[::-1]),G-.16,G,'smoked',0);E=[Vector((x,y,G)) for x,y in e];rail(E[:-2]+[Vector((4.4,-6.25,G))],'smoked');rail([Vector((6.4,-6.37,G)),E[-1]],'smoked');tube([p-Vector((0,0,.12)) for p in E],.09,'white2',6)
    for x in(-6.9,-3.2,3.2,6.9):tube([(x,-6.4,0),(x,-6.4,G-.1)],.075,'white2',9);[tube([(x,-6.4,G-.75),(x+s*.25,-6.4,G-.42),(x+s*.62,-6.4,G-.2)],.03,'white2',5) for s in(-1,1)]
    c=Vector((5.4,-5.05,0));n=17;tube([c,c+Vector((0,0,G+1.05))],.07,'white2',10);hr=[]  # an iron spiral stair
    for i in range(n):
        a=rad(-100+i*(330/n));z=G*(i+1)/n;b=a+rad(24);put(slab([(.05*cos(a),.05*sin(a)),(1.15*cos(a),1.15*sin(a)),(1.15*cos(b),1.15*sin(b)),(.05*cos(b),.05*sin(b))],z-.05,z,'smoked',0),Matrix.Translation(c));p=c+Vector((1.12*cos(b),1.12*sin(b),z));hr.append(p+Vector((0,0,.95)));tube([p,hr[-1]],.014,'white2',5)
    tube(hr,.03,'brass',7)
    wallh(Tr(0,Y0,0)@Rz(180)@Tr(0,-.02,0),[(-W,0),(W,0),(W,G),(-W,G)],circ(1.12,3.7,1.32),(3.7,1.32),'oak2')
    for x in np.arange(-.9,7.2,1.35):B_(I4,x-.55,x+.55,Y0+.02,Y0+.05,.3,2.7,'smoked',bev=0)
    # the pneumatic post: one brass hatch for each power; pipes run to every part of the ship
    B_(I4,1.3,6.7,Y0+.05,Y0+.75,0,.95,'oak2',bev=.02);B_(I4,1.2,6.8,Y0+.03,Y0+.82,.95,1.0,'leatherg',bev=0)
    for i in range(7):
        x=1.75+.75*i;L_(Tr(x,Y0+.32,1.0),[(.15,0),(.15,.42),(.10,.55),(.07,.62)],'brass',16);tube([(x,Y0+.32,1.6),(x,Y0+.32,2.55),(x-.1*i,Y0+.35,2.85)],.05,'brass',8);L_(Tr(x,Y0+.48,1.2)@Rx(-90),[(0,.02),(.085,.02),(.085,0)],'p%d'%(i+1),16)
    for k in range(3):
        z,q=2.86+.0*k,.055;x=-W+.35+.16*k;tube([(1.0+.3*k,Y0+.35+.14*k,z),(x,Y0+.35+.14*k,z),(x,-6.6,z),(x,-5.9,SP-.3-.15*k),(x,3.6,SP-.3-.15*k)],q,'brass',8)
    for x in(-5.4,0,4.0):lamp((x,-8.2,2.72),26,G-.1)
    B_(I4,-1.6,.6,Y0+.15,Y0+.7,0,.45,'leatherg',bev=.06,seg=2);B_(I4,-1.6,.6,Y0+.06,Y0+.25,.4,.95,'leatherg',bev=.06,seg=2)
    for x,a in((-5.6,150),(-3.9,195),(-1.0,172)):armch(Tr(x,-8.3,G)@Rz(a+180))
    lamp((0,-9.0,G+2.2),40,SP+5);folk(-1.5,-6.7,'p6',G);folk(-.8,-6.6,'p7',G)
def wing(sg,n=7):  # an arched glasshouse along the rim, s from the hall to 19 m out
    s0,s1=W+.1,19.;S_=np.linspace(s0,s1,n);sec=[(-WS,0)]+[(-WS*cos(t),WC+WS*sin(t)) for t in np.linspace(0,pi,19)]+[(WS,0)]
    strip(*sorted((sg*(s0-.1),sg*s1)),-WS-.25,WS+.25,-.4,-.001,'hull')
    for a,b,t in((s0,s1,-WS),)+(((s0,12.8,WS),(14.4,s1,WS)) if sg<0 else ((s0,s1,WS),)):strip(*sorted((sg*a,sg*b)),min(t,t*1.06),max(t,t*1.06),-.4,.45 if t>0 else .8,'hull') # in the garden the wall and its irons leave the way out to the bathing ball open
    with roof():
        way=lambda s:sg<0 and 12.7<s<14.5
        for s in S_:tube([WP(sg*s,t,z) for t,z in(sec[:-3] if way(s) else sec)],.08,'white2',7)
        for t,z in sec[1:-1:2]:
            for q in([[*S_[S_<12.8],12.8],[14.4,*S_[S_>14.4]]] if sg<0 and t>0 and z<1 else [S_]):tube([WP(sg*s,t,z) for s in q],.03,'white2',5)
        for s in(S_[:-1]+S_[1:])/2:tube([WP(sg*s,t,z) for t,z in(sec[:-3] if way(s) else sec)],.03,'white2',5)
        if sg<0:
            for s in(12.8,14.4):tube([WP(-s,t,z) for t,z in sec[-4:]],.05,'white2',6)
    M=WM(sg*s1,0)@Rz(90 if sg<0 else -90);wallh(M,[(-WS,0),(WS,0)]+[(WS*cos(t),WC+WS*sin(t)) for t in np.linspace(0,pi,25)],door_(.68,2.3),(0,1.1),'oak2');put(tube([(x,-.03,z) for x,z in door_(.72,2.36)],.05,'brass',7),M)
    for r_ in(2.15,3.05):put(tube([(r_*cos(t),-.03,WC+r_*sin(t)) for t in np.linspace(.0 if r_>3 else .25,pi-(.0 if r_>3 else .25),28)],.035,'smoked',5),M)
    [put(tube([(r_*cos(t),-.03,WC+r_*sin(t)) for r_ in(2.15,3.88)],.045,'smoked',5),M) for t in np.linspace(.0,pi,9)[1:-1]];put(tube([(-3.9,-.03,.95),(-.80,-.03,.95)],.035,'smoked',5),M);put(tube([(.80,-.03,.95),(3.9,-.03,.95)],.035,'smoked',5),M)
    return M  # panelling round the door
def west():  # the winter garden
    M=wing(-1);strip(-19,-W,-WS,WS,0,.01,'lawn')
    c=[(s,.9*sin(-(s+7.5)*.62)) for s in np.linspace(-19,-7.4,40)];slab([tuple(WP(s,t-.85)[:2]) for s,t in c]+[tuple(WP(s,t+.85)[:2]) for s,t in c[::-1]],0,.03,'trav',0)
    b=[(s_,t) for t,s_ in((t,-15.6+.35*sin(t*1.1)) for t in np.linspace(-3.9,3.9,22))];slab([tuple(WP(s-.42,t)[:2]) for s,t in b][::-1]+[tuple(WP(s+.42,t)[:2]) for s,t in b],0,.045,'pooll',0)  # a stream under a small bridge
    t0=.9*sin(8.1*.62)
    for i in range(9):s=-16.6+2.0*i/8;z=.10+.30*sin(pi*i/8);B_(WM(s,t0,z),-.14,.14,-.95,.95,-.05,0,'smoked',bev=0)
    for q in(-.95,.95):tube([WP(-16.7+2.2*i/8,t0+q,.85+.30*sin(pi*i/8)) for i in range(9)],.035,'smoked',7);[tube([WP(-16.7+2.2*i/8,t0+q,.05+.3*sin(pi*i/8)),WP(-16.7+2.2*i/8,t0+q,.85+.30*sin(pi*i/8))],.018,'white2',5) for i in(0,2,4,6,8)]
    pm=WM(-11.2,-2.5);L_(pm@Matrix.Diagonal((1.45,.85,1,1)),[(1.15,0),(1.3,.0),(1.32,.22),(1.12,.24),(1.10,.10),(0,.10)],'trav',36);L_(pm@Matrix.Diagonal((1.45,.85,1,1)),[(1.11,.16),(0,.16)],'pooll',36);[L_(pm@Tr(x,y,.17),[(.24,0),(0,.012)],'leaf3',10) for x,y in((-.8,.3),(-.3,-.35),(.7,.25),(1.0,-.1))]
    bm=WM(-11.0,2.45);[put(tube([(x,0,.8),(x,0,4.3)],.012,'smoked',5),bm) for x in(-1.2,1.2)];B_(bm,-1.4,1.4,-.22,.24,.74,.80,'smoked',bev=.02);B_(bm,-1.3,1.3,-.20,.22,.80,.86,'rosef',bev=.03);B_(bm,-1.4,1.4,-.26,-.21,.98,1.20,'smoked',bev=.01)  # leaning height
    for i,(s,t,h) in enumerate(((-8.6,-3.0,3.0),(-9.0,3.2,2.0),(-13.4,-3.2,3.4),(-14.2,3.1,2.2),(-17.6,-2.9,2.9),(-17.8,3.0,1.9))):p=WP(s,t);palm(p.x,p.y,h,13,1.7,i)
    for i in range(46):
        s=nz_.uniform(-18.7,-7.9);t=nz_.choice([-1,1])*nz_.uniform(2.0,3.8)
        if (abs(s+11.1)<2.0) or abs(s+15.6)<.7 or(t>0 and -14.9<s<-12.3):continue
        p=WP(s,t);leafy(p.x,p.y,.0,8,nz_.uniform(.45,.95),.10,.32,700+i,['leaf','leaf3','leaf2'][i%3])
    for s,t in((-8.2,2.0),(-12.6,-1.8),(-16.9,1.9)):  # orange trees in tubs
        q=WM(s,t);L_(q,[(0,0),(.27,0),(.34,.5),(.28,.44),(0,.44)],'brass',18);put(tube([(0,0,.4),(0,0,1.3)],.035,'bark',6),q);L_(q,[(sin(a)*.52,1.72-cos(a)*.52) for a in np.linspace(0,pi,11)],'leaf',18);[L_(q@Tr(.5*cos(a)*cos(e),.5*sin(a)*cos(e),1.72+.5*sin(e)),[(0,-.06),(.043,-.043),(.06,0),(.043,.043),(0,.06)],'citrus',7) for a,e in zip(np.linspace(0,11,12),(.1,.5,-.3)*4)]
    for s in(-9.4,-13.0,-17.0):p=WP(s,0);lamp((p.x,p.y,3.1),30,4.75)
    p=WP(-13.2,-.9);folk(p.x,p.y,'p3');sign(WM(-18.94,1.55,1.62)@Rz(90)@Rx(90))
def tub():  # the glass bathing ball: open to everyone's eyes
    c=WM(-13.6,8.6);R=2.9;L_(c,spl([(0,-2.9),(1.4,-2.55),(2.5,-1.5),(2.9,-.2),(2.95,0)],4),'hull',40);L_(c,[(2.95,-.06),(2.95,.02),(0,.02)],'smoked',40);L_(c,fillet([(1.72,.02),(1.72,.55),(2.05,.58),(2.12,.50),(2.12,.02)],.04),'hammf',44);L_(c,[(1.73,.44),(0,.44)],'pooll',40)
    a0,a1=rad(-90-26),rad(-90+26)
    with roof():
        for k in range(12):a=2*pi*(k+.5)/12;put(tube([(R*cos(e)*cos(a),R*cos(e)*sin(a),R*sin(e)) for e in np.linspace(.0,pi/2,12)],.045,'white2',6),c)
        for e in(.42,.85):put(tube([(R*cos(e)*cos(a),R*cos(e)*sin(a),R*sin(e)) for a in np.linspace(0,2*pi,49)],.035,'white2',5),c)
    put(tube([(R*cos(a),R*sin(a),1.0) for a in np.linspace(a1,a0+2*pi,40)],.035,'brass',7),c);strip(-14.4,-12.8,WS,5.75,-.12,.0,'smoked',4);[rail([WP(s,WS+.1),WP(s,5.8)]) for s in(-14.4,-12.8)]
    for x,y,m in((-.75,.85,'p1'),(.75,.8,'p4'),(1.15,-.1,'p7')):p=c@Vector((x,y,0));folk(p.x,p.y,m,-.62)
    H=WM(-13.6,5.62)
    with leaf('ball',H@Vector((-.76,0,0)),-88):
        put(tube([(-.74,0,.12),(-.74,0,1.0),(.70,0,1.0),(.70,0,.12),(-.74,0,.12)],.028,'brass',6),H);[put(tube([(x,0,.12),(x,0,1.0)],.012,'white2',4),H) for x in np.linspace(-.58,.54,8)];put(tube([(-.74,0,.56),(.70,0,.56)],.016,'brass',5),H)
    put(tube([(2.5,-1.2,0),(2.5,-1.2,1.35),(2.3,-1.1,1.5)],.03,'brass',6),c);L_(c@Tr(2.28,-1.09,1.22),[(0,.22),(.04,.2),(.07,.1),(.13,0)],'brass',14)  # a bell to ask to come in
def bath():  # the hammam of the deaf old men; can be locked
    c=WP(-24,0,1.1);R=4.1;H=[(-12,10,24),(101.5,-2,17.5),(0,90,66 if TA=='plan' else 9)];dome_(R,c,H,'hamm',72,36,lo=-17)
    for a,e,s in H:hoop(R-.02,c,a,e,s,.15,'trav',34)
    for i in range(10):a=2*pi*i/10+.3;d=Vector((cos(a)*cos(.95),sin(a)*cos(.95),sin(.95)));L_(Matrix.Translation(c+d*(R-.03))@(-d).to_track_quat('Z','Y').to_matrix().to_4x4(),[(.17,.0),(0,.0)],'win',14)
    with roof():lathe([(R*1.03*cos(e),1.1+R*1.03*sin(e)) for e in np.linspace(-.3,1.40,18)],'white2',tuple(c-Vector((0,0,1.1))),n=48) if TA!='bath' else None
    M=WM(-24,0);L_(M,[(4.0,-.4),(4.0,0),(0,0)],'trav',48);L_(M@Tr(-.2,.1,0),fillet([(1.75,0),(1.75,.42),(1.45,.46),(1.42,.0)],.04),'trav',48);L_(M@Tr(-.2,.1,0),[(1.44,.34),(0,.34)],'pooll',44)
    put(arc(2.75,3.9,rad(105),rad(285),0,.45,'trav',.03,n=40),M@Rz(-60));strip(-20.4,-19,-.8,.8,-.3,.0,'trav',3)
    with roof():
        for s in(-19.2,-19.8,-20.3):put(tube([(x,0,z) for x,z in door_(.80,2.4)],.07,'brass',6),WM(s,0)@Rz(90))
        V=[WM(s,0)@Rz(90)@Vector((x,0,z)) for s in(-19,-20.5) for x,z in door_(.85,2.45)[1:]+door_(.85,2.45)[:1]];n=len(V)//2;reg(new('neck',V,[(i,i+1,n+i+1,n+i) for i in range(n-1)]),'leather')
    D=WM(-19.04,0)@Rz(90)
    with leaf('bath',D@Vector((.67,.03,0)),-93):
        wallh(D,[(x*.985,z-(.012 if z>.1 else -.012)) for x,z in door_(.675,2.29)],circ(.15,0,1.60,18),(0,1.60),'oak2',th=.055,n=30)
        for y in(-.012,.067):put(tube([(.165*cos(t),y,1.60+.165*sin(t)) for t in np.linspace(0,2*pi,19)],.022,'brass',6),D);[B_(D,-.62,.62,min(y,y*.5),max(y,y*.5),z-.035,z+.035,'smoked',bev=0) for z in(.35,1.05)]
        for y,q in((-.012,-90),(.067,90)):L_(D@Tr(-.52,y,1.08)@Rx(-q),[(.05,0),(.05,.03),(.02,.06),(.055,.09),(0,.10)],'brass',10)
    e=Vector(EYE) if TA=='bath' else WP(-20,0,1.7)
    def m(k,x,y,z,a,look=True):man(k,M@Tr(x,y,z)@Rz(a),e if look else None)
    m('bench',-.6,-3.25,.0,5);m('bench',-3.3,-.75,.0,-70);m('bench',-2.9,1.7,.0,-115);m('bath',-.9,.55,.16,-110);m('bath',.35,.95,.16,-190);m('shower',1.9,-2.6,0,30)
    light(tuple(c+Vector((0,0,2.2))),200,(1,.80,.56),1.0);light(tuple(M@Vector((-1.6,-1.2,2.0))),14,(1,.72,.42),.3)
def dining():  # east: dinner with a view of the war, and velvet round the fire
    wing(1);strip(W,19,-WS,WS,0,.012,'teak');strip(9.2,18.2,2.15,3.15,.80,.88,'smoked',20);strip(9.4,18.0,2.35,2.95,.10,.18,'ebony',20)
    for s in np.linspace(9.8,17.6,5):L_(WM(s,2.65),spl([(.22,0),(.10,.08),(.06,.35),(.10,.7),(.2,.80)],3),'ebony',12)
    strip(9.3,18.1,2.50,2.80,.88,.886,'canvas',20)
    for i in range(7):
        s=10.0+1.2*i;M=WM(s,2.32,.886);L_(M,[(0,.004),(.09,.004),(.14,.018),(.143,.021),(.08,.012),(0,.012)],'china',20);[L_(M@Tr(x,.22,0),[(0,0),(.034,.002),(.004,.008),(.004,.08),(.034,.12),(.036,.17),(.031,.17),(.027,.13),(0,.12)],'china',10) for x in(.13,.22)];chairb(WM(s,1.85),'ebony','leatherg');B_(M,-.09,.09,-.13,-.115,.0,.004,'p%d'%(i+1),bev=0)
        if i%2:L_(WM(s-.6,2.65,.886),[(.07,0),(.02,.03),(.015,.26),(.04,.28),(0,.28)],'brass',10);L_(WM(s-.6,2.65,1.16),[(.012,0),(.012,.14),(0,.15)],'lamp',6)
    c=WM(13.6,-1.35);put(arc(1.75,2.45,rad(50),rad(310),.02,.44,'velvet',.09,n=30,seg=3),c);put(arc(2.30,2.60,rad(48),rad(312),.02,.92,'velvet',.10,n=30,seg=3),c);L_(c,[(2.9,0),(2.9,.018),(0,.018)],'ox',44)
    L_(c,fillet([(0,.02),(.34,.02),(.16,.12),(.14,.30),(.62,.50),(.68,.60),(.60,.60),(.40,.48),(0,.46)],.03),'copper',32);[L_(c@Tr(.30*cos(a)*q,.30*sin(a)*q,.50),[(.12,0),(.10,.10),(0,.14)],'coal',7) for a,q in((0,0),(.6,1),(1.9,1),(3.1,1),(4.3,1),(5.4,1))];p=c@Vector((0,0,.95));light(p,70,(1,.45,.16),.3)
    g=WM(8.7,-3.0);B_(g,-.32,.32,-.32,.32,0,.82,'oak2',bev=.02);B_(g,-.24,.24,-.24,.24,.82,1.0,'smoked',bev=.02);L_(g@Tr(0,0,1.0),[(.19,0),(.19,.02),(0,.02)],'ink',24);put(tube([(.2,.2,1.0),(.2,.2,1.25),(.05,.15,1.45),(-.05,.0,1.52)],.025,'brass',7),g);L_(g@Tr(-.05,0,1.52)@Rx(-55),spl([(.03,0),(.06,.2),(.14,.4),(.36,.58)],4),'brass',20)  # a gramophone
    for s,t in((8.5,2.9),(18.2,-3.0)):p=WP(s,t);palm(p.x,p.y,1.8,12,1.4,int(s));L_(WM(s,t),[(0,0),(.28,0),(.36,.5),(.3,.44),(0,.44)],'brass',18)
    for s in(9.8,13.6,17.2):p=WP(s,.3);lamp((p.x,p.y,3.1),34,4.7)
    for s,t,m in((10.6,.1,'p2'),(17.0,1.3,'p5')):p=WP(s,t);folk(p.x,p.y,m)
def shell():  # a docked shell, padded, for private talks; can be locked
    s=23.2;M=WM(s,0);inside=TA=='shell'
    with roof():
        for q in np.arange(19.2,20.9,.42):put(tube([(x,0,z) for x,z in door_(.80,2.4)],.06,'brass',6),WM(q,0)@Rz(90))
        V=[WM(q,0)@Rz(90)@Vector((x,0,z)) for q in(19,21.1) for x,z in door_(.85,2.45)[1:]+door_(.85,2.45)[:1]];n=len(V)//2;reg(new('neck',V,[(i,i+1,n+i+1,n+i) for i in range(n-1)]),'leather')
        if not inside:bullet(M@Tr(0,0,2.6),1.32,'p4')
    strip(19,21.15,-.8,.8,-.3,0,'trav',3);R=2.4;n,k=96,13;wins=[(0,1.62,.79),(-90,1.05,1.0)];V=[];F=[]
    for j in range(k+1):
        for i in range(n):a=2*pi*i/n;z=.85+1.75*j/k;u=a*16/(2*pi);v=j/6;q=abs(sin(pi*(u+v))*sin(pi*(u-v)))**.8;r=R-.055*q;V.append(M@Vector((*P(r,a),z)))
    for j in range(k):
        for i in range(n):
            a=(i+.5)*360/n;z=.85+1.75*(j+.5)/k
            if math.hypot(rad((a-wins[0][0]+180)%360-180)*R,z-wins[0][1])<wins[0][2] or abs((a+90+180)%360-180)<29.5:continue
            e=i+j;d=i-j;q=[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] # six steps to a diamond; the crease runs along the stitching
            F+=[(q[0],q[1],q[3]),(q[1],q[2],q[3])] if (e+1)%6==0 else [(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    reg(new('pad',V,F),'leather');q=M@Tr(0,R-.02,1.62)@Rx(90);r=.72;L_(q,fillet([(r-.05,-.3),(r-.03,.16),(r+.10,.20),(r+.17,.12),(r+.17,-.1)],.02),'brass',44);[L_(q@Tr((r+.05)*cos(t),(r+.05)*sin(t),.19),[(.03,0),(.024,.02),(0,.026)],'brass',7) for t in np.linspace(0,2*pi,13)[:-1]]
    L_(M,[(R+.1,-.2),(R+.1,0),(0,0)],'ebony',48);L_(M,[(1.55,0),(1.55,.015),(0,.015)],'ox',44);put(arc(R-.75,R-.02,rad(-62),rad(242),.02,.46,'leather',.07,n=36,cap=False,seg=3),M);put(arc(R-.24,R,rad(-62),rad(242),.42,.90,'leather',.06,n=36,cap=False,seg=3),M)
    hx=-2.08;H=M@Tr(hx,0,0)@Rz(-90);wallh(H,[(-1.21,0),(1.21,0),(1.21,2.62),(-1.21,2.62)],circ(.80,0,1.06,28),(0,1.06),'leather',th=.05,n=28)  # x runs across, y into the corridor
    put(tube([(.83*cos(t),0,1.06+.83*sin(t)) for t in np.linspace(0,2*pi,33)],.05,'brass',7),H);[L_(H@Tr(.95*cos(t),0,1.06+.95*sin(t))@Rx(90),[(.03,0),(.024,.02),(0,.026)],'brass',6) for t in np.linspace(0,2*pi,17)[:-1]]
    with leaf('shell',H@Vector((.80,.06,0)),96):
        wallh(H@Tr(0,.02,0),circ(.785,0,1.06,28),circ(.12,0,1.60,14),(0,1.60),'copper',th=.09,n=28);put(tube([(.135*cos(t),.0,1.60+.135*sin(t)) for t in np.linspace(0,2*pi,17)],.022,'brass',6),H);put(tube([(.135*cos(t),.13,1.60+.135*sin(t)) for t in np.linspace(0,2*pi,17)],.022,'brass',6),H)
        for y,q in((0,90),(.12,-90)):
            K_=H@Tr(0,y,.98)@Rx(q);put(tube([(.27*cos(t),.27*sin(t),.12) for t in np.linspace(0,2*pi,25)],.026,'brass',6),K_);[put(tube([(.27*cos(t),.27*sin(t),.12),(-.27*cos(t),-.27*sin(t),.12)],.017,'brass',4),K_) for t in(0,pi/2)];L_(K_,[(.05,0),(.05,.13),(0,.15)],'brass',8)
    with roof():L_(M,spl([(R,2.6),(R-.15,3.2),(R-.8,3.9),(.9,4.3),(0,4.4)],5),'smoked',48);[put(tube([(*P(r-.02,2*pi*i/12),z-.02) for r,z in spl([(R,2.6),(R-.15,3.2),(R-.8,3.9),(.9,4.3),(.1,4.4)],3)],.035,'brass',5),M) for i in range(12)];L_(M,[(R-.10,2.52),(R+.02,2.52),(R+.02,2.68),(R-.10,2.68)],'ebony',48)
    L_(M,spl([(.26,.015),(.10,.08),(.05,.3),(.08,.6),(.40,.68)],3),'ebony',18);L_(M,[(0,.68),(.44,.68),(.46,.70),(.44,.72),(0,.72)],'smoked',30);p=M@Vector((0,0,2.55));lamp(tuple(p),95,4.3,.12);B_(M@Rz(24),-.16,.16,-.11,.11,.72,.724,'paperw',bev=0);folk(*(M@Vector((.95,.75,0)))[:2],'p5',-.32)
def skins():  # iron plates over the parts that show from outside
    for a,b,c_,d in((-6.95,-6.82,-15.75,-10.4),(-.78,-.65,-15.75,-10.4),(-6.95,-.65,-15.75,-15.62)):B_(I4,a,b,c_,d,-.4,3.2,'hull',bev=0)
    with roof():B_(I4,-6.95,-.65,-15.75,-10.4,3.16,3.28,'hull',bev=0);rivets([(x,-15.77,z) for x in np.arange(-6.7,-.7,.4) for z in(.1,3.0)],r=.05)
    for sg in(-1,1):wallh(WM(sg*19.32,0)@Rz(90 if sg<0 else -90),[(-WS,0),(WS,0)]+[(WS*cos(t),WC+WS*sin(t)) for t in np.linspace(0,pi,25)],door_(.86,2.5),(0,1.1),'hull',.06)
def vault():  # the treaty vault behind the round door; can be locked
    x0,x1,y0,y1,H=-6.6,-1.0,-15.4,Y0-.35,2.95;cx=-3.7
    wallh(Tr(0,Y0-.42,0),[(-W,-.4),(W,-.4),(W,3.4),(-W,3.4)],circ(1.10,-3.7,1.32),(-3.7,1.32),'oak2',.10)
    B_(I4,x0-.2,x1+.2,y0-.2,y1+.3,-.35,0,'ebony',bev=0);B_(I4,x0+.6,x1-.6,y0+.7,y1-.5,0,.012,'velvet',bev=0)
    with roof():B_(I4,x0-.2,x1+.2,y0-.2,y1+.3,H,H+.2,'oak2',bev=0);[B_(I4,x0,x1,y-.06,y+.06,H-.14,H,'smoked',bev=0) for y in np.linspace(y0+.6,y1-.6,4)]
    for a,b,c_,d in((x0-.2,x0,y0-.2,y1+.3),(x1,x1+.2,y0-.2,y1+.3),(x0-.2,x1+.2,y0-.2,y0)):B_(I4,a,b,c_,d,0,H,'oak2',bev=0)
    def drawers(M,w):
        n=round(w/.62)
        for i in range(n):
            for j in range(7):
                x=-w/2+w*(i+.5)/n;z=.22+.38*j;B_(M,x-.28,x+.28,-.05,0,z-.165,z+.165,'smoked',bev=0);L_(M@Tr(x,-.05,z)@Rx(90),[(.035,0),(.035,.02),(0,.03)],'brass',5);put(reg(new('card',[(x+a,-.054,z+b) for a,b in((-.1,.07),(.1,.07),(.1,.12),(-.1,.12))],[(0,1,2,3)]),'paperw',smooth=False),M)
    drawers(Tr((x0+x1)/2,y0+.05,0)@Rz(180),x1-x0-.2);drawers(Tr(x0+.05,(y0+y1)/2,0)@Rz(90),y1-y0-.3);drawers(Tr(x1-.05,(y0+y1)/2,0)@Rz(-90),y1-y0-.3)
    M=Tr(cx,Y0+.03,1.32)@Rx(-90);put(tube([(1.16*cos(t),1.16*sin(t),0) for t in np.linspace(0,2*pi,49)],.09,'brass',8),M)
    D=Tr(cx,Y0+.10,1.32);pe=(0,.40)  # shut, it stands in the round opening; y points into the hall
    with leaf('vault',(cx-1.20,Y0+.14,0),98):
        for r_,y,th in((1.0,-.06,.18),(1.12,.12,.20)):wallh(D@Tr(0,y,0),circ(r_,0,0,40),circ(.11,*pe,n=14),pe,'steelb',th=th,n=40)
        for y in(-.06,.32):put(tube([(pe[0]+.125*cos(t),y,pe[1]+.125*sin(t)) for t in np.linspace(0,2*pi,17)],.02,'brass',6),D)
        for y,q in((.32,-90),(-.06,90)):
            K_=D@Tr(0,y,-.20)@Rx(q);put(tube([(.36*cos(t),.36*sin(t),.15) for t in np.linspace(0,2*pi,29)],.030,'brass',6),K_);[put(tube([(0,0,.10),(.36*cos(t),.36*sin(t),.15)],.02,'brass',5),K_) for t in np.linspace(0,2*pi,6)[:-1]];L_(K_,[(.08,0),(.08,.12),(.04,.17),(0,.17)],'brass',10)
        for t in np.linspace(0,2*pi,13)[:-1]:put(tube([(.86*cos(t),-.04,.86*sin(t)),(1.05*cos(t),-.04,1.05*sin(t))],.045,'brass',7),D)
    c=Tr(cx-.1,-12.9,0);L_(c,spl([(.5,0),(.22,.10),(.12,.35),(.2,.65),(.9,.72)],3),'ebony',24);L_(c,[(0,.72),(1.05,.72),(1.10,.75),(1.05,.79),(0,.79)],'smoked',44);L_(c,[(.92,.794),(0,.794)],'leatherg',44)
    for x,y,a in((.45,.2,20),(-.35,.4,-35),(-.1,-.45,8),(.3,-.35,70)):B_(c@Tr(x,y,.796)@Rz(a),-.15,.15,-.21,.21,0,.004,'paperw',bev=0);L_(c@Tr(x,y,.80)@Rz(a)@Tr(.08,-.14,0),[(.035,0),(.03,.008),(0,.009)],'rosef',9)
    L_(c@Tr(0,0,.79),[(.12,0),(.10,.03),(.02,.05),(.018,.36),(0,.36)],'brass',14);L_(c@Tr(0,0,1.12),[(.20,0),(.17,.08),(.07,.15),(0,.16)],'teal2',22);light((cx-.1,-12.9,1.10),34,(1,.78,.46),.12);light((cx,-12.6,2.6),75,(1,.74,.44),.5)
    for a in(0,72,144,216,288):armch(c@Rz(a+15)@Tr(0,-1.55,0),'leatherg')
    folk(cx-1.5,-14.1,'p2');folk(cx+1.35,-13.8,'p7')
def prow():  # the iron balcony out over the Earth, with the great telescope
    B_(I4,-1.1,1.1,Y1,14.7,-.14,-.004,'smoked',bev=0);c=Tr(0,16.6,0);L_(c,[(2.95,-.14),(2.95,0),(0,0)],'smoked',44);L_(c,spl([(0,-2.6),(.4,-2.2),(1.2,-1.0),(2.95,-.16)],4),'hull',32)
    rail([(-1.1,Y1+.1,0),(-1.1,13.95,0)]);rail([(1.1,Y1+.1,0),(1.1,13.95,0)]);a=math.asin(1.1/2.9);rail([(2.9*sin(t),16.6-2.9*cos(t),0) for t in np.linspace(a,2*pi-a,30)])
    with roof():
        for k in range(8):t=2*pi*(k+.5)/8;tube([(2.95*cos(e)*cos(t),16.6+2.95*cos(e)*sin(t),1.0+3.1*sin(e)) for e in np.linspace(0,pi/2,15)],.04,'white2',8)
        for e in(.45,.9):tube([(2.95*cos(e)*cos(t),16.6+2.95*cos(e)*sin(t),1.0+3.1*sin(e)) for t in np.linspace(0,2*pi,41)],.03,'white2',5)
    for k in range(8):t=2*pi*(k+.5)/8;tube([(2.95*cos(t),16.6+2.95*sin(t),0),(2.95*cos(t),16.6+2.95*sin(t),1.0)],.04,'white2',6)
    M=Tr(.55,17.1,0);L_(M,spl([(.42,0),(.24,.08),(.11,.3),(.09,.9),(.16,1.15),(0,1.2)],3),'hull',18);T=M@Tr(0,0,1.42)@Rz(6)@Rx(-104);L_(T,[(0,-1.24),(.045,-1.24),(.058,-1.22),(.058,-1.06)],'scope',28)
    for r0,z0,z1 in((.09,-1.06,-.5),(.13,-.5,.2),(.18,.2,1.4)):L_(T,[(r0-.045,z0),(r0-.012,z0),(r0,z0+.012),(r0,z1)],'scope',28) # three drawn tubes, each with a turned edge
    L_(T,[(.18,1.38),(.21,1.38),(.22,1.39),(.22,1.59),(.21,1.60),(.19,1.60),(.185,1.45)],'scope',28);L_(T,[(.186,1.46),(0,1.47)],'ink',28)
    for r0,z in((.09,-.8),(.13,-.2),(.18,.75)):L_(T,[(r0,z-.03),(r0+.012,z-.03),(r0+.016,z-.026),(r0+.016,z+.026),(r0+.012,z+.03),(r0,z+.03)],'scopec',28)
    folk(-1.1,17.6,'p6');folk(-1.75,16.9,'p2')
def ring():  # the rest of the wheel; in the finished world only a painted backdrop
    M=Tr(0,-1,0)@Rx(4)@Tr(0,R0,0);R,w=R0,5.6;n=128;gap=rad(14.5);A=[a for a in(2*pi*i/n for i in range(n))];ok=lambda a:abs((a+pi/2+pi)%(2*pi)-pi)>gap
    put(lathe([(R-w*.95,-.45),(R-w*.8,-w*.75),(R,-w),(R+w*.8,-w*.75),(R+w*.95,-.45)],'hull',n=n*2),M);put(lathe([(R+w*.93,-w*.45),(R+w*.97,-w*.2)],'win',n=n*2),M);put(lathe([(R-w*.97,-w*.2),(R-w*.93,-w*.45)],'win',n=n*2),M)
    B=[a for a in np.linspace(-pi/2+gap,3*pi/2-gap,n)];reg(new('lawnr',[M@Vector((r*cos(a),r*sin(a),-.05)) for a in B for r in(R-w*.94,R+w*.94)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)]),'lawn')
    for a in B:put(tube([((R+w*cos(t))*cos(a),(R+w*cos(t))*sin(a),w*sin(t)) for t in np.linspace(0,pi,9)],w*.028,'white2',4),M)
    for t in np.linspace(0,pi,8):put(tube([((R+w*cos(t))*cos(a),(R+w*cos(t))*sin(a),w*sin(t)) for a in B],w*.022,'white2',4),M)
    for i in range(230):a=nz_.uniform(-pi/2+gap,3*pi/2-gap);q=R+nz_.uniform(-.55,.55)*w;h=w*nz_.uniform(.3,.62);o=lathe([(0,0),(.5,.25),(.55,.55),(.3,.85),(0,1)],['leaf','leaf3','cyp'][i%3],n=6);o.matrix_world=M@Tr(q*cos(a),q*sin(a),0)@Matrix.Scale(h,4)
    for i in range(8):
        a=2*pi*(i+.5)/8;c,s_=cos(a),sin(a)
        for d,z in((-.35,-.6),(.35,-.6),(0,-.1)):put(tube([(R*.05*c-d*w*s_,R*.05*s_+d*w*c,z*w),((R-w*.9)*c-d*w*s_,(R-w*.9)*s_+d*w*c,z*w)],w*.026,'iron',5),M)
        for k in range(16):t0,t1=(k/16*.88+.07)*R,((k+1)/16*.88+.07)*R;sg=(-1)**k*.35*w;put(tube([(t0*c-sg*s_,t0*s_+sg*c,-.6*w),(t1*c+sg*s_,t1*s_-sg*c,-.6*w)],w*.016,'iron',4),M)
    w=2.6;H=M@Tr(0,0,-4);put(lathe(spl([(0,-3.4*w),(.5*w,-2.6*w),(1.5*w,-1.2*w),(1.8*w,0),(1.6*w,1.0*w),(1.0*w,1.9*w),(.0,2.3*w)],4),'greent',n=36),H);put(lathe([(1.83*w,-.25*w),(1.86*w,0),(1.8*w,.3*w)],'win',n=36),H);put(tube([(0,0,2.2*w),(0,0,3.8*w)],.07*w,'brass',6),H)
DAYL=dict(sun=(-.55,-.10,.62),se=4.6,sc=(1,.93,.80))
V_=dict(hall=((-1.6,-5.6,1.95),(.35,4,2.35),90,-6,.35),gallery=((1.9,-7.0,5.05),(-.35,3,1.7),88,-8,.35),garden=(tuple(WP(-8.2,-.9,1.8)),tuple(WP(-14,1.5,1.5)),88,-9,.6),tub=(tuple(WP(-13.9,6.3,1.95)),tuple(WP(-13.2,12,.9)),92,-14,.35),bath=(tuple(WP(-20.9,-.5,1.75)),tuple(WP(-25,.6,1.35)),92,-8,1.0),dining=(tuple(WP(17.9,-1.3,1.85)),tuple(WP(12.2,1.6,1.0)),94,-9,.45),dinner=(tuple(WP(12.4,.1,1.95)),tuple(WP(14.0,6,1.0)),84,-12,.4),shell=(tuple(WP(22.2,-1.5,1.72)),tuple(WP(23.5,1.3,1.35)),100,-2,1.15),vault=((-2.2,-10.75,1.75),(-4.35,-14.5,1.1),96,-8,1.0),prow=((-1.35,13.9,1.85),(.75,20,1.15),88,-14,.35),outside=((-36,-60,37),(3,12,-1),58,-25,.45),plan=((0,0,60),(0,0,0),50,-10,.6))
EYE,AT,FV,EL,XP=V_[TA];SUNV,SUNE,SUNC=(-.70,-.42,.52) if TA=='outside' else DAYL['sun'],DAYL['se'],DAYL['sc']
for f,n in((hall,'hall'),(gallery,'gallery'),(west,'winter garden'),(tub,'bathing ball'),(bath,'hammam'),(dining,'dining'),(shell,'shell'),(vault,'vault'),(skins,'outer plates'),(prow,'prow')):
    with part(n):f()
if TA!='plan':
    with part('backdrop: rest of the wheel'):ring()
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();q={k:sum(len(p.vertices)-2 for o in v for p in o.evaluated_get(dg).data.polygons) for k,v in SIZES.items()};print(TA,'TRIANGLES',sum(q.values()),q)
if TA!='plan':exec(compile(_p[_i:].split('\n',2)[2],'periods.py','exec'));raise SystemExit
# ---------------------------------------------------------------- the plan: the roofs are off, seen straight from above
for o in ROOF:o.hide_render=True
su=bpy.data.lights.new('sun','SUN');su.energy=3.6;su.angle=.15;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=Vector((-.45,.35,.8)).to_track_quat('Z','Y').to_euler();w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.56,.66,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
S.render.engine='CYCLES';S.cycles.samples=int(os.environ.get('SPP',20));S.cycles.use_denoising=True;S.render.film_transparent=True;S.render.resolution_x,S.render.resolution_y=2400,1500;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.45
c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=60;c.clip_end=500;co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;co.location=(0,1.5,60);S.render.filepath='/tmp/bld/out/p_plan.png';S.render.image_settings.color_mode='RGBA';bpy.ops.render.render(write_still=True)
