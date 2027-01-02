# The airship world: one walkable ship, blocked out roughly to judge layout, size and mood. Nothing here is a finished model.
# VIEW=table,gallery,... [SPP=24] [SIZE=1280] [IT=1] python ship.py view      IT=1: above Italy, for Machiavelli
# Setup as in ../hotel-source/README.md plus its sky.py. Metres; +Y is the nose, +X starboard, z=0 the main deck.
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));os.environ['TAKE']='zep';__file__=os.path.join(HERE,'../hotel-source/airships.py')
_air=open(__file__).read();exec(compile(_air[:_air.index('def zep():')],'airships.py','exec'));exec(compile(_air[_air.index('def envelope('):_air.index('def x_zep')],'airships.py','exec'))
VIEWS=os.environ.get('VIEW','table').split(',');IT=bool(os.environ.get('IT'))
# ---- the kit again, but light: a headset never sees the eighth side of a thin rod or the third step of a rounded edge
def lean(p,tol):  # drop the points of a line that hardly change its shape
    p=[Vector(q) for q in p];keep={0,len(p)-1};todo=[(0,len(p)-1)]
    while todo:
        a,b=todo.pop();d=p[b]-p[a];best,at=tol,None
        for i in range(a+1,b):
            t=max(0,min(1,(p[i]-p[a]).dot(d)/d.length_squared)) if d.length_squared>1e-12 else 0;e=(p[i]-p[a]-d*t).length
            if e>best:best,at=e,i
        if at:keep.add(at);todo+=[(a,at),(at,b)]
    return [p[i] for i in sorted(keep)]
_tube,_lathe,_slab,_box,_arc,_pillow=tube,lathe,slab,box,arc,pillow
def tube(pts,r,mat,n=8):
    if callable(r):return _tube(pts,r,mat,min(n,6))
    k=3 if r<.021 else 4 if r<.05 else 5 if r<.09 else 6;return _tube(lean(pts,max(.0025,r*.3)),r*(1.12 if k==3 else 1.04),mat,min(n,k))
def lathe(prof,mat,at=(0,0,0),n=22,sx=1,sy=1,full=False):
    if full:return _lathe(prof,mat,at,n,sx,sy)
    R=max(q[0] for q in prof);k=6 if R<.045 else 8 if R<.085 else 10 if R<.2 else 13 if R<.33 else 16 if R<.6 else 20 if R<1.3 else 36;return _lathe([tuple(q)[:2] for q in lean([(*q,0) for q in prof],max(.0025,R*.014))],mat,at,min(n,k),sx,sy)
def slab(pts,z0,z1,mat,bev=.03,seg=3,hole=None):return _slab(pts,z0,z1,mat,bev if bev>=.012 else 0,1 if bev<.04 else 2,hole)
def box(x0,x1,y0,y1,z0,z1,m,bev=.02,seg=2):return _box(x0,x1,y0,y1,z0,z1,m,bev if bev>=.018 else 0,1 if bev<.045 else 2)
def pillow(s,t,mat,n=9):return _pillow(s,t,mat,5)
# ---- light materials: pale ash, cane, canvas, silk, bare aluminium
textured('ash','#ecc58c','t_oak.jpg',2.6,.5) if mat('ash',(.6,.5,.35),.5) is None else 0
mat('silk',(.86,.66,.40),.42,.05);mat('cream2',(.80,.76,.67),.8);mat('sail',(.84,.81,.74),.85,.05);mat('sea',(.035,.12,.17),.85);mat('rust',(.52,.13,.055),.8);mat('water3',(.06,.36,.36),.06,.25);mat('cream3',(.80,.76,.67),.7);mat('grille',(.30,.31,.32),.5);mat('tile',(.05,.22,.20),.25)
for n in('silverc','alu'):MATS[n].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.66,.67,.67,1)
def two_sided(n,out,glow,k):  # the hull's cloth: matt outside, sunlight soaking through inside
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(*out,1);b.inputs['Roughness'].default_value=.75;g=N.new('ShaderNodeNewGeometry');e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*glow,1);e.inputs[1].default_value=k;d2=N.new('ShaderNodeBsdfDiffuse');d2.inputs[0].default_value=(.74,.62,.44,1);ad=N.new('ShaderNodeAddShader');L.new(e.outputs[0],ad.inputs[0]);L.new(d2.outputs[0],ad.inputs[1]);x=N.new('ShaderNodeSeparateXYZ');mx=N.new('ShaderNodeMixShader');L.new(g.outputs['Backfacing'],mx.inputs[0]);L.new(b.outputs[0],mx.inputs[1]);L.new(ad.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs[0]);MATS[n]=m
two_sided('cloth',(.80,.77,.69),(1,.78,.50),.16)
GRP={};_g=[None,0]
def part(n):  # everything built from here on belongs to this part of the ship
    if _g[0]:GRP.setdefault(_g[0],[]).extend(OBJ[_g[1]:])
    _g[0],_g[1]=n,len(OBJ)
rot=lambda pts:pts[::-1]
def rail(pts,h=1.0,m='ash',post='alu',step=1.1,cords=2,r=.028):  # hand rail on thin posts with cords
    pts=[Vector(p) for p in pts];up=Vector((0,0,h));tube([p+up for p in pts],r,m,6)
    for k in range(cords):tube([p+up*(k+1)/(cords+1) for p in pts],.007,post,4)
    for a,b in zip(pts,pts[1:]):
        n=max(1,round((b-a).length/step))
        for i in range(n):p=a.lerp(b,i/n);tube([p,p+up],.013,post,4)
    tube([pts[-1],pts[-1]+up],.013,post,4)
def lamp(x,y,z,top,e=14,r=.10):globe(x,y,z,r,top=top);light((x,y,z-.2),e,(1,.80,.55),.2)
def sofa(M,w,m='sea'):  # cane frame, slim cushions
    B_(M,-w/2,w/2,-.36,.36,.30,.44,m,bev=.05,seg=2);B_(M,-w/2,w/2,-.42,-.28,.40,.82,m,bev=.05,seg=2);tube([M@Vector(p) for p in((-w/2-.05,.36,0),(-w/2-.05,.36,.60),(-w/2-.05,-.42,.86),(w/2+.05,-.42,.86),(w/2+.05,.36,.60),(w/2+.05,.36,0))],.022,'wicker',6);[tube([M@Vector((s*w/2,-.40,.4)),M@Vector((s*w/2,-.46,0))],.02,'wicker',5) for s in(-1,1)]
def scope(M):tube([M@Vector(p) for p in((0,0,0),(0,0,1.15))],.03,'alu',8);L_(M,[(0,0),(.22,0),(.20,.03),(.03,.06)],'alu',14);D=M@Tr(0,.05,1.28)@Rx(-108);L_(D,[(0,-.45),(.035,-.45),(.035,0),(.05,.02),(.05,.55),(.06,.55),(.06,.62),(0,.6)],'brass',14)
def basketry(M,r,h,m='wicker'):  # a woven round basket, open on top
    L_(M,[(0,0),(r*.92,0),(r,.05),(r*1.04,h),(r*.98,h),(r*.93,.06),(0,.06)],m,32);[put(tube([(q*cos(a),q*sin(a),z) for a in np.linspace(0,2*pi,33)],w,mm,5),M) for q,z,w,mm in((r*1.03,h,.05,'leather'),(r*1.02,h*.5,.022,m),(r*1.0,.06,.04,m))]
def openbasket(M,r,h,gap,m='wicker'):  # the same basket with a way in towards -x, gap metres wide, a post on each side of it
    g=math.asin(gap/2/r);A=np.linspace(-pi+g,pi-g,37);P=[(r*.93,.0),(r,.05),(r*1.04,h),(r*.98,h),(r*.93,.06)];n=len(P);V=[(q*cos(a),q*sin(a),z) for a in A for q,z in P]
    F=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(A)-1) for j in range(n)]+[tuple(range(n))[::-1],tuple((len(A)-1)*n+j for j in range(n))];put(reg(new('wall',V,F),m),M)
    L_(M,[(0,0),(r*.95,0),(r*.95,.06),(0,.06)],m,32);[put(tube([(q*cos(a),q*sin(a),z) for a in A],w,mm,5),M) for q,z,w,mm in((r*1.03,h,.05,'leather'),(r*1.02,h*.5,.022,m))]
    [put(tube([(r*1.0*cos(a),r*1.0*sin(a),0),(r*1.03*cos(a),r*1.03*sin(a),h+.03)],.045,'leather',6),M) for a in(A[0],A[-1])]
# ================================================================ sizes
W,YB,YF=6.5,-6.5,6.6;LW,LY0=4.75,-17.;VW,VY0=3.7,-22.;ZG=3.1;HZ_,HR,HL,HY=12.2,8.8,120.,-38.   # hull: axis height, radius, length, middle
BKT=Vector((10.6,8.3,-.3));CAR=Vector((-10.5,-19.4,0));TOP=HZ_+HR+.22
half=lambda a,b,y,n=19:[(-a*cos(t),y+b*sin(t)) for t in np.linspace(0,pi,n)]
# ================================================================ the hull
part('hull')
hp=[(0,-.5),(.16,-.495),(.42,-.46),(.72,-.38),(.93,-.26),(1,-.10),(1,.08),(.93,.22),(.72,.35),(.40,.45),(.12,.495),(0,.5)]
hs=spl([(r*HR,z*HL) for r,z in hp],6);HM=Tr(0,HY,HZ_)@Rx(90);hull=put(lathe(hs,'cloth',n=48,full=True),HM);hr=lambda y:float(np.interp(HY-y,[q[1] for q in hs],[q[0] for q in hs]))
bm=bmesh.new();bm.from_mesh(hull.data);H2=HM
dead=[]
for f in bm.faces:
    c=H2@f.calc_center_median()
    if c.z<6.6 and YB-.1<c.y<YF and abs(c.x)<W*sqrt_(1-(max(0,c.y-.4)/(YF-.3))**2):dead.append(f)          # the war room pushes up into it
    if c.z<5.0 and abs(c.x)<2.8 and -21.6<c.y<YB:dead.append(f) if f not in dead else 0  # the walkway
    if -28.2<c.y<-21.6 and c.z<6.5 and -3.05<c.x<5.9:dead.append(f)           # the bath's long window
bmesh.ops.delete(bm,geom=list(set(dead)),context='FACES');bm.to_mesh(hull.data);bm.free()
for i in range(22):a=2*pi*(i+.5)/22;(HM@Vector((cos(a),sin(a)*-1,0))).z>HZ_-.80 and tube([HM@Vector(((r+.02)*cos(a),(r+.02)*sin(a)*-1,z)) for r,z in hs[4:-4:3]],.035,'silverc',3)
for y in np.arange(12,-88,-7.0):
    if YB-1<y<YF+1:continue
    r=hr(y)+.02;tube([(r*sin(t),y,HZ_-r*cos(t)) for t in np.linspace(.62,2*pi-.62,33)],.05,'silverc',3)
fins(0,0,0,'cream3','silverc') if 0 else None
for i in range(4):  # tail fins
    M=Tr(0,-84.5,HZ_)@Ry(90*i)@Tr(0,0,3.0);s=7.6;V=[(-.12,s*.9,0),(-.12,-s*.7,0),(-.12,-s*1.0,s*.55),(-.12,-s*.85,s*1.1),(-.12,-s*.2,s*1.15)];V=V+[(-x,y,z) for x,y,z in V];put(reg(new('fin',V,[(4,3,2,1,0),(5,6,7,8,9)]+[(k,(k+1)%5,5+(k+1)%5,5+k) for k in range(5)]),'cream3',smooth=False),M)
PROPS=[]
def spin(M,r):k=len(OBJ);prop(M,r);PROPS.append((M,OBJ[k:]))  # a propeller, kept apart so that it can turn
MOVE={}
def moving(n,M,f):k=len(OBJ);f(M);MOVE[n]=(M,OBJ[k:])  # a door: built shut, turned by the page round the place M
def pod(x,y,z):  # an engine car out on struts
    p=spl([(0,-2.9),(.5,-2.7),(.95,-1.9),(1.12,-.8),(1.12,.7),(.9,1.7),(.5,2.35),(0,2.6)],5);M=Tr(x,y,z)@Rx(90);put(lathe(p,'alu',n=26),M);[put(tube([(1.13*cos(a),1.13*sin(a),q) for a in np.linspace(0,2*pi,25)],.03,'silverc',4),M) for q in(-.8,.7)];s=1 if x>0 else -1;spin(Tr(x,y-2.95,z)@Rx(90),2.1)
    for i in range(3):B_(Tr(x+s*1.06,y-.55+.55*i,z+.22),-.03,.03,-.17,.17,-.13,.13,'ink',bev=.02)
    r=hr(y)
    for dy in(-1.1,1.1):
        for a in(-.75,-.28):e=Vector((s*r*cos(a),y+dy*1.5,HZ_+r*sin(a)));tube([(x-s*.5,y+dy,z+.6),e],.07,'silverc',6)
        tube([(x-s*.4,y+dy,z-.5),(s*r*cos(-1.05),y+dy*1.5,HZ_+r*sin(-1.05))],.05,'silverc',5)
for s in(-1,1):pod(s*11.6,-43,5.2);pod(s*8.6,-64,5.6)
# ================================================================ the war room, in the nose
part('lower')
FLATB=bool(os.environ.get('FLATBOW'));front=half(W,YF-.4,.4);step1=half(4.55,4.2,.4);dais=half(4.15,3.8,.4)
slab(rot([(-W,-1.2)]+front+[(W,-1.2)]),-.74,-.60,'ash',0);FLATB or slab(rot(step1),-.6,-.3,'ash',.01,1);FWD=2.6;_side=[p for p in front if p[0]<0 and .4<p[1]<FWD]+[(-W*sqrt_(1-((FWD-.4)/(YF-.4))**2),FWD)];_fore=[p for p in (front if FLATB else dais) if p[1]>FWD]  # the main deck reaches FWD at both sides, so there is a broad flat place at the foot of the stair
slab(rot([(-W,YB),(-W,.4)]+_side+_fore+[(-x,y) for x,y in _side[::-1]]+[(W,.4),(W,YB)]),-.62,0,'ash',.0)
[slab(rot([(-5.6,FWD),(-5.6,FWD+d),(-3.6,FWD+d),(-3.6,FWD)]) if s<0 else rot([(3.6,FWD),(3.6,FWD+d),(5.6,FWD+d),(5.6,FWD)]),-.6,z,'ash',0) for s in(() if FLATB else(-1,1)) for d,z in((.4,-.2),(.8,-.4))]
slab(sq(3.15,2.95,5,64),.004,.018,'sea',0);slab(sq(2.95,2.75,5,64),.004,.022,'canvas',0)
wp=[(-W,YB),(-W,-4.9),(-W,-3.3),(-W,-1.7)]+half(W,YF-.4,.0+.4,17)+[(W,-1.7),(W,-3.3),(W,-4.9),(W,YB)]
def out(p,d):q=Vector((p[0]/W,max(0,p[1]-.4)/(YF-.4)));q=q.normalized();return p[0]+q.x*d,p[1]+q.y*d
lv=[(.10,-.74),(.62,.1),(.95,1.5),(.95,2.9),(.62,4.4),(.1,5.75)]
def wall(p,z0=None):return [Vector((*out(p,d),z)) for d,z in [(a,b-8) for a,b in spl([(a,b+8) for a,b in lv],3)]]
for i,p in enumerate(wp):tube(wall(p),.034,'alu',6)
DOOR=(4.95,4.45)      # the way out to the basket
for d,z in lv:
    q=[Vector((*out(p,d),z)) for p in wp]
    if not -.5<z<2:tube(q,.028,'alu',5);continue
    k=min(range(len(wp)-1),key=lambda i:((Vector(wp[i])+Vector(wp[i+1]))/2-Vector(DOOR)).length);tube(q[:k+1],.028,'alu',5);tube(q[k+1:],.028,'alu',5)  # no bar across the way out to the basket
rail([(*out(p,-.28),-.6) for p in wp[4:-4] if not(p[0]>0 and 3.2<p[1]<5.4)],1.0) if 0 else None
fr=[(*out(p,-.12),-.6 if p[1]>FWD+.05 and not FLATB else 0) for p in half(W,YF-.4,.4,61)];_run=[]
for p in fr+[None]:  # the rail in pieces: along the raised sides, round the bow, and open at the way out to the basket
    if p is None or p[0]>0 and math.hypot(p[0]-4.95,p[1]-4.45)<.75 or _run and _run[-1][2]!=p[2]:
        if len(_run)>1:rail(_run[::2]+([_run[-1]] if len(_run)%2==0 else []),1.0,step=1.0)
        _run=[]
    if p and not(p[0]>0 and math.hypot(p[0]-4.95,p[1]-4.45)<.75):_run.append(p)
for s in(-1,1):rail([(s*(W-.1),y,0) for y in((YB+.1,-3.9) if s<0 else (YB+.1,.4))],1.0)
# the table: a thin top on aluminium trusses
def wartable():
    ps_(.88);slab(sq(BW/2+.42,BD/2+.42,7,72),.815,.885,'smoked',.025,2,hole=sq(BW/2-.008,BD/2-.008,30,72));slab(sq(BW/2+.03,BD/2+.03,30,40),.80,.85,'alu',0);slab(sq(BW/2+.012,BD/2+.012,30,72),.88,.889,'brass',0,hole=sq(BW/2-.004,BD/2-.004,30,72));board([(-BW/2,-BD/2,.880),(BW/2,-BD/2,.880),(BW/2,BD/2,.880),(-BW/2,BD/2,.880)])
    for s in(-1,1):
        lattice((s*1.35,-1.5,.78),(s*1.35,1.5,.78),(0,0,-.16),k=14,r=.02)
        for t in(-1,1):[tube([(s*1.35,t*1.2,.62),(s*1.35+d,t*1.2+t*.25,0)],.022,'alu',6) for d in(-.28,.28)]
    for x,y,a in((-1.0,-1.80,0),(1.0,-1.80,0),(-1.94,.35,-90),(1.94,-.55,90),(1.94,.75,90),(-.85,1.80,180),(.85,1.80,180)):
        chairb(At(x,y,0,a)@Tr(0,-.52,0),'wicker','wicker');G=At(x,y,.885,a)@Tr(.2,.05,0);L_(G,[(0,0),(.032,.002),(.004,.008),(.004,.07),(.03,.10),(.034,.15),(.030,.15),(.026,.11),(0,.105)],'china',10)
if IT:ps_=ps_it
if VIEWS[0]=='bake':ps_=lambda z:None  # the page lays the real board and its pieces
wartable()
for x,y in((-1.9,-.9),(1.9,-.9),(0,2.0)):lamp(x,y,2.75,5.9,16)
bx=(5.45,1.6);[scope(At(x,y,-.6,a)) for x,y,a in((-3.6,4.3,38),(.0,5.95,0))]
armch(5.55,1.5,80)
# engine telegraph and wheel at the bow, and the bell that calls everyone back to the table
Q_=At(1.25,5.55,-.6,-8);L_(Q_,[(0,0),(.17,0),(.15,.04),(.05,.08),(.045,.92),(.10,.95),(.10,1.0),(0,1.0)],'brass',18);put(L_(Tr(0,0,0),[(0,-.07),(.19,-.07),(.20,-.05),(.20,.05),(.19,.07),(0,.07)],'brass',24),Q_@Tr(0,0,1.17)@Rx(90));put(L_(Tr(0,0,0),[(.165,.074),(0,.074)],'dial',24),Q_@Tr(0,0,1.17)@Rx(90));tube([Q_@Vector((0,-.1,1.17)),Q_@Vector((.12,-.1,1.42))],.016,'smoked',6)
L_(Tr(-2.55,-3.75,2.35),[(0,.24),(.05,.24),(.09,.19),(.11,.08),(.17,0),(.15,0),(.09,.08),(0,.2)],'brass',22);tube([(-2.55,-3.75,2.6),(-2.55,-3.75,3.0)],.015,'brass',5);tube([(-2.55,-3.75,2.35),(-2.55,-3.75,1.75)],.012,'rust',5)
# the stair up to the gallery, along the port side
N,SY0,SRUN,SX=17,1.3,5.4,-W+1.42  # steps, where it begins, how far it runs, its inner side: 30 degrees, 1.3 m wide
for i in range(N):y=SY0-SRUN*i/N;z=ZG*(i+1)/N-(.012 if i==N-1 else 0);B_(I4,-W+.12,SX,y-.33,y,z-.045,z,'ash',bev=0)
for s in(-W+.10,SX+.02):tube([(s,SY0+.05,.02),(s,SY0-SRUN+.15,ZG-.08)],.035,'alu',6)
rail([(SX+.02,SY0,.12),(SX+.02,SY0-SRUN+.2,ZG)],1.0,step=.9,cords=2)
# ---------------- the gallery above the back of the room
part('upper')
gp=[(-W,-3.95),(-4.6,-3.95)]+[(-4.6+4.6*(1-cos(t)),-3.95+.55*sin(t)) for t in np.linspace(.15,pi-.15,13)]+[(4.6,-3.95),(W,-3.95)]
slab(rot([(-W,YB)]+gp+[(W,YB)]),ZG-.14,ZG,'ash',0);rail([(SX+.02,-4.0,ZG)]+[(x,y+(-.06),ZG) for x,y in gp[1:-1]]+[(W-.1,-4.0,ZG)],1.0,step=1.0)
lattice((-W,-4.15,ZG-.16),(W,-4.15,ZG-.16),(0,0,-.24),k=30,r=.02)
[tube([(x,-4.15,0),(x,-4.15,ZG-.14)],.04,'alu',8) for x in(-2.9,2.9)]
# back wall of the gallery, with the way into the hull on the port side, and the big silk map
def panel(x0,x1,y,z0,z1,m='sail',dx=.9):  # canvas laced to a light frame
    B_(I4,x0,x1,y-.02,y+.02,z0,z1,m,bev=0);[tube([(x,y+.05,z0),(x,y+.05,z1)],.02,'alu',5) for x in np.linspace(x0,x1,max(2,round((x1-x0)/dx)+1))];[tube([(x0,y+.05,z),(x1,y+.05,z)],.02,'alu',5) for z in(z0+.02,z1-.02)]
panel(-W,-2.3,YB,ZG,6.4);panel(-.85,W,YB,ZG,6.4,dx=1.47);panel(-2.3,-.85,YB,5.35,6.4,dx=1.45)
BIG=2.75;mw=BIG*BW/BD;board([(-mw/2+.9,YB+.12,3.42),(mw/2+.9,YB+.12,3.42),(mw/2+.9,YB+.12,3.42+BIG),(-mw/2+.9,YB+.12,3.42+BIG)],'bigmap')
for z in(3.40,3.44+BIG):tube([(-mw/2+.75,YB+.12,z),(mw/2+1.05,YB+.12,z)],.035,'brass',8)
sofa(At(4.7,-5.95,ZG,0),1.9,'rust');sofa(At(-3.75,-5.95,ZG,0),1.7,'sea');light((0,-5.0,5.4),24,(1,.86,.66),.4)
# speaking tubes: one end here, the other in the engine car
tube([(5.9,-4.35,ZG),(5.9,-4.35,ZG+1.25),(5.9,-4.25,ZG+1.38),(5.9,-4.1,ZG+1.42)],.03,'brass',8);put(L_(I4,[(.03,0),(.05,.05),(.10,.10),(.085,.10),(.03,.03)],'brass',16),Tr(5.9,-4.12,ZG+1.42)@Rx(-90))
part('hull')  # the cloth that joins the room to the hull above it
q=[(-W,y) for y in np.linspace(YB,-.2,8)]+half(W,YF-.4,.4,41)+[(W,y) for y in np.linspace(-.2,YB,8)];hz=lambda x,y:HZ_-sqrt_(hr(y)**2-x*x);V=[]
for p in q:a=out(p,.1);b=(a[0]*.80,.4+(a[1]-.4)*.86 if a[1]>.4 else a[1]);V+=[(*a,5.72),(*b,max(5.95,hz(*b)+.3))]
reg(new('join',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(q)-1)]),'cream3')
part('ceil')
nx,ny=26,54;V=[];F=[]  # the ceiling: silk sagging between light ribs
def czz(x,y):e=max(0,1-(x/7.2)**2);return 5.75+.75*e*(1-.6*max(0,(y-1)/6)**2)
for j in range(ny+1):
    y=YB+(YF+.1-YB)*j/ny;lim=W+.1 if y<.4 else (W+.1)*sqrt_(1-((y-.4)/(YF-.3))**2)+.0
    for i in range(nx+1):x=lim*(2*i/nx-1);V.append((x,y,czz(x,y)-.16*abs(sin(pi*(y-YB)/1.635))))
for j in range(ny):
    for i in range(nx):a=j*(nx+1)+i;F.append((a,a+nx+1,a+nx+2,a+1))
reg(new('ceiling',V,F),'sail')
for y in np.arange(YB,YF,1.635):
    lim=W if y<.4 else W*sqrt_(1-((y-.4)/(YF-.4))**2);pts=[Vector((x,y,czz(x,y)-.02)) for x in np.linspace(-lim,lim,13)];tube(pts,.025,'alu',5);p2=[p-Vector((0,0,.26*(1-(abs(p.x)/(lim+.01))**4))) for p in pts];tube(p2,.02,'alu',5);[tube([a,b],.012,'alu',4) for a,b in zip(pts[::1],p2[1:])];[tube([a,b],.012,'alu',4) for a,b in zip(p2,pts[1:])]
# ================================================================ the lounge, with the floor open in the middle
part('lower')
WC,WR=(0.,-11.8),1.0
o=slab([(LW*max(-1,min(1,1.42*cos(t))),-11.75+5.25*max(-1,min(1,1.42*sin(t)))) for t in [2*pi*(i+.5)/80 for i in range(80)]],-.14,0,'ash',0,hole=[(WR*cos(2*pi*(i+.5)/80),WC[1]+WR*sin(2*pi*(i+.5)/80)) for i in range(80)])
wm=Tr(*WC,0);L_(wm,[(WR+.16,0),(WR+.16,.40),(WR+.13,.46),(WR+.03,.46),(WR-.01,.40),(WR-.01,-.16)],'wicker',44)
put(tube([((WR+.07)*cos(a),(WR+.07)*sin(a),.80) for a in np.linspace(0,2*pi,49)],.028,'ash',6),wm);[put(tube([((WR+.07)*cos(a),(WR+.07)*sin(a),.44),((WR+.07)*cos(a),(WR+.07)*sin(a),.80)],.012,'alu',4),wm) for a in np.linspace(0,2*pi,15)[:-1]]
for s in(-1,1):  # the net under the opening
    [tube([(x,WC[1]-s*0-sqrt_(WR*WR-x*x),-.10),(x,WC[1]+sqrt_(WR*WR-x*x),-.10)],.006,'canvas',3) for x in np.arange(-.84,.9,.21)] if s>0 else [tube([(-sqrt_(WR*WR-q*q),WC[1]+q,-.10),(sqrt_(WR*WR-q*q),WC[1]+q,-.10)],.006,'canvas',3) for q in np.arange(-.84,.9,.21)]
for c in(-90,90):  # two curved sofas round it, open fore and aft
    k=dict(cap=True);a0,a1=rad(c-50),rad(c+50);[put(o,Tr(*WC,0)) for o in(arc(2.39,3.03,a0,a1,.14,.30,'wicker',.02),arc(2.36,2.98,a0,a1,.30,.45,'sea',.06,seg=3),arc(2.96,3.20,a0,a1,.30,.86,'sea',.07,seg=3))]
for i,(a,m) in enumerate(((-120,'rust'),(-62,'canvas'),(66,'rust'),(112,'canvas'))):p=P(2.90,rad(a));put(pillow(.20,.075,m),Tr(p[0],WC[1]+p[1],.68)@Rz(-a)@Rx(12))
for s in(-1,1):  # slanted windows both sides, with a rail to lean on
    B_(I4,min(s*LW,s*(LW+.03)),max(s*LW,s*(LW+.03)),LY0,YB,-.14,.50,'sail',bev=0);B_(I4,min(s*LW,s*(LW+.75)),max(s*LW,s*(LW+.75)),LY0,YB,2.86,2.95,'sail',bev=0);reg(new('sill',[(s*LW,LY0,.5),(s*LW,YB,.5),(s*(LW+.25),YB,.55),(s*(LW+.25),LY0,.55)],[(0,1,2,3)]),'ash',smooth=False)
    for y in np.linspace(LY0,YB,8):tube([(s*(LW+.25),y,.55),(s*(LW+.75),y,2.9)],.028,'alu',6);tube([(s*LW,y,0),(s*LW,y,.5)],.02,'alu',4)
    for t in(0,.5,1):tube([(s*(LW+.25+.5*t),y,.55+2.35*t) for y in(LY0,YB)],.026,'alu',5)
    tube([(s*(LW-.10),y,1.02) for y in(LY0+.3,YB-.3)],.03,'ash',6);[tube([(s*(LW-.10),y,1.02),(s*(LW+.02),y,.62),(s*LW,y,.5)],.014,'alu',4) for y in np.linspace(LY0+.3,YB-.3,8)]
    reg(new('fair',[(s*(LW+.75),LY0,2.93),(s*(LW+.75),YB,2.93),(s*(LW-.6),YB,5.4),(s*(LW-.6),LY0,4.75)],[(0,1,2,3)]),'cream3',smooth=False);[tube([(s*(LW+.76),y,2.93),(s*(LW-.59),y,4.75+.65*(y-LY0)/(YB-LY0))],.02,'silverc',4) for y in np.linspace(LY0,YB,6)]
part('lceil')
B_(I4,-LW-.7,LW+.7,LY0,YB,2.88,2.93,'sail',bev=0);[lattice((-LW,y,2.86),(LW,y,2.86),(0,0,-.15),k=20,r=.014) for y in np.linspace(LY0+.6,YB-.6,6)]
[reg(new('fair',[(s*(LW+.75),LY0,2.93),(s*2.45,LY0,2.93),(s*3.3,LY0,4.8),(s*(LW-.6),LY0,4.8)],[(0,1,2,3)]),'cream3',smooth=False) for s in(-1,1)];reg(new('fair',[(-VW,VY0-.3,2.95),(VW,VY0-.3,2.95),(VW,LY0,2.93),(-VW,LY0,2.93)],[(0,1,2,3)]),'sail',smooth=False)
part('lower')
for x,y in((-3.4,-8.5),(3.4,-8.5),(-3.4,-15.2),(3.4,-15.2)):lamp(x,y,2.35,2.85,12,.09)
# aft wall of the lounge with a wide way out, and the wall under the gallery with two openings
for x0,x1 in((-LW,-1.6),(1.6,LW)):panel(x0,x1,LY0,0,2.88,dx=1.05)
[panel(s*2.9 if s>0 else -W,W if s>0 else -2.9,YB,0,2.96,dx=.9) for s in(-1,1)]
# the walls under the gallery and at the lounge: ash boards to waist height, charts, instruments and a rack of rolled maps
def chart(x,z,w,h,y,f=1,k=0):  # a framed chart on a wall that faces fore (f=1) or aft, in front of the wall's thin posts
    y+=f*.05
    c=new('chart',[(x-f*-w/2,y+f*.045,z-h/2),(x-f*w/2,y+f*.045,z-h/2),(x-f*w/2,y+f*.045,z+h/2),(x-f*-w/2,y+f*.045,z+h/2)],[(0,1,2,3)]);reg(c,'chart%d'%k,smooth=False)
    for a,b in(((-w/2-.03,-h/2-.03),(w/2+.03,-h/2+.012)),((-w/2-.03,h/2-.012),(w/2+.03,h/2+.03)),((-w/2-.03,-h/2),(-w/2+.012,h/2)),((w/2-.012,-h/2),(w/2+.03,h/2))):B_(I4,x+a[0],x+b[0],min(y+f*.02,y+f*.075),max(y+f*.02,y+f*.075),z+a[1],z+b[1],'smoked',bev=0)
for k in(0,1,2):mat('chart%d'%k,(.62,.55,.42),.8)
def dado(x0,x1,y,f=1,h=.94):
    n=max(1,round((x1-x0)/.19));d=(x1-x0)/n;[B_(I4,x0+i*d+.004,x0+(i+1)*d-.004,min(y+f*.02,y+f*.045),max(y+f*.02,y+f*.045),.06,h,'ash',bev=0) for i in range(n)];B_(I4,x0,x1,min(y,y+f*.09),max(y,y+f*.09),h,h+.035,'ash',bev=0);B_(I4,x0,x1,min(y,y+f*.06),max(y,y+f*.06),0,.07,'smoked',bev=0)
dado(-5.3,-2.95,YB,1);dado(2.95,W-.05,YB,1);dado(-W+.05,-2.95,YB,-1) if 0 else None;dado(-LW+.05,-2.95,YB,-1);dado(2.95,LW-.05,YB,-1);dado(-LW+.05,-1.62,LY0,1);dado(1.62,LW-.05,LY0,1)
chart(-4.1,1.72,1.45,.98,YB,1,0);chart(4.05,1.72,1.45,.98,YB,1,1);chart(-3.85,1.72,1.2,.82,YB,-1,1);chart(3.2,1.78,1.15,.80,LY0,1,2)
[gauge(Tr(5.35+x,YB+.05,1.55+z)@Rx(-90),r) for x,z,r in((-.05,.30,.17),(.36,.05,.13),(-.02,-.13,.12),(.72,.34,.12),(.74,-.02,.10))]
B_(I4,3.1,4.9,YB+.09,YB+.50,0,.90,'smoked',bev=.015);B_(I4,3.05,4.95,YB+.05,YB+.54,.90,.935,'ash',bev=.01);[B_(I4,3.16+.44*i,3.54+.44*i,YB+.50,YB+.515,.10+.39*j,.44+.39*j,'ash',bev=.006) for i in range(4) for j in(0,1)];[L_(Tr(3.35+.44*i,YB+.515,.27+.39*j)@Rx(-90),[(0,0),(.016,0),(.02,.012),(.012,.022),(0,.024)],'brass',10) for i in range(4) for j in(0,1)]
[tube([(3.3+.12*i,YB+.30+.05*(i%3),.965+.045*(i%2)),(4.1+.10*i,YB+.24+.04*(i%2),.965+.045*(i%2))],.024,'canvas',8) for i in range(4)];globe(4.72,YB+.28,1.12,.085);L_(Tr(4.72,YB+.28,.935),[(0,0),(.08,0),(.03,.03),(.025,.11),(0,.11)],'brass',14)
[L_(Tr(-4.7+.17*i,YB+.26,.03),[(0,0),(.075,0),(.075,.60),(.068,.60),(.068,.05),(0,.05)],'leather',14) for i in range(4)];[tube([(-4.7+.17*i+.02*(-1)**j,YB+.26+.02*(-1)**i,.10),(-4.7+.17*i+.05*(-1)**j,YB+.24+.03*(-1)**i,.98+.11*((i+j)%3))],.022,'canvas',7) for i in range(4) for j in(0,1)]
# the aluminium piano
def piano(M):
    top=[(-.72,-.35),(.72,-.35),(.74,.35),(.66,.80),(.40,1.05),(.12,1.12),(-.10,1.25),(-.25,1.55),(-.50,1.68),(-.72,1.5)]
    put(slab(top,.62,.90,'alu',.02,2),M);B_(M,-.70,.70,-.62,-.33,.62,.70,'alu',bev=.01);B_(M,-.62,.62,-.60,-.42,.70,.722,'china',bev=0);[B_(M,-.60+.0345*i*1.0,-.585+.0345*i,-.52,-.42,.722,.735,'ink',bev=0) for i in range(35) if i%7 not in(2,6)]
    for x,y in((-.6,-.3),(.6,-.3),(-.4,1.35)):lathe([(.02,0),(.028,.05),(.045,.6),(0,.62)],'alu',n=8).matrix_world=M@Tr(x,y,0)
    lid=slab([(x+.72,y) for x,y in top],0,.025,'alu',.005,1);put(lid,M@Tr(-.72,0,.905)@Ry(-38));tube([M@Vector((.55,.3,.9)),M@Vector((.42,.3,1.72))],.012,'brass',5);L_(M@Tr(0,-1.0,0),[(0,0),(.17,0),(.03,.05),(.03,.40),(.19,.42),(.19,.50),(0,.51)],'wicker',18)
piano(At(3.45,-8.1,0,128))
# the bar
M=At(-3.55,-15.8,0,0);put(slab([(-1.05,-1.1),(-.62,-1.1),(-.62,.62),(1.25,.62),(1.25,1.05),(-.70,1.05),(-1.05,.72)][::1],1.02,1.07,'smoked',.01,1),M);[B_(M,*q,.06,1.02,'wicker',bev=0) for q in((-.95,-.72,-1.0,.75),(-.75,1.15,.72,.95))]
for i in range(9):L_(M@Tr(-.85+(i%5)*.13 if i<5 else -.83,.86 if i<5 else -.9+.22*i-1.1,1.07),[(0,0),(.032,0),(.035,.18),(.012,.24),(.012,.30),(0,.30)],['greent','brass','rust'][i%3],8)
[L_(M@Tr(x,1.45,0),[(0,0),(.17,0),(.02,.04),(.02,.72),(.17,.74),(.17,.78),(0,.79)],'wicker',16) for x in(-.3,.5)]
sofa(At(3.1,-16.35,0,0),2.1,'rust');armch(-4.0,-7.5,-120);armch(-4.0,-8.8,-60);palm(4.1,-15.0,1.1,9,.9,2);basketry(Tr(4.1,-15.0,0),.26,.36)
# ================================================================ the open deck behind it
B_(I4,-VW,VW,VY0,LY0,-.14,0,'ash',bev=0)
for s in(-1,1):
    seg=[(s*VW,LY0-.05,0),(s*VW,-18.75,0),] ;rail(seg,1.05);rail([(s*VW,-20.05,0),(s*VW,VY0,0)],1.05);[tube([(s*VW,y,0),(s*VW,y,3.6)],.035,'alu',6) for y in(LY0-.05,-18.75,-20.05,VY0)]
rail([(3.7,-18.75,0),(3.7,-20.05,0)],1.05);rail([(-VW,VY0,0),(VW,VY0,0)],1.05)
for a,x in((-28,2.0),(-10,3.0)):  # canvas deck chairs
    M=At(x-.4,-20.6,0,180+a);[put(tube([(s*.3,-.62,1.0),(s*.3,-.12,.36),(s*.3,.75,.30),(s*.3,1.0,.12)],.018,'ash',5),M) for s in(-1,1)];put(reg(new('cv',[(sx*.28,y,z) for y,z in((-.6,.98),(-.12,.38),(.35,.30),(.75,.34)) for sx in(-1,1)],[(0,1,3,2),(2,3,5,4),(4,5,7,6)]),'plaid' if x>2.5 else 'sea'),M);[put(tube([(s*.3,-.35,0),(s*.3,.05,.62),(s*.3,.45,.6)],.015,'ash',5),M) for s in(-1,1)]
for i in range(6):x=-3.0+1.2*i;basketry(Tr(x,VY0+.35,0),.24,.30);leafy(x,VY0+.35,.3,9,.52,.08,.2,70+i,['leaf','leaf3','leaf2'][i%3])
# the ballast lever: pull it and water falls past the windows; and the signal lamp
M=At(1.7,LY0-.35,0,0);[tube([M@Vector((x,0,0)),M@Vector((x,0,1.0)),M@Vector((x+.05,-.18,1.28))],.022,m,6) for x,m in((0,'rust'),(.22,'sea'),(.44,'brass'))];B_(M,-.12,.56,-.10,.10,0,.10,'alu',bev=.01)
M=At(3.35,-21.6,1.12,-140);put(L_(I4,[(0,-.18),(.13,-.16),(.17,.05),(.19,.12),(.165,.12),(.15,.05)],'brass',20),M@Rx(-80));put(L_(I4,[(.15,.06),(0,.06)],'gas',16),M@Rx(-80))
# ---------------- the engine car, out on its own
def walk_(a,b,w=.95):  # an open gangway
    a,b=Vector(a),Vector(b);d=(b-a).normalized();s=Vector((-d.y,d.x,0));n=int((b-a).length/.22);[B_(Matrix.Translation(a.lerp(b,(i+.5)/n))@Rz(math.degrees(math.atan2(d.y,d.x))),-.095,.095,-w/2,w/2,-.04,0,'ash',bev=0) for i in range(n)]
    for q in(-1,1):e=s*q*w/2;tube([a+e+Vector((0,0,-.06)),b+e+Vector((0,0,-.06))],.03,'alu',5);rail([a+e,b+e],1.05,step=.9);lattice(a+e+Vector((0,0,-.06)),b+e+Vector((0,0,-.06)),(0,0,-.25),k=max(4,n//2),r=.013)
walk_((-VW,-19.4,0),(CAR.x+2.02,-19.4,0),1.3)
CZ,CR=1.5,1.9;cq=[(y,min(r,CR)) for r,y in spl([(0,4.05),(.55,3.95),(1.15,3.55),(1.66,2.9),(1.88,2.0),(CR,1.0),(CR,-3.0),(1.62,-4.0),(1.1,-4.7),(.45,-5.1),(0,-5.15)],4)]
crad=lambda y:max(0,float(np.interp(-y,[-q[0] for q in cq],[q[1] for q in cq])));cang=lambda z:math.degrees(math.acos((z-CZ)/CR))
WZ=(.98,2.30);OPEN=[(cang(2.16),cang(.05),-.5,.5),(cang(WZ[1]),cang(WZ[0]),.95,2.35),(360-cang(WZ[0]),360-cang(WZ[1]),-1.75,2.35)]  # the door, a window beside it, the long window over the war: from angle, to angle, from y, to y
def shell(d,m,y0,y1,a0=0,a1=360):  # the car's skin, or its lining, with the openings cut clean
    Y=sorted({round(v,3) for v in list(np.linspace(y0,y1,7))+[q[0] for q in cq if y0<q[0]<y1]+[v for o in OPEN for v in o[2:] if y0<v<y1]});A=sorted({round(v,3) for v in list(np.arange(a0,a1+.1,15))+[v for o in OPEN for v in o[:2] if a0<v<a1]});V=[(CAR.x+max(0,crad(y)-d)*sin(rad(a)),CAR.y+y,CZ+max(0,crad(y)-d)*cos(rad(a))) for y in Y for a in A];n=len(A);F=[]
    for j in range(len(Y)-1):
        for i in range(n-1):
            ya,aa=(Y[j]+Y[j+1])/2,(A[i]+A[i+1])/2
            if not any(o[0]<aa<o[1] and o[2]<ya<o[3] for o in OPEN):f=(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i);F.append(f[::-1] if d>0 else f)
    return reg(new('car',V,F),m)
shell(0,'alu',-5.15,4.05);fl=cang(.9);shell(.05,'smoked',-5.0,2.86,fl,360-fl);shell(.05,'cream3',-5.0,2.86,0,fl);shell(.05,'cream3',-5.0,2.86,360-fl,360)
cp_=lambda a,y,d=.02:(CAR.x+(crad(y)-d)*sin(rad(a)),CAR.y+y,CZ+(crad(y)-d)*cos(rad(a)))
for a_0,a_1,y0,y1 in OPEN[1:]:tube([cp_(a_0,y0),cp_(a_0,y1),cp_(a_1,y1),cp_(a_1,y0),cp_(a_0,y0)],.04,'ash',6);[tube([cp_(a,y) for a in np.linspace(a_0,a_1,4)],.018,'brass',5) for y in np.linspace(y0,y1,max(2,round((y1-y0)/1.1)+1))[1:-1]]
for y in(-3.0,2.0):tube([cp_(a,y,-.015) for a in np.linspace(0,360,33)],.03,'silverc',4)
[tube([cp_(a,y,.07) for a in np.linspace(cang(.9),0,7)]+[cp_(-a,y,.07) for a in np.linspace(0,cang(.9),7)[1:]],.022,'ash',5) for y in(-2.05,-1.88,.72,2.48)]
for s_ in(-1,1):tube([cp_(s_*fl,-2.05,.07)]+[cp_(s_*fl,2.8,.07)],.022,'brass',5) if s_<0 else [tube([cp_(fl,u,.07),cp_(fl,v,.07)],.022,'brass',5) for u,v in((-2.05,-.55),(.55,2.8))]
slab([(CAR.x+x,CAR.y+y) for x,y in((-1.16,-2.1),(1.16,-2.1),(1.16,2.86),(-1.16,2.86))],-.02,.05,'ash',0);B_(I4,CAR.x+1.1,CAR.x+1.98,CAR.y-.5,CAR.y+.5,-.02,.05,'ash',bev=0)
# the porch round the door, straight where the hull is round
for y in(-.53,.53):B_(I4,CAR.x+1.1,CAR.x+1.98,CAR.y+y-.03,CAR.y+y+.03,.0,2.22,'smoked',bev=0)
B_(I4,CAR.x+1.1,CAR.x+1.98,CAR.y-.56,CAR.y+.56,2.16,2.22,'smoked',bev=0)
# fore wall: ash boards, bare in the middle for the map
put(L_(I4,[(0,0),(1.66,0),(1.66,.04),(0,.04)],'ash',36),Tr(CAR.x,CAR.y+2.84,CZ)@Rx(90));put(tube([(1.63*cos(a),1.63*sin(a),0) for a in np.linspace(rad(-62),rad(242),33)],.05,'smoked',6),Tr(CAR.x,CAR.y+2.80,CZ)@Rx(90))
# aft: the engine behind a rail, its dials above
def engine(M):  # four cylinders in a row
    B_(M,-.38,.38,-.95,.95,.18,.60,'iron',bev=.03);[ (L_(M@Tr(0,y,.58),[(.19,0),(.19,.34),(.215,.35),(.215,.39),(.15,.46),(.05,.48),(.05,.56),(0,.56)],'copper',18),tube([M@Vector((.15,y,.90)),M@Vector((.42,y,.92)),M@Vector((.45,y,.64))],.045,'brass',7)) for y in(-.69,-.23,.23,.69)];tube([M@Vector((.45,-.9,.64)),M@Vector((.45,.95,.64))],.06,'copper',8);tube([M@Vector((0,.96,1.10)),M@Vector((0,-.96,1.10))],.025,'brass',6)
engine(At(CAR.x,CAR.y-3.25,.05,0));B_(I4,CAR.x-1.1,CAR.x+1.1,CAR.y-4.3,CAR.y-2.1,-.02,.05,'iron',bev=0);L_(Tr(CAR.x,CAR.y-4.28,.72)@Rx(90),[(0,0),(.55,0),(.58,.03),(.58,.10),(.55,.13),(0,.13)],'iron',28)
B_(I4,CAR.x-1.45,CAR.x+1.45,CAR.y-2.12,CAR.y-2.06,.05,.62,'smoked',bev=0);[tube([(CAR.x-1.7,CAR.y-2.09,z),(CAR.x+1.7,CAR.y-2.09,z)],.026 if z>.9 else .014,'brass',6) for z in(.80,1.0)];[tube([(CAR.x+x,CAR.y-2.09,.6),(CAR.x+x,CAR.y-2.09,1.0)],.014,'brass',5) for x in np.linspace(-1.2,1.2,5)]
B_(I4,CAR.x-.75,CAR.x+.75,CAR.y-2.10,CAR.y-2.05,2.35,2.93,'smoked',bev=.02);[gauge(Tr(CAR.x+x,CAR.y-2.045,2.62+z)@Rx(-90),r) for x,z,r in((-.48,0,.17),(0,.03,.21),(.48,0,.17))]
# a long leather bench under the long window, a short one beside the door, a runner, two lamps, the other end of the speaking tube
def lbench(x,y0,y1,s_):B_(I4,CAR.x+min(x,x+s_*.46),CAR.x+max(x,x+s_*.46),CAR.y+y0,CAR.y+y1,.05,.36,'smoked',bev=0);n=max(1,round((y1-y0)/.62));d=(y1-y0)/n;[B_(I4,CAR.x+min(x,x+s_*.50),CAR.x+max(x,x+s_*.50),CAR.y+y0+i*d+.008,CAR.y+y0+(i+1)*d-.008,.36,.47,'leather',bev=.035) for i in range(n)]
lbench(-1.30,-1.75,2.35,1);lbench(1.30,1.0,2.35,-1);slab([(CAR.x+x,CAR.y+y) for x,y in((-.55,-1.7),(.55,-1.7),(.55,2.4),(-.55,2.4))],.05,.062,'rust',0)
for y in(-.9,1.5):globe(CAR.x,CAR.y+y,2.72,.085,top=CZ+CR-.06);light((CAR.x,CAR.y+y,2.55),16,(1,.74,.42),.10)
light((CAR.x+.5,CAR.y-2.7,2.7),30,(1,.74,.44),.10)
tube([(CAR.x+1.12,CAR.y-1.5,.05),(CAR.x+1.12,CAR.y-1.5,1.30),(CAR.x+1.02,CAR.y-1.5,1.42)],.03,'brass',8);put(L_(I4,[(.03,0),(.05,.05),(.10,.10),(.085,.10),(.03,.03)],'brass',16),Tr(CAR.x+1.03,CAR.y-1.5,1.42)@Ry(-60))
spin(Tr(CAR.x,CAR.y-5.25,CZ)@Rx(90),2.1);[tube([(CAR.x+x,CAR.y+y,CZ+1.7),(CAR.x+3.6+x*.5,CAR.y+y*1.2,6.2)],.06,'silverc',6) for x in(-.4,.6) for y in(-2.2,1.6)]
for y in(-1.6,1.4):tube([(CAR.x+1.3,CAR.y+y,.4),(-VW-.2,CAR.y+y*1.3,2.95)],.025,'silverc',5)
def dcar(M):  # hinge at the fore side; brass porthole
    n=24;h=[(M@Vector((.0,-.52+.17*cos(2*pi*(i+.5)/n),1.55+.17*sin(2*pi*(i+.5)/n)))) for i in range(n)];o_=[M@Vector((0,y,z)) for y,z in [( -.52+max(-.48,min(.48,.7*cos(t))),1.08+max(-1.03,min(1.05,1.5*sin(t)))) for t in [2*pi*(i+.5)/n for i in range(n)]]]
    for dx,fl_ in((.0,0),(.05,1)):V=[p+Vector((dx,0,0)) for p in o_+h];reg(new('door',V,[((i,(i+1)%n,n+(i+1)%n,n+i) if fl_ else (n+i,n+(i+1)%n,(i+1)%n,i)) for i in range(n)]),'greent',smooth=False)
    e=[M@Vector((.025,-.52+.175*cos(a),1.55+.175*sin(a))) for a in np.linspace(0,2*pi,21)];tube(e,.035,'brass',5);[tube([M@Vector((.025,-1.0,.06)),M@Vector((.025,-1.0,2.1)),M@Vector((.025,-.04,2.1)),M@Vector((.025,-.04,.06)),M@Vector((.025,-1.0,.06))],.028,'brass',4)];tube([M@Vector((.09,-.93,.98)),M@Vector((.09,-.93,1.18))],.02,'brass',6)
moving('dengine',Tr(CAR.x+1.95,CAR.y+.52,0),dcar)
globe(CAR.x+2.05,CAR.y-.72,2.0,.05);light((CAR.x+2.3,CAR.y-.72,1.95),4,(1,.35,.18),.05)
# ---------------- the show-off basket, out ahead where everybody at the table can see it
D=Vector((BKT.x-4.95,BKT.y-4.45,0)).normalized();walk_((4.95+D.x*.25,4.45+D.y*.25,-.6),(BKT.x-D.x*3.1,BKT.y-D.y*3.1,-.6),1.3)
part('basket')
bz=BKT+Vector((0,0,-.3));BR=1.72;openbasket(Tr(*bz)@Rz(math.degrees(math.atan2(D.y,D.x))),BR,1.02,1.34);[put(arc(BR-.52,BR-.10,rad(34),rad(326),.42,.50,'rust',.03,n=24),Tr(*bz)@Rz(-math.degrees(math.atan2(-D.x,-D.y))))]
a_=math.atan2(-D.y,-D.x);RT=bz+Vector((0,0,4.0))
for i in range(6):a=a_+pi/6+i*pi/3;p=bz+Vector((BR*1.03*cos(a),BR*1.03*sin(a),1.02));q=bz+Vector((BR*.95*cos(a),BR*.95*sin(a),2.75));tube([p,p.lerp(q,.1),p.lerp(q,.9),q],.02,'canvas',5);tube([q,q.lerp(RT,.45),RT],.02,'canvas',5)
L_(Tr(*bz),[(BR*1.32,2.58),(BR*1.0,2.78),(BR*.5,3.02),(.05,3.2)],'sail',12);put(tube([(BR*.95*cos(a),BR*.95*sin(a),2.75) for a in np.linspace(0,2*pi,37)],.03,'wicker',5),Tr(*bz))
tube([RT,(6.2,8.6,9.4)],.05,'silverc',6);tube([RT,(5.6,4.5,8.6)],.03,'silverc',5);tube([RT,(5.8,12.5,8.8)],.03,'silverc',5)
moving('dbasket',Matrix.Translation(bz+Vector((-D.x*(BR+.04),-D.y*(BR+.04),.0)))@Rz(math.degrees(math.atan2(-D.y,-D.x))),lambda M:([B_(M@Tr(.12+.215*i,0,0),-.095,.095,-.62,.62,-.03,.01,'ash',bev=0) for i in range(6)],[tube([M@Vector((.0,q,-.04)),M@Vector((1.34,q,-.04))],.022,'brass',5) for q in(-.38,.38)]))
B_(Matrix.Translation(bz)@Rz(math.degrees(math.atan2(-D.y,-D.x))),BR-.22,BR+.05,-.62,.62,-.02,.062,'ash',bev=0);light(bz+Vector((0,0,2.4)),10,(1,.8,.5),.2)
# ================================================================ inside the hull: the silk hall
part('upper')
B_(I4,-2.4,2.4,-21.7,YB,ZG-.12,ZG-.08,'cream3',bev=0);[reg(new('keel',[(s*2.4,-21.7,ZG-.1),(s*2.4,YB,ZG-.1),(s*3.5,YB,4.75),(s*3.5,-21.7,4.2),(s*4.7,YB,5.75),(s*4.7,-21.7,5.35)],[(0,1,2,3),(3,2,4,5)] if s<0 else [(3,2,1,0),(5,4,2,3)]),'cream3',smooth=False) for s in(-1,1)]
B_(I4,-2.35,1.25,-21.5,YB,ZG-.05,ZG,'ash',bev=0)
rail([(-2.3,YB-.1,ZG),(-2.3,-21.4,ZG)],1.0,step=1.3);rail([(1.2,YB-.1,ZG),(1.2,-12.7,ZG)],1.0,step=1.3)
rail([(1.2,-14.6,ZG),(1.2,-21.4,ZG)],1.0,step=1.3);B_(I4,1.2,2.6,-14.6,-12.7,ZG-.05,ZG,'ash',bev=0)
for y in(-7.2,-14.2,-21.3):  # ring girders
    r=hr(y)-.18;T=np.linspace(.42,2*pi-.42,45);A_=[Vector((r*sin(t),y,HZ_-r*cos(t))) for t in T];B__=[Vector(((r-.5)*sin(t),y,HZ_-(r-.5)*cos(t))) for t in T];tube(A_,.045,'alu',5);tube(B__,.04,'alu',5);[tube([a,b],.02,'alu',4) for a,b in zip(A_,B__[1:])];[tube([a,b],.02,'alu',4) for a,b in zip(B__,A_[1:])]
for x,z in((-4.6,5.35),(4.6,5.35),(-6.9,7.6),(6.9,7.6)):lattice((x,YB,z),(x,-21.4,z),(0,0,.34),k=24,r=.028)
for yc,ln in((-10.7,2.75),(-17.75,2.75),(-24.6,2.4)):  # gas cells in their nets
    M=Tr(0,yc,HZ_+1.35)@Rx(90);R0=6.95;pr=spl([(0,-ln*1.04),(R0*.55,-ln*1.02),(R0*.88,-ln*.80),(R0,-ln*.30),(R0,ln*.30),(R0*.88,ln*.80),(R0*.55,ln*1.02),(0,ln*1.04)],2);n=48;V=[];F=[]
    for i in range(n):a=2*pi*i/n;q=1-.028*abs(cos(a*12))**.5;V+=[(r*cos(a)*q,r*sin(a)*q,z) for r,z in pr]
    k=len(pr);F=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1) for i in range(n) for j in range(k-1)];put(reg(new('cell',V,F),'silk'),M)
    for i in range(14):a=2*pi*(i+.5)/14;(abs(math.atan2(sin(a),cos(a))-pi/2)<1.5 or 1) and put(tube([(r*.985*cos(a),r*.985*sin(a),z) for r,z in pr[1:-1]],.018,'canvas',3),M)
[light((x,y,z),e,(1,.82,.56),.6) for x,y,z,e in((-3.4,-14.2,6.3,55),(3.4,-14.2,6.3,55),(-3.2,-7.4,6.0,30),(0,-14.2,12,120),(-3.4,-20.9,6.2,40),(3.4,-20.9,6.2,40))]
[lamp(0,y,ZG+2.55,7.6,14,.09) for y in(-10.7,-17.7)]
for y in(-9.6,-13.2,-14.6,-19.2):armch(-1.82,y,-90,z=ZG)
# the little lift: draw the curtain, open it again, and you are on the roof
def cage(z):
    M=Tr(1.95,-13.65,z);[B_(M,-.62,.62,-.72,.72,q,q+.05,'ash',bev=0) for q in(0,2.25)];[tube([M@Vector((x,y,0)),M@Vector((x,y,2.3))],.025,'brass',6) for x in(-.6,.6) for y in(-.7,.7)];[tube([M@Vector((.6,y,.05)),M@Vector((.6,y,2.25))],.009,'brass',4) for y in np.arange(-.6,.61,.15)];[tube([M@Vector((x,s*.7,.05)),M@Vector((x,s*.7,2.25))],.009,'brass',4) for x in np.arange(-.45,.5,.15) for s in(-1,1)]
    for i in range(7):lathe([(.055,.1),(.05,2.2)],'rust',n=7).matrix_world=M@Tr(-.60,-.66+.075*i,0)
cage(ZG+.0);tube([(1.95,-13.65,ZG+2.3),(1.95,-13.65,TOP)],.015,'steel',4);[tube([(1.95+x,-14.25,ZG),(1.95+x,-14.25,TOP)],.03,'alu',5) for x in(-.7,.7)];[tube([(1.25,-14.25,z),(2.65,-14.25,z)],.014,'alu',4) for z in np.arange(ZG+.3,TOP,.6)]
# ================================================================ the ballast bath
part('bath')
X0,X1,YA,YE=-3.0,3.9,-26.9,-21.7
[B_(I4,x,x+.165,YA,YE,ZG-.05,ZG,'ash',bev=0) for x in np.arange(X0,X1-.1,.18)];B_(I4,X0,X1,YA,YE,ZG-.12,ZG-.06,'smoked',bev=0);panel(X0,-.75,YE,ZG,6.6,dx=.75);panel(.75,X1,YE,ZG,6.6,dx=.8);panel(-.75,.75,YE,ZG+2.2,6.6,dx=1.5)
def panelx(x,y0,y1,z0,z1,dy=.9,m='sail'):B_(I4,x-.02,x+.02,y0,y1,z0,z1,m,bev=0);[tube([(x+.05,y,z0),(x+.05,y,z1)],.02,'alu',5) for y in np.linspace(y0,y1,round((y1-y0)/dy)+1)]
panelx(X0,YA,YE,ZG,6.6);[reg(new('end',[(X1,y,ZG),(X1+.55,y,ZG+.95),(X1+1.9,y,5.8),(X1+.4,y,6.62),(X1,y,6.62)],[(0,1,2,3,4)]),'sail',smooth=False) for y in(YA,YE)];panel(X0,X1,YA,ZG,6.6);B_(I4,X0,X1,YA,YE,6.54,6.64,'sail',bev=0)
reg(new('par',[(X1,YA,ZG),(X1,YE,ZG),(X1+.55,YE,ZG+.95),(X1+.55,YA,ZG+.95)],[(0,1,2,3)]),'sail',smooth=False);reg(new('par2',[(X1+1.9,YA,5.8),(X1+1.9,YE,5.8),(X1+.4,YE,6.62),(X1+.4,YA,6.62)],[(0,1,2,3)]),'sail',smooth=False)
[tube([(X1+.55,y,ZG+.95),(X1+1.9,y,5.8)],.035,'alu',6) for y in np.linspace(YA,YE,5)];tube([(X1+.55,YA,ZG+.95),(X1+.55,YE,ZG+.95)],.04,'ash',6);tube([(X1+1.9,YA,5.8),(X1+1.9,YE,5.8)],.03,'alu',6)
TC=(1.7,-24.95);TR_=1.75;L_(Tr(*TC,ZG),[(0,.04),(TR_-.02,.04),(TR_,.10),(TR_,.62),(TR_+.05,.66),(TR_+.05,.72),(TR_-.12,.72),(TR_-.12,.2)],'copper',56);[L_(Tr(*TC,ZG),[(TR_,z-.03),(TR_+.025,z-.03),(TR_+.025,z+.03),(TR_,z+.03)],'brass',56) for z in(.18,.42)];L_(Tr(*TC,ZG),[(TR_-.1,.60),(0,.60)],'water3',48)
[B_(Tr(*TC,ZG)@Tr(-TR_-.22-.34*i,0,0),-.17,.17,-.6,.6,0,.48-.24*i,'ash',bev=.01) for i in range(2)]  # two steps up to the rim
B_(I4,X0+.15,-.75,YA+.12,YA+.62,ZG+.40,ZG+.47,'ash',bev=.02);[tube([(x,YA+.35,ZG),(x,YA+.35,ZG+.4)],.025,'alu',5) for x in(X0+.4,-1.0)]
for q in((-2.4,-22.2,6.6),(1.1,-24.5,6.6)):lamp(*q[:2],5.7,q[2],22,.10)
# green tiles to the height of a hand, and overhead the tank with the ship's spare water that feeds the tub
for q in((X0+.02,X0+.045,YA,YE),(X0,X1,YA+.02,YA+.045),(X0,-.78,YE-.045,YE-.02),(.78,X1,YE-.045,YE-.02)):
    B_(I4,*q,ZG,ZG+1.02,'tile',bev=0);g=.02;B_(I4,q[0]-g,q[1]+g,q[2]-g,q[3]+g,ZG+1.02,ZG+1.06,'brass',bev=0);B_(I4,q[0]-.01,q[1]+.01,q[2]-.01,q[3]+.01,ZG+.86,ZG+.90,'china',bev=0)
TK=Tr(X0+.35,YA+.62,5.98)@Ry(90);L_(TK,[(0,0),(.3,.03),(.46,.12),(.50,.25),(.50,4.35),(.46,4.5),(.3,4.6),(0,4.63)],'copper',24);[L_(TK,[(.50,z-.04),(.525,z-.04),(.525,z+.04),(.50,z+.04)],'brass',24) for z in(.7,2.3,3.9)];[tube([(x,YA+.62,6.45),(x,YA+.62,6.62)],.03,'alu',5) for x in(X0+1.0,X0+4.2)];gauge(Tr(X0+2.65,YA+1.13,5.98)@Rx(-90),.15)
tube([(TC[0],YA+.9,5.55),(TC[0],YA+.9,4.75),(TC[0],YA+1.05,4.55),(TC[0],YA+1.35,4.45)],.055,'copper',10);tube([(TC[0],YA+1.35,4.45),(TC[0],YA+1.45,4.38),(TC[0],YA+1.45,4.28)],.05,'brass',8);[L_(Tr(TC[0]+s_*.14,YA+.9,4.95)@Ry(s_*90),[(0,0),(.018,0),(.018,.08),(.07,.085),(.07,.11),(0,.11)],'brass',10) for s_ in(-1,1)]
# towels on a warm pipe, a shelf, a stool, plants, two more lamps
tube([(X1-.10-1.5,YE-.10,ZG+1.45),(X1-.35,YE-.10,ZG+1.45)],.03,'brass',6);[B_(I4,x,x+.34,YE-.15,YE-.05,ZG+.95-.05*(i%2),ZG+1.49,m_,bev=.02) for i,(x,m_) in enumerate(((X1-1.52,'canvas'),(X1-1.10,'rust'),(X1-.70,'canvas')))]
B_(I4,-2.7,-1.1,YE-.30,YE-.06,ZG+1.55,ZG+1.59,'ash',bev=0);[L_(Tr(-2.55+.17*i,YE-.18,ZG+1.59),[(0,0),(.045,0),(.045,.13+.02*(i%3)),(.016,.19),(.016,.24),(0,.24)],['greent','copper','rust','china'][i%4],8) for i in range(6)];[put(pillow(.17,.09,m_),Tr(-1.38,YE-.19,ZG+1.65+.09*i)@Rx(90)) for i,m_ in enumerate(('canvas','sea'))]
L_(Tr(-.25,-26.5,ZG),[(0,0),(.17,0),(.15,.04),(.13,.40),(.18,.42),(.18,.46),(0,.46)],'ash',16)
for x,y,k in((X1-.35,YA+.45,0),(X0+.4,YE-.45,1)):basketry(Tr(x,y,ZG),.25,.34);leafy(x,y,ZG+.3,9,.62,.09,.22,190+k,['leaf','leaf3'][k])
for q in((X1-.7,-22.4,5.5),(-1.9,-25.6,5.45)):lamp(*q,6.6,16,.09)
def oldmen(e):
    man('bench',At(-2.4,YA+.36,ZG-.03,0),e,3);man('suit',At(-1.45,YA+.36,ZG-.03,0),e,-4);man('bath',At(TC[0]-.2,TC[1]-1.0,ZG+.50,10),e);man('bath',At(TC[0]+1.05,TC[1]+.35,ZG+.50,120),e,5);man('duck',At(TC[0]-.3,TC[1]+.7,ZG+.60,150))
# the sign THESE MEN ARE DEAF is hung in the browser (Core.deafSign), on a side wall that one cannot see from the door
VIEWS[0]=='bake' or oldmen(Vector((-.4,-22.4,ZG+1.6)))
def leaf_(M,n=24):  # the door itself, with a round window one can look through
    t=[2*pi*(i+.5)/n for i in range(n)];h=[(.74+.165*cos(a),1.6+.165*sin(a)) for a in t];o_=[(max(0,min(1.48,.74+1.05*cos(a))),max(.03,min(2.15,1.09+1.5*sin(a)))) for a in t]
    for y,f in((-.03,1),(.03,0)):reg(new('door',[M@Vector((x,y,z)) for x,z in o_+h],[((i,(i+1)%n,n+(i+1)%n,n+i) if f else (n+i,n+(i+1)%n,(i+1)%n,i)) for i in range(n)]),'silverc',smooth=False)
moving('dbath',Tr(-.74,YE+.07,ZG),lambda M:(leaf_(M),[L_(M@Tr(.74,s_*.03,1.6)@Rx(-90*s_),[(.16,-.03),(.16,.03),(.22,.03),(.22,0)],'brass',22) for s_ in(-1,1)],put(tube([(.2*cos(a),.2*sin(a),0) for a in np.linspace(0,2*pi,21)],.022,'rust',6),M@Tr(.74,.12,1.0)@Rx(90)),put(tube([(.2*cos(a),.2*sin(a),0) for a in np.linspace(0,2*pi,21)],.022,'rust',6),M@Tr(.74,-.12,1.0)@Rx(90))))
# ================================================================ the roof of the ship
part('top')
TY0,TY1,TW=-20.4,-11.4,2.2;tp=[(TW*sq_[0],(TY0+TY1)/2+(TY1-TY0)/2*sq_[1]) for sq_ in sq(1,1,5,48)];slab(tp,TOP-.08,TOP,'ash',0);rail([(x*.97,(y-(TY0+TY1)/2)*.985+(TY0+TY1)/2,TOP) for x,y in tp+tp[:1]],1.05,step=.9)
cage(TOP);L_(Tr(1.95,-13.65,TOP+2.3)@Rz(45),[(1.05,0),(.6,.35),(0,.5)],'sail',4)
B_(I4,-2.15,2.15,TY1-.35,TY1-.31,TOP,TOP+.0,'sail',bev=0);[tube([(x,TY1-.55,TOP),(x,TY1-.55,TOP+1.5)],.018,'alu',5) for x in np.linspace(-1.6,1.6,5)];B_(I4,-1.6,1.6,TY1-.57,TY1-.53,TOP+.15,TOP+1.3,'sail',bev=0) if 0 else None
sofa(At(-1.45,-13.9,TOP,-90),2.0,'sea');sofa(At(-1.45,-17.2,TOP,-90),1.8,'rust');L_(Tr(-.35,-13.9,TOP),[(0,0),(.2,0),(.03,.04),(.03,.40),(.34,.42),(.34,.45),(0,.45)],'wicker',20);scope(At(1.25,-18.6,TOP,-90));scope(At(0,-12.1,TOP,0))
for i in range(8):s=-1 if i%2 else 1;x,y=s*1.75,-15.8-1.05*(i//2)+(-.2 if s<0 else 0);
for x,y,k in((1.75,-15.6,0),(1.75,-16.4,1),(1.75,-17.2,2),(-1.65,-19.2,3),(-.9,-19.8,4),(0,-19.95,0),(.9,-19.8,2),(-1.6,-15.55,1)):basketry(Tr(x,y,TOP),.23,.30);leafy(x,y,TOP+.28,9,.50,.08,.2,170+k,['leaf','leaf3','leaf2'][k%3]);[L_(Tr(x+.15*cos(b),y+.15*sin(b),TOP+.55+.05*k%.1),[(0,-.03),(.045,0),(0,.05)],['rust','blossom','canvas'][k%3],6) for b in(0,2,4)]
if os.environ.get('INV'):exec(compile(open(os.path.join(HERE,'inventions1900.py')).read(),'inventions1900.py','exec'))  # INV=1: rough pictures of period inventions
part(None)
# ================================================================ people, only for scale
folk=[]
def who(x,y,z,m):k=len(OBJ);person(x,y,0,m,z);folk.extend(OBJ[k:])
tris=lambda L:sum(len(p.vertices)-2 for o in L for p in o.evaluated_get(dg_).data.polygons)
bpy.context.view_layer.update();dg_=bpy.context.evaluated_depsgraph_get();COUNT={k:tris(v) for k,v in GRP.items()};print('PARTS',COUNT,'ALL',sum(COUNT.values()),'OBJECTS',len(OBJ))
who(-2.75,1.1,0,'p5');who(2.85,.2,0,'p1');who(1.7,5.2,-.6,'p2');who(2.5,4.9,-.6,'p4')
who(BKT.x-D.y*.72,BKT.y+D.x*.72,-.55,'p6');who(BKT.x+D.y*.72+.1,BKT.y-D.x*.72,-.55,'p3');who(-4.3,-11.0,0,'p7');who(CAR.x+2.8,CAR.y,0,'p2');who(-.35,-15.6,ZG,'p1');who(-1.0,-5.0,ZG,'p6');who(-.75,-12.7,TOP,'p5');who(.15,-12.9,TOP,'p3');who(*((1.9,-19.2) if os.environ.get('INV') else (-2.2,-20.9)),0,'p4')
# ================================================================ the views: eye, target, angle, exposure
Z=1.66
CAMS=dict(table=((-1.5,-3.1,1.85),(.75,3,.95),88,.20),bow=((-5.3,-1.2,Z),(4.2,3.2,1.2),88,.25),gallery=((-1.6,-4.35,ZG+Z),(.75,3.2,.55),88,.15),back=((3.4,3.6,Z-.6),(-1.2,-5,2.35),88,.75),
 lounge=((1.7,-16.2,Z),(-.35,-10.6,.75),86,.75),well=((.05,-14.05,Z-.1),(0,-11.35,-.1),78,.5),aft=((2.9,-17.6,Z),(-5.2,-20.6,.95),84,.15),car=((CAR.x+.6,CAR.y+2.4,1.68),(CAR.x-.35,CAR.y-1.6,1.25),88,.4),carfore=((CAR.x+.4,CAR.y-1.8,1.68),(CAR.x-.2,CAR.y+2.0,1.35),88,.4),carpeek=((CAR.x+2.6,CAR.y-.2,Z),(CAR.x,CAR.y+.1,1.3),62,.4),
 hall=((-1.5,-7.0,ZG+Z),(.7,-16,ZG+2.9),94,.1),bath=((-1.7,-21.95,ZG+Z+.05),(.75,-25.7,ZG+.85),98,.15),top=((.35,-20.0,TOP+Z),(-.25,-10,TOP+.45),84,.0),basket=((5.0,2.6,Z-.6),(9.4,9.5,1.1),74,.15),inbasket=((BKT.x+D.x*1.0,BKT.y+D.y*1.0,Z-.5),(1.5,.5,2.2),84,.2),
 outside=((-62,-12,14),(0,-33,4),80,.05),side=((24,-14,7.5),(1.6,-5.2,3.5),66,.05),below=((22,26,-9),(1,-3,4),58,.05))
if os.environ.get('INV'):CAMS.update(INVCAMS)
EYE=(0,0,1.6);SUNV=(-.62,.30,.60);SUNE=4.2;SUNC=(1,.93,.82);SKY.update(lat=float(os.environ.get('LAT',41.8)),lon=float(os.environ.get('LON',13.8)),tilt=0);SUNV=(.55,.35,.62) if os.environ.get('SUN')=='starboard' else SUNV
if IT:SKY.update(lat=40.2,lon=11.8,ratio=.022,tex='sky_it.jpg',box=(4,22,35,49),pos='sky_it.json',under=1);[setattr(q,'image',bpy.data.images.load('/tmp/bld/board_it.png')) for q in bpy.data.materials['board'].node_tree.nodes if q.name=='BI']
SMK=[];PLAN=VIEWS[0].startswith('plan')
_t=_air[_air.index('bpy.context.view_layer.update();dg='):_air.index("S.render.engine='CYCLES'")]
# The land is bent up like a shallow bowl, so the war fills the view on every side while you look straight ahead; the horizon ends HOR degrees below eye level.
HOR=0.
def bowl(p):
    v=p-E0;q=math.hypot(v.x,v.y);a=math.degrees(math.atan2(-v.z,q));dip0=math.degrees(math.acos(1/(1+SKY['ratio'])));a=rad(90-(90-a)*(90-HOR)/(90-dip0));L_n=v.length
    return E0+Vector((v.x/max(q,1e-6)*cos(a),v.y/max(q,1e-6)*cos(a),-sin(a)))*L_n
def swap(a,b):
    global _t;assert a in _t,a;_t=_t.replace(a,b)
swap('E0=Vector(EYE)','E0=Vector((0,0,1.6))');swap("return E0+TI@(Vector((v.dot(ea),v.dot(no),v.dot(up_)))*(R+z)-Vector((0,0,R+h)))","return bowl(E0+Vector((v.dot(ea),v.dot(no),v.dot(up_)))*(R+z)-Vector((0,0,R+h)))")
swap('K.append(E0+TI@(Vector((sin(t)*cos(a),sin(t)*sin(a),cos(t)))*(R-9)-Vector((0,0,R+h))))','K.append(bowl(E0+Vector((sin(t)*cos(a),sin(t)*sin(a),cos(t)))*(R-9)-Vector((0,0,R+h))))');swap("-SKY['tilt'];far","*0+HOR;far")
exec(compile(_t,'land','exec'))
a0,a1,b0,b1=(-40,75,20,75);sheet('land2',[geo(rad(a0+(a1-a0)*i/nx),rad(b0+(b1-b0)*j/ny),-6) for j in range(ny+1) for i in range(nx+1)],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],[(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)],shade('land3','/tmp/bld/day_1.jpg',False,G))
if VIEWS[0]=='bake':exec(compile(open(os.path.join(HERE,'bake.py')).read(),'bake.py','exec'));raise SystemExit
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.transparent_max_bounces=24;S.cycles.sample_clamp_indirect=3.;S.cycles.use_denoising=True;S.cycles.samples=int(os.environ.get('SPP',24));X=int(os.environ.get('SIZE',1280));S.render.resolution_x,S.render.resolution_y=X,X*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.use_persistent_data=True
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_start=.05;c.clip_end=40000
if PLAN:  # the three floors from straight above, with the roofs taken off
    LAND=[o for o in bpy.data.objects if o.name.split('.')[0] in('land','land2','beyond','col')]
    for o in LAND:o.hide_render=True
    show=dict(plan0=('lower','basket'),plan1=('upper','bath'),plan2=('top',));S.render.film_transparent=True;S.view_settings.exposure=.2;so.rotation_euler=Vector((-.5,.35,.8)).to_track_quat('Z','Y').to_euler();c.type='ORTHO';c.ortho_scale=42;S.render.resolution_x,S.render.resolution_y=X,X*24//42
    for v in VIEWS:
        for k,L in GRP.items():
            for o in L:o.hide_render=k not in show[v] and (k!='inventions' or min((o.matrix_world@Vector(b)).z for b in o.bound_box)<(-1 if v!='plan1' else ZG-.2))
        for o in folk:o.hide_render=True
        if v=='plan1':
            for o in GRP['upper']+GRP['bath']:
                if min((o.matrix_world@Vector(b)).z for b in o.bound_box)>5.2 or o.name.startswith('cell') or max((o.matrix_world@Vector(b)).z for b in o.bound_box)>9:o.hide_render=True
        for o in bpy.data.objects:
            if o.name.startswith('board'):o.hide_render=v!='plan0'
        c.clip_start=60-dict(plan0=2.25,plan1=5.0,plan2=26)[v];co.location=(.3,-7.6,60);co.rotation_euler=(0,0,rad(90));S.render.filepath='/tmp/bld/out/a_%s.png'%v;bpy.ops.render.render(write_still=True)
    raise SystemExit
import time
for v in VIEWS:
    e,t,f,x=CAMS[v];t0=time.time();co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.view_settings.exposure=x;S.render.filepath='/tmp/bld/out/a_%s%s.png'%(v,'_it' if IT else '');bpy.ops.render.render(write_still=True);print('VIEW',v,round(time.time()-t0,1))
