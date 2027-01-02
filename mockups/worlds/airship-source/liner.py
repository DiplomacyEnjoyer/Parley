# The liner airship: the rooms you can walk in on the Iron Wheel, laid out like an ocean liner, but built the way airships were: light girders, canvas and slanted windows, tucked up under the hull (second version; the first, with the wheel's greenhouse arches, is in git at 26934a2). Concept pictures only (30 Dec 2026); nothing baked or playable.
# VIEW=out,out2,hall,gallery,... [SPP=24] [SIZE=1280] python liner.py view        BUILD=1 only builds and saves /tmp/bld/liner.blend; later calls load it.
# Setup: ../hotel-source/README.md (kit in /tmp/bld, link /tmp/w/site, fonts), liner_land.py, board3.py, sky.py's smoke_K.png, /tmp/bld/cast.json from liner_cast.mjs.
# Metres; +Y is the bow, +X starboard, z=0 the main deck. The war table stands at the origin, as on the wheel.
import os,sys,time,warnings
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__));VIEWS=[v for v in os.environ.get('VIEW','hall').split(',') if v];os.environ['TAKE']='liner'
WW=os.path.join(HERE,'../hotel-source/wheelworld.py');_w=open(WW).read()
def patch(a,b,n=1):
    global _w;assert _w.count(a)>=1,a[:80];_w=_w.replace(a,b)
# ---------------------------------------------------------------- what changes in the wheel's own rooms
patch("wallh(Tr(0,Y0,0)@Rz(180)@Tr(0,-.02,0),[(-W,0),(W,0),(W,G),(-W,G)],circ(1.12,3.7,1.32),(3.7,1.32),'oak2')",
 "wallh(Tr(0,Y0,0)@Rz(180)@Tr(0,-.02,0),[(1.2,0),(W,0),(W,G),(1.2,G)],circ(1.12,3.7,1.32),(3.7,1.32),'oak2');wallh(Tr(0,Y0,0)@Rz(180)@Tr(0,-.02,0),[(-W,0),(1.2,0),(1.2,G),(-W,G)],door_(.85,2.45),(0,1.1),'oak2');put(tube([(x,.0,z) for x,z in door_(.89,2.5)],.055,'brass',7),Tr(0,Y0+.03,0))")  # a way aft beside the vault
patch("for x in np.arange(-.9,7.2,1.35)","for x in np.arange(1.75,7.2,1.35)")
patch("B_(I4,-1.6,.6,Y0+.15,Y0+.7,0,.45,'leatherg',bev=.06,seg=2);B_(I4,-1.6,.6,Y0+.06,Y0+.25,.4,.95,'leatherg',bev=.06,seg=2)","pass")
patch("for x in(-5.4,0,4.0):lamp((x,-8.2,2.72)","for x in(-5.4,4.0):lamp((x,-8.2,2.72)")
patch("sign(WM(-18.94,1.55,1.62)@Rz(90)@Rx(90))","pass")                                                        # the sign hangs only inside the bath
patch(";[rail([WP(s,WS+.1),WP(s,5.8)]) for s in(-14.4,-12.8)]","")                                             # the way to the ball crosses the promenade
0 and patch("H=[(-12,10,24),(101.5,-2,17.5),(0,90,66 if TA=='plan' else 9)]","H=[(-102,10,24),(11.5,-2,17.5),(0,90,66 if TA=='plan' else 9)]")
0 and patch("with roof():lathe([(R*1.03*cos(e),1.1+R*1.03*sin(e)) for e in np.linspace(-.3,1.40,18)],'white2',tuple(c-Vector((0,0,1.1))),n=48) if TA!='bath' else None","dome_(R*1.03,c,H,'white2',72,36,lo=-17);hoop(R*1.03,c,-102,10,24,.16,'brass')")
patch("B_(I4,-1.1,1.1,Y1,14.7,-.14,-.004,'smoked',bev=0);","")
patch("rail([(-1.1,Y1+.1,0),(-1.1,13.95,0)]);rail([(1.1,Y1+.1,0),(1.1,13.95,0)]);","")
patch("if not inside:bullet(M@Tr(0,0,2.6),1.32,'p4')","pass")
patch("[(r-.05,-.3),(r-.03,.16)","[(r-.05,-.24),(r-.03,.16)")
patch("((-8.6,-3.0,3.0),(-9.0,3.2,2.0),(-13.4,-3.2,3.4),(-14.2,3.1,2.2),(-17.6,-2.9,2.9),(-17.8,3.0,1.9))","((-8.7,-3.0,2.1),(-9.2,3.1,1.6),(-13.2,-3.2,2.3),(-16.9,-2.9,2.0),(-17.8,2.9,1.6))");patch("palm(p.x,p.y,h,13,1.7,i)","palm(p.x,p.y,h,13,1.35,i)")
patch("tube([(2.95*cos(e)*cos(t),16.6+2.95*cos(e)*sin(t),1.0+3.1*sin(e)) for e in np.linspace(0,pi/2,15)],.04,'white2',8)","tube([(2.95*cos(t),16.6+2.95*sin(t),1.0),(3.35*cos(t),16.6+3.35*sin(t),2.75)],.03,'alu',6)")
patch("for e in(.45,.9):tube([(2.95*cos(e)*cos(t),16.6+2.95*cos(e)*sin(t),1.0+3.1*sin(e)) for t in np.linspace(0,2*pi,41)],.03,'white2',5)","tube([(3.35*cos(2*pi*(k+.5)/8),16.6+3.35*sin(2*pi*(k+.5)/8),2.75) for k in range(9)],.035,'alu',5);PROWROOF()")
patch("(1.2,-1.0),(2.95,-.16)],4),'hull',32)","(1.2,-1.0),(2.95,-.16)],4),'cream3',32)")
patch("wing(1);strip(W,19,-WS,WS,0,.012,'teak')","wing(1);strip(W,19,-WS,WX,0,.012,'teak');k0=len(OBJ)")
patch("    c=WM(13.6,-1.35);put(arc(1.75","    bpy.context.view_layer.update()\n    for o in OBJ[k0:]:o.matrix_world=Matrix.Translation((3.0,0,0))@o.matrix_world\n    c=WM(13.6,-1.0);put(arc(1.75")
patch("for s,t in((8.5,2.9),(18.2,-3.0)):p","for s,t in((8.4,6.4),(18.4,6.5)):p")
patch("for s in(9.8,13.6,17.2):p=WP(s,.3)","for s,t in((13.6,-1.0),(10.6,5.65),(13.6,5.65),(16.6,5.65)):p=WP(s,t)")
patch("(x,-6.6,z),(x,-5.9,SP-.3-.15*k),(x,3.6,SP-.3-.15*k)]","(x,-6.7,z),(x,-6.7,.0)]")
patch("def folk(x,y,m,z=0,a=0):person(x,y,a,m,z)","def folk(x,y,m,z=0,a=0):pass")                               # the seven characters come later, in person
__file__=WW;_i0=_w.index("TA=os.environ.get('TAKE','hall')");exec(compile(_w[:_w.index('DAYL=dict(')].replace("TA=os.environ.get('TAKE','hall')","TA='liner'"),'wheelworld.py','exec'));__file__=os.path.join(HERE,'liner.py')
mat('cream_',(.80,.77,.69),.55);mat('cream3',(.80,.76,.67),.7);mat('keel',(.030,.105,.082),.42);mat('goldp',(.62,.42,.14),.35);MATS['goldp'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.6;mat('rust',(.52,.13,.055),.8);mat('win2',(.10,.15,.17),.12);mat('rope',(.45,.37,.24),.9);mat('black_',(.02,.02,.022),.5)
textured('teak','#c08c58','t_oak.jpg',1.7,.45);speckle('lawn',(.045,.105,.022),(.110,.190,.050),7)
def PROWROOF():
    q=[(3.55*cos(2*pi*(k+.5)/8),16.6+3.55*sin(2*pi*(k+.5)/8),2.78) for k in range(8)];reg(new('canopy',q+[(0,16.6,3.45)],[(k,(k+1)%8,8) for k in range(8)]),'sail',smooth=False);[tube([p,(0,16.6,3.45)],.022,'alu',4) for p in q]
def planks(n,base,w=.14):  # a scrubbed deck: caulked planks along the ship
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,pi/2);L.new(g.outputs['Position'],mp.inputs[0]);k=N.new('ShaderNodeTexBrick');k.inputs['Scale'].default_value=1;k.inputs['Brick Width'].default_value=3.2;k.inputs['Row Height'].default_value=w;k.inputs['Mortar Size'].default_value=.006;k.inputs['Mortar Smooth'].default_value=.1;k.inputs['Bias'].default_value=0;k.inputs['Color1'].default_value=(*[c*.86 for c in base],1);k.inputs['Color2'].default_value=(*[min(1,c*1.12) for c in base],1);k.inputs['Mortar'].default_value=(.05,.035,.02,1);L.new(mp.outputs[0],k.inputs['Vector']);t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(TX+'t_oak.jpg');t.projection='BOX';mq=N.new('ShaderNodeMapping');mq.inputs['Scale'].default_value=(.5,.5,.5);L.new(g.outputs['Position'],mq.inputs[0]);L.new(mq.outputs[0],t.inputs[0]);x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=.6;L.new(k.outputs[0],x.inputs[6]);L.new(t.outputs[0],x.inputs[7]);L.new(x.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.62;MATS[n]=m
planks('deckp',(.60,.40,.23))
def cloth(n,out,glow,k):  # doped cotton over the frame: matt and a little uneven outside; light soaks through inside
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.62;g=N.new('ShaderNodeNewGeometry');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=.22;t.inputs['Detail'].default_value=5;L.new(g.outputs['Position'],t.inputs['Vector']);q=N.new('ShaderNodeMix');q.data_type='RGBA';q.inputs[6].default_value=(*[c*.90 for c in out],1);q.inputs[7].default_value=(*[min(1,c*1.05) for c in out],1);L.new(t.outputs[0],q.inputs[0]);L.new(q.outputs[2],b.inputs['Base Color']);MATS[n]=m
cloth('hullc',(.80,.765,.67),(1,.8,.5),.2);cloth('hullg',(.035,.135,.105),(1,.8,.5),.2)
# ---------------------------------------------------------------- how an airship is built: thin aluminium girders, canvas laced between them, windows that lean out
textured('ash','#e2bb84','t_oak.jpg',2.6,.5) if mat('ash',(.6,.5,.35),.5) is None else 0
for n in('alu','white2'):
    q=MATS['alu'].copy();MATS[n]=q;q.name=n;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.70,.71,.70,1);b.inputs['Metallic'].default_value=.45;b.inputs['Roughness'].default_value=.40
mat('sail',(.86,.82,.73),.85,.04)
def girder(a,b,d,w=.26,k=None,r=.020):  # three thin tubes with zigzag bracing; d points from the two outer tubes to the inner one
    a,b,d=Vector(a),Vector(b),Vector(d);s_=(b-a).cross(d).normalized()*w/2;C=[(a+s_,b+s_),(a-s_,b-s_),(a+d,b+d)];k=k or max(3,round((b-a).length/.42))
    for p,q in C:tube([p,q],r,'alu',5)
    for i,j in((0,1),(1,2),(2,0)):
        for n in range(k):P0,Q0=C[i],C[j];u,v=n/k,(n+1)/k;tube([P0[0].lerp(P0[1],u),Q0[0].lerp(Q0[1],v)] if n%2 else [Q0[0].lerp(Q0[1],u),P0[0].lerp(P0[1],v)],r*.5,'alu',4)
def normals(P):
    o=[]
    for i in range(len(P)):
        a,b=Vector(P[max(0,i-1)]),Vector(P[min(len(P)-1,i+1)]);d=(b-a).normalized();n=Vector((d.y,-d.x));q=Vector(P[i])-Vector(P[i-1]) if 0<i<len(P)-1 else None
        if q:e=Vector((q.normalized().y,-q.normalized().x));n=n/max(.5,n.dot(e))
        o.append(n)
    return o
def band(P,N,rows,m,close=False):  # cloth or boards along a line; rows: (outwards, height)
    k=len(rows);V=[(p[0]+n.x*d,p[1]+n.y*d,z) for p,n in zip(P,N) for d,z in rows];reg(new('band',V,[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(len(P)-1) for j in range(k-1)]),m,smooth=False)
def windows(P,z1,lean,sill=.42,bars=(.5,),frames=2,lining='ash',fine=True):  # P runs with the outside on its right hand
    N=normals(P);at=lambda i,t:Vector((P[i][0]+N[i].x*(lean*t+.06),P[i][1]+N[i].y*(lean*t+.06),sill+(z1-sill)*t))
    band(P,N,[(.06,-.12),(.06,sill)],'cream3');band(P,N,[(0,sill),(0,0)],lining);tube([Vector((p[0]+n.x*.03,p[1]+n.y*.03,sill+.015)) for p,n in zip(P,N)],.045,'smoked',6)
    for i in range(len(P)):
        if frames and i%frames==0 and 0<i<len(P)-1:q=at(i,1)-at(i,0);girder(at(i,0),at(i,1),-Vector((N[i].x,N[i].y,0)).normalized()*.17,.13,r=.016)
        else:tube([at(i,0),at(i,1)],.022,'alu',5)
    for t in(0.,)+tuple(bars)+(1.,):tube([at(i,t) for i in range(len(P))],.022 if t<1 else .035,'alu',5)
    return [at(i,1) for i in range(len(P))]
def ends(half,y):h=half(y);return h if isinstance(h,tuple) else(-h,h)
def ceiling(ys,half,zc,ze,sag=.10,sub=4):  # canvas between cross girders at ys; half: half the width at a place
    V=[];Y_=[a+(b-a)*k/sub for a,b in zip(ys,ys[1:]) for k in range(sub)]+[ys[-1]];nx=20
    for j,y in enumerate(Y_):
        l,h=ends(half,y);dip=sag*sin(pi*(j%sub)/sub)
        for i in range(nx+1):u=2*i/nx-1;V.append((l+(h-l)*(u+1)/2,y,ze+(zc-ze)*(1-u*u)-dip*(1-u**6)))
    reg(new('ceiling',V,[(j*(nx+1)+i,(j+1)*(nx+1)+i,(j+1)*(nx+1)+i+1,j*(nx+1)+i+1) for j in range(len(Y_)-1) for i in range(nx)]),'sail')
def crossgirders(ys,half,zc,ze,d=.34):
    for y in ys:
        l,h=ends(half,y);P_=[Vector((l+(h-l)*(u+1)/2,y,ze+(zc-ze)*(1-u*u)-.03)) for u in np.linspace(-1,1,9)]
        for a,b in zip(P_,P_[1:]):girder(a,b,(0,0,-d),.24,k=max(2,round((b-a).length/.40)),r=.018)
def board_wall(y,out,m=None,door=.74,h=2.2,z1=1.05,side=1):  # a cross wall: canvas on thin posts, ash boards to waist height; side: which face carries the boards (1 looks to the bow)
    wallh(Tr(0,y,0),out,[(-door,0),(door,0),(door,h-.18),(door-.18,h),(-door+.18,h),(-door,h-.18)],(0,1.1),'sail',.05)
    top=max(p[1] for p in out)
    for s_ in(-1,1):
        x1=max(s_*p[0] for p in out if p[1]<.1)
        f=y+(.055 if side>0 else -.02);B_(I4,min(s_*(door+.05),s_*x1),max(s_*(door+.05),s_*x1),f-.012,f+.012,0,z1,'ash',bev=0);tube([(s_*(door+.05),f,z1),(s_*x1,f,z1)],.022,'smoked',5)
        for x in np.arange(door+.75,x1,.95):tube([(s_*x,f+.01*side,z1),(s_*x,f+.01*side,top-.3)],.018,'alu',4)
    for f in(y-.02,y+.07):tube([(-door-.03,f,0),(-door-.03,f,h-.17),(-door+.17,f,h+.03),(door-.17,f,h+.03),(door+.03,f,h-.17),(door+.03,f,0)],.035,'brass',6)
# ---------------------------------------------------------------- where each room stands along the ship
DIN,GAR,LOB=-16.2,-30.2,-29.0
FR=['din']
def WP(s,t,z=0):
    if FR[0]=='din':return Vector((t,DIN-(s-7.5),z))
    if FR[0]=='gar':return Vector((-t,GAR+(s+7.5),z))
    return Vector((6.5+(s-19),LOB+t,z))  # the shell, moored on the starboard side
ANG=dict(din=-90,gar=90,shell=0)
def WM(s,t,z=0,rot=0):return Matrix.Translation(WP(s,t,z))@Rz(ANG[FR[0]]+rot)
def moved(f,d):
    k=len(OBJ);f();bpy.context.view_layer.update()
    for o in OBJ[k:]:o.matrix_world=Matrix.Translation(d)@o.matrix_world
FD=-1.05;LOOK=(0,5.6,0)     # the foredeck lies five steps lower, so nobody at the table looks at planks; the lookout stands up on the stem, above the bulwark
# ---------------- the great hall: glass from knee to eaves on both sides and round the bow
EAVE,LEAN=5.35,1.15;HF=4.4   # where the bow curve begins
sup=lambda v,e:math.copysign(abs(v)**e,v)
bowc=[(W*sup(cos(t),.72),HF+(Y1+.35-HF)*sup(sin(t),.72)) for t in np.linspace(0,pi,15)];_c=[p for p in bowc if abs(p[0])>1.3]
SIDEY=np.linspace(-9.9,HF,10);RIGHT=[(W,float(y)) for y in SIDEY[:-1]]+[p for p in _c if p[0]>0]+[(1.15,Y1+.35)];LEFT=[(-1.15,Y1+.35)]+[p for p in _c if p[0]<0]+[(-W,float(y)) for y in SIDEY[:-1][::-1]]
def hhalf(y):return W+LEAN if y<HF else max(1.3,(W+LEAN)*(max(0,1-((y-HF)/(Y1+.35+LEAN-HF))**2.78))**.36)
NOSET=[]
def hall():
    pts=[(-W,Y0-.2),(W,Y0-.2),(W,HF)]+bowc[1:-1]+[(-W,HF)];slab(pts,-.14,0,'enc',0)
    slab(ring_o(3.5),0,.012,'velvet',0);slab(ring_o(3.3),0,.016,'creamc' if 'creamc' in MATS else 'canvas',0);slab(ring_o(3.2),0,.02,'velvet',0)
    a=windows(RIGHT[::1],EAVE,LEAN,bars=(.36,.70));b=windows(LEFT,EAVE,LEAN,bars=(.36,.70));tube([a[-1],b[0]],.035,'alu',5)
    for q in(a,b):  # over the way out to the foredeck
        e=q[-1] if q is a else q[0];x=e.x/abs(e.x)*1.15;tube([(x,Y1+.41,0),e],.04,'alu',6)
    tube([(-1.15,Y1+.41+LEAN*.36,2.2+.0),(1.15,Y1+.41+LEAN*.36,2.2)],.03,'alu',5)
    ys=list(np.linspace(-9.95,Y1+.35+LEAN,9));ceiling(ys,hhalf,6.25,EAVE);crossgirders(ys[1:-1],hhalf,6.25,EAVE,.40)
    for x in(-3.1,0,3.1):girder((x,-9.9,6.25-.95*(x/8.6)**2-.05),(x,Y1-.6,6.25-.95*(x/8.6)**2-.05),(0,0,-.26),.20,r=.015)
    B_(I4,-W-LEAN,W+LEAN,Y0-.10,Y0-.05,3.3,6.3,'sail',bev=0);[tube([(x,Y0-.03,3.3),(x,Y0-.03,6.0)],.02,'alu',4) for x in np.arange(-7.6,7.7,1.27)];[tube([(-W-.6,Y0-.03,z),(W+.6,Y0-.03,z)],.02,'alu',4) for z in(4.35,)]
    k=len(OBJ);dinner('smoked','iron',seat='',wood='ebony')
    for o in OBJ[k:]:  # dinner is served in its own room: no places on the war table
        if o.data.materials and o.data.materials[0].name in('china','wine','steel'):o.hide_render=True;NOSET.append(o)
    for x,y in((-2.0,-.8),(2.0,-.8),(0,2.2)):globe(x,y,3.3,.15,top=6.0);light((x,y,3.1),30,(1,.80,.52),.3)
    for x,y,h in((-6.2,6.2,1.9),(6.2,6.2,2.2),(6.5,-1.6,1.7),(-6.5,-3.4,1.6)):palm(x,y,h,13,1.25,int(x+9),.3);tub_(x,y,.36,.48);leafy(x,y,.45,7,.5,.09,.2,int(h*10),'leaf2')
    M=Tr(-5.75,3.6,0)@Rz(66)@Matrix.Scale(.68,4);B_(M,-1.5,1.5,.05,.13,.82,3.62,'smoked',bev=0);board([tuple(M@Vector(p)) for p in((-1.42,.045,.90),(1.42,.045,.90),(1.42,.045,3.52),(-1.42,.045,3.52))]);[put(tube([(x,.10,0),(x,.10,3.62)],.05,'smoked',7),M) for x in(-1.2,1.2)];put(tube([(0,.10,3.4),(0,1.3,0)],.04,'smoked',6),M)
# ---------------- the smaller rooms: the same in small
RE,RL,RC=3.75,.72,4.10
WX=7.30;OUTD=[(-WS,0),(WX,0),(WX+RL,RE),(WX*.6,RC+.12),(-WS*.4,RC+.12),(-WS-RL,RE)]  # the dining room reaches out to the very edge of the ship on the starboard side: from the long table one looks straight down on the war
WAY=(12.55,14.65)  # the way from the garden to the bathing basket
def wing(sg,n=7):
    y=lambda s:WP(sg*s,0).y;a,b=max(y(7.5),y(19)),min(y(7.5),y(19));Y_=[float(q) for q in np.linspace(a,b,9)];g=[y(q) for q in WAY] if sg<0 else None
    R_=WX if sg>0 else WS;B_(I4,-WS-.06,R_+.06,b,a,-.14,-.001,'cream3',bev=0);windows([(R_,q) for q in Y_[::-1]],RE,RL,sill=.30 if sg>0 else .42)
    if g:lo,hi=min(g),max(g);windows([(-WS,q) for q in Y_ if q>hi+.3]+[(-WS,hi)],RE,RL);windows([(-WS,lo)]+[(-WS,q) for q in Y_ if q<lo-.3],RE,RL);tube([(-WS-RL-.06,hi,RE),(-WS-RL-.06,lo,RE)],.035,'alu',5)
    else:windows([(-WS,q) for q in Y_],RE,RL)
    h=lambda q:(-WS-RL-.06,R_+RL+.06);ys=[a+.0-(a-b)*k/6 for k in range(7)];zc=RC+(.15 if sg>0 else 0);ceiling(ys,h,zc,RE,.08);crossgirders(ys[1:-1],h,zc,RE,.28)
    out=OUTD if sg>0 else [(-WS,0),(WS,0),(WS+RL,RE),(WS*.5,RC-.02),(-WS*.5,RC-.02),(-WS-RL,RE)];board_wall(y(19)-(.05 if sg<0 else 0),out,side=1)
    return WM(sg*19.,0)@Rz(90 if sg<0 else -90)
def tub():  # a bathing basket on cables, open to everyone's eyes
    c=WM(-13.6,8.6);R=2.75;L_(c,spl([(0,-1.55),(1.2,-1.45),(2.2,-.95),(2.72,-.25),(2.80,0)],4),'cream3',40);L_(c,[(2.80,-.06),(2.80,.02),(0,.02)],'ash',40);L_(c,fillet([(1.74,.02),(1.74,.60),(2.02,.63),(2.08,.56),(2.06,.02)],.04),'copper',44);[L_(c,[(2.06,z-.03),(2.10,z-.03),(2.10,z+.03),(2.06,z+.03)],'brass',44) for z in(.14,.44)];L_(c,[(1.75,.46),(0,.46)],'pooll',40)
    for k in range(12):a=2*pi*k/12;put(tube([(r_*cos(a),r_*sin(a),z-.0) for r_,z in spl([(.1,-1.56),(1.2,-1.46),(2.2,-.96),(2.73,-.25),(2.81,0)],2)],.022,'alu',4),c)
    a0,a1=rad(-90-20),rad(-90+20);A=np.linspace(a1,a0+2*pi,31);put(tube([(2.72*cos(a),2.72*sin(a),1.0) for a in A],.04,'smoked',6),c);[put(tube([(2.72*cos(a),2.72*sin(a),0),(2.72*cos(a),2.72*sin(a),1.0)],.014,'alu',4),c) for a in A[::2]];put(tube([(2.72*cos(a),2.72*sin(a),.5) for a in A],.010,'alu',4),c)
    p=c@Vector((0,0,4.6))
    for k in range(6):a=2*pi*(k+.5)/6;put(tube([(2.74*cos(a),2.74*sin(a),0),(2.05*cos(a),2.05*sin(a),2.75),(0,0,4.6)],.020,'steel',5),c)
    L_(c,[(2.35,2.62),(2.32,2.66),(1.2,3.05),(.05,3.35)],'sail',18);put(tube([(2.35*cos(a),2.35*sin(a),2.63) for a in np.linspace(0,2*pi,19)],.022,'alu',5),c);TUBTOP.append(p)
    strip(-14.4,-12.8,WS,5.95,-.12,.0,'smoked',4)
    put(tube([(2.45,-1.0,0),(2.45,-1.0,1.35),(2.25,-.9,1.5)],.03,'brass',6),c);L_(c@Tr(2.23,-.89,1.22),[(0,.22),(.04,.2),(.07,.1),(.13,0)],'brass',14)
TUBTOP=[]
def bath():  # the deaf old men's bathhouse, round the stern: copper tub, boards, canvas, and windows above their heads
    y0=GAR-11.62;c=WP(-24,0).y;R=4.1;P_=[(R*cos(t),c+R*sin(t)) for t in np.linspace(-pi,0,19)];P_=[(-R,float(q)) for q in np.linspace(y0,c,5)[:-1]]+P_+[(R,float(q)) for q in np.linspace(c,y0,5)[1:]]
    fl=[(-R,y0),*[p for p in P_[4:-4]],(R,y0)];slab(fl,-.14,0,'deckp',0);windows(P_,RE,RL,sill=1.25,bars=(.5,),lining='zellp')
    h=lambda y:(R+RL+.06)*(1 if y>c else max(.02,1-((c-y)/(R+RL+.1))**2)**.5);ys=[y0-(y0-(c-R-RL))*k/6 for k in range(7)];ceiling(ys,h,RC,RE,.08);crossgirders(ys[1:-1],h,RC,RE,.28)
    B_(I4,.78,R,y0-.03,y0-.005,0,1.25,'zellp',bev=0);B_(I4,-R,-.78,y0-.03,y0-.005,0,1.25,'zellp',bev=0)
    M=WM(-24,0);T=M@Tr(-.2,.1,0);L_(T,fillet([(1.72,.0),(1.78,.35),(1.80,.72),(1.62,.76),(1.58,.70),(1.56,.02)],.05),'copper',48);[L_(T,[(1.78,z-.035),(1.835,z-.03),(1.835,z+.03),(1.78,z+.035)],'brass',48) for z in(.16,.52)];L_(T,[(1.60,.56),(0,.56)],'pooll',44)
    for z in(.36,.42):put(arc(3.18,3.80,rad(105),rad(285),z,z+.045,'ash',.01,n=30,seg=1),M@Rz(-60)) if z>.4 else None
    [tube([M@Rz(-60)@Vector((*P(3.3,rad(q)),0)),M@Rz(-60)@Vector((*P(3.3,rad(q)),.42))],.025,'alu',5) for q in range(108,286,22)]
    D=WM(-19.10,0)@Rz(90)
    e=WP(-20,0,1.7)
    def m(k,x,y,z,a,look=True):man(k,M@Tr(x,y,z)@Rz(a),e if look else None)
    m('bench',-.6,-3.25,.0,5);m('bench',-3.3,-.75,.0,-70);m('bench',-2.9,1.7,.0,-115);m('bath',-.9,.55,.40,-110);m('bath',.35,.95,.40,-190);m('shower',2.6,-2.6,0,30)
    light(tuple(M@Vector((0,0,3.0))),120,(1,.82,.58),.6);lamp(tuple(M@Vector((1.9,2.0,2.8))),20,3.9);tube([M@Vector((-.2+1.3,1.4,3.9)),M@Vector((1.1,1.4,1.9)),M@Vector((.9,1.2,1.55))],.05,'copper',7)
mat('zellp',(.06,.20,.15),.45)
hall();gallery();vault();moved(prow,LOOK)
FR[0]='din';dining();FR[0]='gar';BATHEYE=WP(-20.4,0,1.7);west();tub();bath();M=WM(-24,0);D=M@Rz(0);_s=M@Tr(0,0,0)
FR[0]='shell';shell();FR[0]='gar'
light((0,2,5.4),40,(1,.86,.66),1.)
def wallsign(M,x,y,z):  # flat against the round wall, turned to the middle of the room
    n=Vector((-x,-y,0)).normalized();u=Vector((0,0,1));e=u.cross(n);sign(M@Matrix(((e.x,0,n.x,x),(e.y,0,n.y,y),(0,1,0,z),(0,0,0,1))))
sign(Tr(2.45,GAR-11.70,2.0)@Rx(90)@Matrix.Scale(1.25,4))
[o.data.set_sharp_from_angle(angle=.6) for o in OBJ if o.data.materials and o.data.materials[0].name in('scope','scopec')]
# ---------------------------------------------------------------- the liner's body: a light riveted shell, cream above, green below, a gold line between
BOWY,STY=27.6,-51.4;HB=8.15
def wd(y):  # half the breadth of the deck
    if y>9.6:return HB*(1-((y-9.6)/(BOWY-9.6))**1.75)**.95 if y<BOWY else 0
    if y<-37:return HB*(1-((-37-y)/(-37-STY))**2.6)**.5 if y>STY else 0
    return HB
YS=np.array(sorted(set(np.round(np.concatenate([np.linspace(STY,-37,22),np.linspace(-37,9.6,24),BOWY-(BOWY-9.6)*np.linspace(1,0,26)**1.4]),3))))
def sheer(y):return 0.
def bodyrows(rows,m):  # rows: (share of the breadth, height below the deck) from top to bottom
    V=[];n=len(YS);k=len(rows)
    for y in YS:
        e=max(0,(y-9.6)/(BOWY-9.6));f=max(0,(-37-y)/(-37-STY));d=1-.35*e**2-.45*f**2
        for u,z in rows:
            zz=z*(d if z<-.8 else 1);rk=(-zz)*.55*e**3;V.append((wd(y)*u*(1-.30*e*(1-u)),0,0,y,zz,rk))
    out=[]
    for s in(-1,1):
        P_=[(s*a,y-rk+(.35*-zz if y<-49 else 0),zz) for a,_,_,y,zz,rk in V];F=[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(n-1) for j in range(k-1)];out.append(reg(new('body',P_,F if s>0 else [q[::-1] for q in F]),m))
    return out
def notch(o):  # the bow sheer strake is left out where the lower foredeck lies behind it? no: it stays as the bulwark
    return o
bodyrows([(1.0,.0),(1.0,-.75)],'cream3');bodyrows([(1.0,-.75),(.93,-1.35),(.74,-1.85),(.42,-2.12),(0,-2.2)],'keel')
def ringat(z,out=.03,y0=STY,y1=BOWY):
    e=[(y,max(0,(y-9.6)/(BOWY-9.6))) for y in YS if y0<=y<=y1];return [Vector(((wd(y)+out)*1.012,y-(-z)*.55*q**3,z)) for y,q in e]
for z,r,m in((-.02,.06,'smoked'),(-.75,.04,'goldp')):
    P_=ringat(z);tube(P_,r,m,6);tube([Vector((-p.x,p.y,p.z)) for p in P_],r,m,6)
for y in np.arange(-50,25,1.7):  # the frames show through the cloth
    for s in(-1,1):e=max(0,(y-9.6)/(BOWY-9.6));tube([(s*(wd(y)+.012),y,0),(s*(wd(y)+.012),y-.75*.55*e**3,-.75)],.018,'alu',4)
for y in(2,-37):L_(Tr(0,y,-2.55)@Matrix.Diagonal((1,1.5,.62,1)),[(sin(t)*1.0,-cos(t)*1.0) for t in np.linspace(0,pi,9)],'leather',20)  # air bags to land on
# ---- decks
def deckpoly(y0,y1,inset=.0,n=60):Y_=[y for y in np.linspace(y0,y1,n)];return [(wd(y)-inset,y) for y in Y_]+[(-(wd(y)-inset),y) for y in Y_[::-1]]
slab(deckpoly(STY+.02,-10.2,.02),-.16,-.02,'deckp',0);slab(deckpoly(9.0,BOWY-1.3,.10),FD-.12,FD,'deckp',0)
for s in(-1,1):slab([(s*7.4,-10.3),(s*(HB-.02),-10.3),(s*(HB-.02),10.3),(s*7.4,10.3)][::s],-.16,-.02,'deckp',0)
_fw=[(p[0]*1.012,p[1]+.03) for p in bowc];band(_fw,normals(_fw),[(0,-.13),(0,FD)],'cream3')
slab([(-1.5,9.9),(1.5,9.9),(1.5,10.6),(-1.5,10.6)],-.10,-.004,'ash',0)
for i in range(6):B_(I4,-1.5,1.5,10.55+.30*i,10.87+.30*i,FD,FD*(i+1)/6.,'smoked' if i%1==0 else 'deckp',bev=0)
[tube([(s*1.5,10.55,.98),(s*1.5,12.35,FD+.98)],.035,'brass',7) for s in(-1,1)];[tube([(s*1.5,y,z),(s*1.5,y,z+1.0)],.016,'white2',5) for s in(-1,1) for y,z in((10.55,-.02),(11.45,-.52),(12.35,FD))]
P_=[p for p in ringat(-.02,-.06,10.2,BOWY-.4)];  # the bulwark is the sheer strake itself; a rail runs on top of it
for s in(-1,1):rail([Vector((s*p.x,p.y,-.02)) for p in P_ if p.y<BOWY-1.6],h=.42,gap=1.0)
for i in range(5):B_(I4,-1.05,1.05,19.7-.30*i-.32,19.7-.30*i,FD,FD*(i)/5.-.012,'ash',bev=0)
for s in(-1,1):tube([(s*1.05,19.6,.98),(s*1.05,18.1,FD+.98)],.03,'brass',7);[tube([(s*1.05,y,z),(s*1.05,y,z+.98)],.016,'white2',5) for y,z in((18.1,FD),(18.9,-.5),(19.6,0))]
# foredeck: bell, skylight, coiled ropes, benches
for s in(-1,1):
    for k in range(3):put(tube([((.42-.09*k)*cos(a),(.42-.09*k)*sin(a),.05+.07*k) for a in np.linspace(0,2*pi,21)],.045,'rope',6),Tr(s*3.6,17.6,FD))
    M=At(s*4.6,13.2,FD,s*-64);[B_(M,-1.0,1.0,-.22+.15*i,-.10+.15*i,.42,.46,'deckp',bev=0) for i in range(3)];[B_(M,-1.0,1.0,-.30,-.27,.55+.17*i,.67+.17*i,'deckp',bev=0) for i in range(2)];[put(tube([(x,.2,0),(x,.2,.43),(x,-.27,.43),(x,-.32,.92)],.025,'iron',5),M) for x in(-.85,.85)]
# ---- promenades: rails, deck chairs, lifeboats
def deckrail(y0,y1,s,skip=()):
    Y_=[y for y in np.arange(y0,y1+.01,1.5)];run=[]
    for y in Y_+[None]:
        if y is None or any(a<y<b for a,b in skip):
            if len(run)>1:rail(run,'smoked',gap=.5)
            run=[]
        else:run.append(Vector((s*(wd(y)-.10),y,-.02)))
deckrail(-50.2,-10.7,-1,[(-40.2,-32.4)]);deckrail(-50.2,-10.7,1,[(-30.9,-15.4)])
def deckchair(M,m='canvas'):
    for s in(-.30,.30):put(tube([(s,.75,.02),(s,-.62,.98)],.022,'smoked',5),M);put(tube([(s,-.45,.02),(s,.42,.50)],.022,'smoked',5),M);put(tube([(s*1.12,-.42,.62),(s*1.12,.35,.60)],.026,'smoked',5),M)
    pr=spl([(.0,.0),(.18,-.16),(.40,-.17),(.75,.02),(1.35,.56)],4);V=[];R_=[(.62-t,.36+z) for t,z in pr]
    for y,z in R_:V+=[(-.29,y,z),(.29,y,z)]
    put(reg(new('sling',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(R_)-1)]),m),M)
def boat(M,L=5.0,B=1.45,H=.85):  # a lifeboat, clinker built, with a canvas cover
    n=18;V=[];k=9
    for i in range(n+1):
        u=-1+2*i/n;w=B/2*(1-abs(u)**2.6)**.7 if abs(u)<1 else 0;d=H*(1-.35*abs(u)**4);sh=.16*u*u
        for j in range(k):a=pi*j/(k-1);V.append((L/2*u*(1-.05*sin(a)),w*cos(a),sh-d*sin(a)**.75+0))
    F=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(n) for j in range(k-1)];put(reg(new('boat',V,F),'white2'),M)
    V=[]
    for i in range(n+1):
        u=-1+2*i/n;w=B/2*(1-abs(u)**2.6)**.7 if abs(u)<1 else 0;sh=.16*u*u
        for t in np.linspace(-1,1,7):V.append((L/2*u,w*t*1.03,sh+.02+.26*(1-abs(t))*(1-abs(u)**3)))
    put(reg(new('cover',V,[(i*7+j,(i+1)*7+j,(i+1)*7+j+1,i*7+j+1) for i in range(n) for j in range(6)]),'keel'),M)
    for s in(-1,1):put(tube([(L/2*u,s*(B/2*(1-abs(u)**2.6)**.7+.02),.16*u*u) for u in np.linspace(-.99,.99,17)],.035,'smoked',5),M)
def davits(x,y,s,L=5.0):
    for d in(-1.7,1.7):
        tube([(x,y+d,-.02),(x,y+d,1.9),(x+s*.12,y+d,2.6),(x+s*.6,y+d,3.05),(x+s*1.25,y+d,3.05)],.06,'white2',7);tube([(x+s*1.22,y+d,3.05),(x+s*1.22,y+d,1.75)],.014,'rope',4)
    boat(Tr(x+s*1.22,y,1.62)@Rz(90),L)
for s,Y_ in((-1,(-17.6,-18.7,-24.0,-25.1)),(1,(-32.6,-33.7,-39.6,-40.7))):
    for i,y in enumerate(Y_):deckchair(At(s*5.5,y,-.02,-s*90),('canvas','rosef','canvas','teal2')[i%4])
# ---------------------------------------------------------------- the two deckhouses and the trunks up to the hull, dressed as funnels
G=3.3
def bwin(x,y,z,s,w=.62,h=.95):  # a round-topped cabin window on a wall that faces x
    M=Tr(x,y,z)@Rz(-90*s)@Rx(90);p=[(-w/2,0),(w/2,0),(w/2,h-w/2)]+[(w/2*cos(t),h-w/2+w/2*sin(t)) for t in np.linspace(0,pi,9)[1:-1]]+[(-w/2,h-w/2)];put(slab(p,-.01,.02,'win2',0),M);put(tube([(a,b,.03) for a,b in p+[p[0]]],.035,'brass',5),M)
B_(I4,-7.35,-6.78,-15.9,-10.4,-.02,G-.12,'cream3',bev=0);B_(I4,-7.35,-.78,-15.9,-15.4,-.02,G-.12,'cream3',bev=0);B_(I4,1.55,7.35,-15.9,-10.4,-.02,G-.12,'cream3',bev=0)
B_(I4,-7.7,7.7,-16.1,-10.15,G-.14,G,'deckp',bev=0);B_(I4,-7.78,7.78,-16.18,-10.12,G-.20,G-.13,'cream3',bev=0)
[bwin(s*7.36,y,1.05,s) for s in(-1,1) for y in np.arange(-15.2,-10.6,1.12)]
B_(I4,-.78,1.55,-16.0,-10.2,.0,.012,'velvet',bev=0);B_(I4,1.50,1.55,-15.6,-10.6,0,G-.2,'oak2',bev=0);B_(I4,-.82,-.76,-15.6,-10.6,0,G-.2,'oak2',bev=0)
[tube([(x,-10.3,z),(x,-15.7,z)],.03,'brass',5) for x in(1.47,-.74) for z in(.95,)];lamp((.4,-13,2.55),36,G-.2)
_o=[(-WS,0),(WS,0),(WS+RL,RE),(WS*.5,RC-.02),(-WS*.5,RC-.02),(-WS-RL,RE)];board_wall(DIN+.0,OUTD,side=-1);board_wall(GAR+.05,_o,side=-1)
L1,L0=DIN-11.5-.45,GAR+.20  # the lobby between dining room and garden, with a door to either side
B_(I4,-4.3,4.3,L0,L1,-.02,.012,'enc',bev=0);B_(I4,-4.35,4.35,L0-.02,L1+.05,RE,RE+.06,'sail',bev=0);[B_(I4,min(s*4.1,s*4.35),max(s*4.1,s*4.35),L0-.02,L1+.05,2.4,RE+.05,'cream3',bev=0) for s in(-1,1)]
[tube([(s*4.25,y,0),(s*4.25,y,3.0)],.09,'white2',7) for s in(-1,1) for y in(L0+.1,L1-.05)];lamp((0,LOB,2.5),40,RE)
B_(I4,4.3,6.6,LOB-.8,LOB+.8,-.02,.012,'velvet',bev=0)
RAKE=.13;_up=len(OBJ)
HZC,HR,HL,HY=22.0,15.4,206.,-52.   # the hull: height of its middle line, radius, length, middle
prof=[(0,-.5),(.15,-.496),(.36,-.47),(.60,-.42),(.80,-.35),(.94,-.24),(1,-.10),(1,.06),(.95,.18),(.82,.29),(.60,.385),(.34,.455),(.10,.494),(0,.5)]  # nose at -.5
hs=spl([(r*HR,q*HL) for r,q in prof],8);HM=Tr(0,HY,HZC)@Rx(90);hr=lambda Y:float(np.interp(HY-Y,[q[1] for q in hs],[q[0] for q in hs]))
VOL=sum(pi*((a[0]+b[0])/2)**2*(b[1]-a[1]) for a,b in zip(hs,hs[1:]));print('HULL m3',round(VOL),'gross hydrogen lift, tonnes at sea level',round(VOL*1.12/1000))
NS=28;V=[];F=[];FG=[];K_=len(hs)
for r,q in hs:  # a many-sided hull: the cloth is stretched flat between the long girders
    for i in range(NS):a=2*pi*(i+.5)/NS;V.append(HM@Vector((r*sin(a),r*cos(a),q)))
for j in range(K_-1):
    for i in range(NS):
        f=(j*NS+i,(j+1)*NS+i,(j+1)*NS+(i+1)%NS,j*NS+(i+1)%NS);(FG if False else F).append(f)
def hullpart(name,F,m):
    o=new(name,V,F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);[bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces];bm.to_mesh(o.data);bm.free();return reg(o,m,smooth=False)
_nf=[f for f in F if min(V[i].y for i in f)>49.7];ENVN=hullpart('envn',_nf,'hullc');hullpart('env',[f for f in F if f not in set(_nf)],'hullc')
hp_=lambda a,Y,d=.03:Vector(((hr(Y)+d)*sin(a),Y,HZC-(hr(Y)+d)*cos(a)))  # a: from the keel, round to starboard
for i in range(NS):
    a=2*pi*(i+.5)/NS;_tube([HM@Vector((r*sin(a)*1.001,r*cos(a)*1.001,q)) for r,q in hs[6:-1:2]],.045,'cream3',4)
for y in np.arange(HY+HL/2-6,HY-HL/2+8,-9.2):_tube([hp_(2*pi*(k+.5)/NS,y,.02) for k in range(NS+1)],.055,'cream3',4)
BANDS=len(OBJ)
for s in(-1,1):  # the liner's line along the hull: a green band edged in gold
    Y_=np.linspace(HY+HL*.485,HY-HL*.40,70);A0,A1=s*(1.5*2*pi/NS+2*pi*.0),0
    a0,a1=[2*pi*(k+.5)/NS for k in(4,5)];V_b=[hp_(s*a,y,.05) for y in Y_ for a in(a0,a1)];reg(new('band',V_b,[(2*i,2*i+1,2*i+3,2*i+2) if s>0 else (2*i,2*i+2,2*i+3,2*i+1) for i in range(len(Y_)-1)]),'hullg',smooth=False);[_tube([hp_(s*a,y,.06) for y in Y_],.10,'goldp',4) for a in(a0,a1)]
NOSECAP=len(OBJ);BANDO=OBJ[BANDS:NOSECAP];L_(Tr(0,HY+HL/2-1.2,HZC)@Rx(-90),[(hr(HY+HL/2-1.2-d)+.10,-d) for d in(4.2,3.4,2.6,1.8,1.1,.5,.0,-.5,-.8,-1.0,-1.1,-1.16)]+[(0,1.26)],'goldp',40)  ;CAPO=OBJ[NOSECAP:]   # the brass nose cap with its mooring ring
for i in range(4):  # fins in two parts, each with its rudder
    s=15.;M=Tr(0,HY-HL*.385,HZC)@Ry(90*i);V=[(-.35,s*.95,HR*.55),(-.35,-s*.45,HR*.18),(-.35,-s*.45,HR*1.22),(-.35,-s*.05,HR*1.28)];V+=[(-a,b,c) for a,b,c in V];put(reg(new('fin',V,[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4)]),'hullc',smooth=False),M)
    V=[(-.25,-s*.49,HR*.22),(-.25,-s*.80,HR*.30),(-.25,-s*.80,HR*1.10),(-.25,-s*.49,HR*1.20)];V+=[(-a,b,c) for a,b,c in V];put(reg(new('rud',V,[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4)]),'hullg',smooth=False),M)
JOINI=len(OBJ)
# ---- the cloth that joins the rooms to the hull: wide over the hall, narrow behind it, closed over the stern
smo=lambda t:(lambda q:q*q*(3-2*q))(max(0,min(1,t)))
def eave(y,s=1):
    if s>0 and -27.75<y<-10:q=smo((-10-y)/6.);return W+LEAN+.10+(WX+RL+.14-W-LEAN-.10)*q,EAVE+.03+(RE-EAVE)*q
    if y>=-10:return hhalf(y)+.10,EAVE+.03
    q=smo((-10-y)/6.6);x,z=W+LEAN+.10+(WS+RL+.16-W-LEAN-.10)*q,EAVE+.03+(RE-EAVE)*q
    if y<-46.7:x*=max(.0,1-((-46.7-y)/(4.1+RL+.08))**2)**.5
    return x,z
_Y=[float(v) for v in np.concatenate([Y1+.35+LEAN-.02-(Y1+.35+LEAN-HF)*(np.linspace(0,1,14)**1.8),sorted([*np.linspace(HF,-46.7,36)[1:],-27.74,-27.78],reverse=True),-46.7-(4.1+RL+.08)*np.sin(np.linspace(0,pi/2,10))[1:]])]
hzz=lambda x,y:HZC-sqrt_(max(1,hr(y)**2-x*x))
_JF=[]
for s in(-1,1):
    V=[];k=7
    for y in _Y:
        x,z=eave(y,s);xt=min(x*.86,6.6);zt=max(hzz(xt,y)+.35,z+.5)
        for j in range(k):t=j/(k-1);V.append((s*(x+(xt-x)*t-.0*sin(pi*t)),y+(0 if y<6 else -1.6*t*(y-6)/5.),z+(zt-z)*(t**1.25)))
    F=[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(len(_Y)-1) for j in range(k-1)];reg(new('join',V,F if s<0 else [q[::-1] for q in F]),'hullc')
    _JF.append(V[:k])
    for i in range(0,len(_Y),2):tube([Vector(V[i*k+j])+Vector((s*.02,0,-.01)) for j in range(k)],.022,'alu',4)
    tube([V[i*k] for i in range(len(_Y))],.05,'goldp',5)
reg(new('join',_JF[0]+_JF[1],[(j,j+1,8+j,7+j) for j in range(6)]),'hullc');tube([_JF[0][0],_JF[1][0]],.05,'goldp',5)
# ---- what carries the weight besides: lattice struts and wire stays, like a liner's shrouds
def strut(p,q,w=.30,k=12,r=.045):
    p,q=Vector(p),Vector(q);d=(q-p).normalized();a=d.cross(Vector((0,1,0))).normalized()*w/2;b=d.cross(a).normalized()*w/2;C_=[a+b,a-b,-a-b,-a+b];[tube([p+c*.3,p.lerp(q,.12)+c,p.lerp(q,.88)+c,q+c*.3],r,'white2',5) for c in C_]
    for i in range(k):
        u,v=.12+.76*i/k,.12+.76*(i+1)/k
        for j in range(4):c0,c1=C_[j],C_[(j+1)%4];tube([p.lerp(q,u)+(c0 if i%2 else c1),p.lerp(q,v)+(c1 if i%2 else c0)],r*.55,'white2',4)
KEEL=lambda s,y,a=.62:hp_(s*a,y,-.25)
for y in(-12.5,-19.5,-26.0,-33.0,-40.0,-46.5):  # light struts in pairs hold the outer edge of the promenade
    for s in(-1,1):
        if s>0 and -28<y<-16:continue
        for d in(-1.4,1.4):tube([(s*(wd(y)-.07),y,.0),KEEL(s,y+d,.66)],.045,'alu',6)
for s in(-1,1):
    for y,yy in((13.0,12.0),(17.2,19.0),(22.4,26.5)):tube([(s*(wd(y)-.07),y,.0),KEEL(s,yy,.42 if y>14 else .56)],.040,'alu',6)
    for y in(12.9,16.9):tube([(s*(wd(y)-.07),y,.0),KEEL(s,y+6.5,.45)],.014,'steel',4)
p=TUBTOP[0];[tube([p,hp_(-a,p.y+d,-.1)],.03,'steel',5) for a,d in((.72,-2.2),(.72,2.2),(.40,0))]  # the bathing basket hangs from the hull
# the padded car on the starboard side: a drum of cloth over frames, slung from the hull
_c=Vector((6.5+4.2,LOB,0));_R=2.78
pr=[(0,-1.25),(1.3,-1.15),(2.2,-.80),(_R-.05,-.25),(_R,.3),(_R,2.9),(_R-.2,3.45),(1.7,4.15),(.8,4.45),(0,4.5)];pr=pr[:5]+[(_R,z) for z in np.linspace(.3,2.9,11)[1:-1]]+pr[5:];nn=64;V=[];F=[]
for q,z in pr:
    for i in range(nn):a=2*pi*i/nn;V.append(_c+Vector((q*sin(a),q*cos(a),z)))
for j in range(len(pr)-1):
    for i in range(nn):
        a=(i+.5)*2*pi/nn;z=(pr[j][1]+pr[j+1][1])/2;da=min(a,2*pi-a)*_R;door=abs(a-1.5*pi)*_R<1.15 and 0<z<2.5
        if math.hypot(da,z-1.62)<.84 or door:continue
        F.append((j*nn+i,(j+1)*nn+i,(j+1)*nn+(i+1)%nn,j*nn+(i+1)%nn))
reg(new('car',V,F),'hullc');[tube([_c+Vector(((q+.012)*sin(a),(q+.012)*cos(a),z)) for q,z in pr[2:-1]],.022,'alu',4) for a in(np.arange(12)+.5)*pi/6 if abs(a-1.5*pi)>.45]
for z in(.0,2.9):tube([_c+Vector(((_R+.02)*sin(a),(_R+.02)*cos(a),z)) for a in np.linspace(1.5*pi+.45,3.5*pi-.45,41)],.03,'goldp' if z else 'alu',5)
L_(Matrix.Translation(_c+Vector((0,_R-.06,1.62)))@Rx(-90),[(.70,0),(.70,.14),(1.0,.14),(1.0,0)],'brass',32)
for a in(.6,2.5,3.8,5.6):tube([_c+Vector((2.6*sin(a),2.6*cos(a),3.3)),hp_(.80 if sin(a)>0 else .52,LOB+cos(a)*3.2,-.2)],.045,'alu',6)
BULL=[]
ENGI=len(OBJ)
# ---- engines, well aft of the rooms so the noise and the wash stay behind
_a0=open(os.path.join(HERE,'../hotel-source/airships.py')).read();exec(_a0[_a0.index('def prop('):_a0.index('def deck(')])
def engine(x,y,z,s=1.7):
    M=Tr(x,y,z)@Rx(90);p=spl([(0,-2.9*s),(.5*s,-2.7*s),(.95*s,-1.9*s),(1.1*s,-.6*s),(1.05*s,.8*s),(.5*s,2.35*s),(0,2.6*s)],5);put(_lathe(p,'cream_',n=28),M);[put(_tube([((np.interp(q,[-.6*s,.8*s],[1.1*s,1.05*s])+.02)*cos(a),(np.interp(q,[-.6*s,.8*s],[1.1*s,1.05*s])+.02)*sin(a),q) for a in np.linspace(0,2*pi,33)],.06,'goldp',5),M) for q in(-.6*s,.8*s)]
    g=1 if x>0 else -1
    for i in range(3):L_(M@Ry(90*g)@Tr(0,0,0)@Tr(-(-.7+.75*i)*1.0,.25,1.03*s),[(.30,0),(.30,.12),(.38,.12),(.38,0)],'brass',16)
    prop(Tr(x,y-3.0*s,z)@Rx(90),2.7*s,'smoked');r=hr(y)
    for dy in(-1.5,1.7):
        for a in(1.42,.92):e=hp_(g*a,y+dy*1.4,-.2);tube([(x-g*.4*s,y+dy,z+(.5 if a>1 else -.3)*s),e],.11,'white2',6)
for s in(-1,1):engine(s*20.0,-76,13.5);engine(s*17.8,-106,15.0)
UPPER=OBJ[_up:]
# ---------------------------------------------------------------- the seven, in person
_c=json.load(open('/tmp/bld/cast.json'));cm=bpy.data.materials.new('cast');cm.use_nodes=True;_a=cm.node_tree.nodes.new('ShaderNodeVertexColor');_a.layer_name='c';cm.node_tree.links.new(_a.outputs[0],cm.node_tree.nodes['Principled BSDF'].inputs['Base Color']);cm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.62;MATS['cast']=cm;WHO=[]
def who(n,x,y,z=0.,to=None,a=0.,seat=None):  # to: the place he looks at
    d=_c[n];p=np.array(d['p'],np.float32).reshape(-1,3);V=np.stack([-p[:,0],p[:,2],p[:,1]],-1);o=new('who',V.tolist(),[tuple(f) for f in np.array(d['i']).reshape(-1,3).tolist()]);at=o.data.color_attributes.new('c','FLOAT_COLOR','POINT');c=np.array(d['c'],np.float32).reshape(-1,3);at.data.foreach_set('color',np.concatenate([c,np.ones((len(c),1))],1).astype(np.float32).ravel())
    if to:a=math.degrees(math.atan2(-(to[0]-x),to[1]-y))
    if seat is not None:z=z+seat-d['gap']
    reg(o,'cast');o.matrix_world=At(x,y,z,a);WHO.append(o);return o
who('england:point',-2.45,.9,0,(0,.2));who('germany:folded',2.55,1.2,0,(0,-.3));who('turkey:lapel',2.5,-1.2,0,(-.6,.4));who('russia:lapel',.55,2.35,0,(0,-1));who('italy:welcome',-1.1,2.4,0,(.6,-1))
who('france:welcome',4.6,5.0,0,(3.4,6.6));who('austria:relax',3.3,6.7,0,(4.6,5.0))
who('england:stand',-.9,-6.75,G,(.4,0));who('russia:stand',-1.75,-6.9,G,(-.9,-6.2))
who('france:table',-1.1,17.6+5.6+1.1,0,(-3,40));who('austria:point',-1.75,16.4+5.6,0,(-6,30))
FR[0]='din';c=WP(13.6,-1.0)
for n,ang in(('italy:sitBack',165),):q=WM(13.6,-1.0)@Vector((2.0*cos(rad(ang)),2.0*sin(rad(ang)),0));who(n,q.x,q.y,0,(c.x,c.y),seat=.50)
for i,n,dy in((1,'france:sitTalk',-3),(2,'austria:sit',4),(4,'turkey:sitBack',1)):
    if n in _c:q=WP(10.0+1.2*i,4.78);who(n,q.x,q.y,0,(30,q.y+dy),seat=.47)
q=WP(9.0,4.2);who('germany:lapel',q.x,q.y,0,(q.x+4,q.y-2.5));q=WP(9.9,1.3);who('england:stand',q.x,q.y,0,(c.x,c.y))
FR[0]='gar';q=WP(-12.6,-.75);who('italy:welcome',q.x,q.y,0,tuple(WP(-11.6,.6))[:2]);q=WP(-11.4,.45);who('england:stand',q.x,q.y,0,tuple(WP(-12.6,-.7))[:2])
c=WP(-13.6,8.6)+Vector((0,0,.02))
for n,a in(('russia_swim:sitBack',200),('turkey_swim:sitTalk',255),('france_swim:sitTalk',320),('germany_swim:sitBack',20)):q=c+Vector((1.28*cos(rad(a)),1.28*sin(rad(a)),0));who(n,q.x,q.y,0,(c.x,c.y),seat=.02)
who('germany:lapel',5.6,-35.6,-.02,(6.6,-37.0));who('austria:relax',6.7,-37.1,-.02,(5.6,-35.6));who('russia:lean',-7.55,-33.0+1.6,-.02,(-30,-30))
exec(compile(open(os.path.join(HERE,'liner_extra.py')).read(),'liner_extra.py','exec'))
print('ROOMS BUILT',len(OBJ),flush=True)
if os.environ.get('DUP'):
    seen={}
    for i,o in enumerate(OBJ):k=(len(o.data.vertices),tuple(round(v,3) for v in o.matrix_world@o.data.vertices[0].co),tuple(round(v,3) for v in o.matrix_world@o.data.vertices[-1].co));seen.setdefault(k,[]).append((i,o.name))
    d=[v for v in seen.values() if len(v)>1];print('DUPLICATES',len(d),d[:12]);raise SystemExit
# ---------------------------------------------------------------- land, sky and sun: as in ship.py, with the land bent up so the war is at eye level
_air=open(os.path.join(HERE,'../hotel-source/airships.py')).read();_ship=open(os.path.join(HERE,'ship.py')).read()
SKY=dict(day=1,lat=42.25,lon=12.2,tilt=0,ratio=.020,tex='liner_it.jpg',box=(6,21,36,48),pos='liner_col.json',under=1);EYE,AT,FV,XP=(0,0,1.6),(0,1,1.6),80,0;SUNV=(-.60,.34,.56);SUNE=4.6;SUNC=(1,.92,.79);SMK=[];HOR=0.
_t=_air[_air.index('DAY=SKY'):_air.index("S.render.engine='CYCLES'")]
i=_ship.index('def bowl(p):');exec(compile(_ship[i:_ship.index('def swap(')],'bowl','exec'))
def swap(a,b):
    global _t;assert a in _t,a;_t=_t.replace(a,b)
swap('E0=Vector(EYE)','E0=Vector((0,0,1.6))');swap("return E0+TI@(Vector((v.dot(ea),v.dot(no),v.dot(up_)))*(R+z)-Vector((0,0,R+h)))","return bowl(E0+Vector((v.dot(ea),v.dot(no),v.dot(up_)))*(R+z)-Vector((0,0,R+h)))")
swap('K.append(E0+TI@(Vector((sin(t)*cos(a),sin(t)*sin(a),cos(t)))*(R-9)-Vector((0,0,R+h))))','K.append(bowl(E0+Vector((sin(t)*cos(a),sin(t)*sin(a),cos(t)))*(R-9)-Vector((0,0,R+h))))');swap("-SKY['tilt'];far","*0+HOR;far")
swap("a0,a1,b0,b1=(-12,38,34,60)","a0,a1,b0,b1=(-12,42,33,67)");swap("'/tmp/bld/sky_eu.jpg'","'/tmp/bld/liner_eu.jpg'");swap("*r_.uniform(.16,.42)*(1.3 if SKY['ratio']<.03 else 1)","*r_.uniform(.42,.85)");swap('.30*far','.38*far');swap('1.06*far','1.30*far')
exec(compile(_t,'land','exec'))
# fair-weather clouds low over the horizon
n_=N.new('ShaderNodeTexNoise');n_.inputs['Scale'].default_value=2.6;n_.inputs['Detail'].default_value=9;n_.inputs['Roughness'].default_value=.56;mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,3.6);L.new(tc.outputs['Generated'],mp.inputs[0]);L.new(mp.outputs[0],n_.inputs['Vector']);r1=N.new('ShaderNodeMapRange');r1.interpolation_type='SMOOTHSTEP';r1.inputs[1].default_value=.52;r1.inputs[2].default_value=.70;L.new(n_.outputs[0],r1.inputs[0]);bd=N.new('ShaderNodeValToRGB');L.new(sx.outputs[2],bd.inputs[0]);q=bd.color_ramp.elements;q[0].position=0;q[0].color=(.25,)*3+(1,);q[1].position=.52;q[1].color=(0,0,0,1);z_=q.new(.10);z_.color=(.95,)*3+(1,);z_=q.new(.28);z_.color=(.45,)*3+(1,);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(r1.outputs[0],mu.inputs[0]);L.new(bd.outputs[0],mu.inputs[1]);mc=N.new('ShaderNodeMix');mc.data_type='RGBA';L.new(mu.outputs[0],mc.inputs[0]);L.new(cr.outputs[0],mc.inputs[6]);mc.inputs[7].default_value=(.93,.93,.94,1);L.new(mc.outputs[2],N['Background'].inputs[0]);N['Background'].inputs[1].default_value=.80
fr=bpy.data.materials.new('fire');fr.use_nodes=True;b=fr.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,.22,.03,1);b.inputs['Emission Strength'].default_value=2.2
for i,(lo,la) in enumerate(json.load(open('/tmp/bld/liner_col.json'))):
    for k in range(3):p=geo(rad(lo+.035*sin(k*2.4+i)*k**.5),rad(la+.025*cos(k*2.4+i)*k**.5),1);bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=6,radius=h*(.011-.002*k),location=p);q=bpy.context.object;q.data.materials.append(fr);q.visible_shadow=False
CAMX=dict(bridge=((-.30,13.75,7.95),(.25,19.6,7.0),98,.35),smoke=((-1.75,-62.6,9.3),(1.3,-59.3,7.6),100,.9),cloud=((-19.3,-83.2,-10.0),(-12.3,-75.7,-10.6),80,.1),plane=((-10.5,-62.5,2.9),(-1.5,-57.0,.9),74,.1),nose=((1.3,39.3,21.6),(-.3,50,21.6),94,.8),outx=((-92,92,-4),(0,-26,11),66,.0))
# ---------------------------------------------------------------- pictures: eye, looks at, opening, exposure
Z=1.72;G=3.3;FR[0]='gar'
CAMS=dict(out=((-128,100,2),(0,-44,12),50,.0),out2=((-30,31,3.0),(0,-9,3.4),62,.0),side=((-150,-34,4),(0,-46,13),48,.0),hall=((-1.75,-4.7,1.95),(.55,4,2.0),92,.05),hall2=((3.9,-4.3,1.85),(-3.4,3.4,1.75),90,.05),gallery=((1.2,-5.2,G+Z),(-.25,3,1.5),88,.15),
 look=((1.0,20.15,1.8),(-1.5,26.5,1.35),88,.1),dine=((-2.6,-26.9,1.85),(3.6,-19.0,1.15),94,.35),table=((2.1,-26.6,2.0),(7.6,-20.4,.75),92,.2),over=((3.0,-22.6,1.95),(8.6,-19.3,.62),92,.15),garden=(tuple(WP(-8.1,.9,1.8)),tuple(WP(-14,-.6,1.45)),90,.45),ball=((-5.5,-38.1,1.85),(-11.3,-35.2,.75),92,.15),bath=(tuple(WP(-19.7,.6,1.85)),tuple(WP(-24.6,-.3,1.25)),96,.5),bath2=((-2.6,-49.2,1.85),(1.0,-43.5,1.4),94,.5),
 prom=((6.9,-31.9+.4,1.75),(5.9,-42,1.2),80,.1),fore=((-3.9,18.6,FD+1.8),(1.0,8,2.2),84,.2),shell=(tuple((6.5+3.2,LOB-1.5,1.72)),tuple((6.5+4.5,LOB+1.3,1.35)),100,.9),vault=((-2.2,-10.75,1.75),(-4.35,-14.5,1.1),96,1.35),**CAMX)
if os.environ.get('BUILD'):
    [bpy.data.images[i.name].pack() for i in bpy.data.images if i.filepath];bpy.ops.wm.save_as_mainfile(filepath='/tmp/bld/liner.blend')
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();print('TRIANGLES',sum(len(p.vertices)-2 for o in OBJ for p in o.evaluated_get(dg).data.polygons),flush=True)
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.transparent_max_bounces=24;S.cycles.sample_clamp_indirect=3.;S.cycles.use_denoising=True;S.cycles.samples=int(os.environ.get('SPP',24));X=int(os.environ.get('SIZE',1280));S.render.resolution_x,S.render.resolution_y=X,X*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.use_persistent_data=True
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_start=.05;c.clip_end=40000
if os.environ.get('BORDER'):S.render.use_border=S.render.use_crop_to_border=True;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=map(float,os.environ['BORDER'].split(','))
for m in bpy.data.materials:m.cycles.emission_sampling='NONE'  # the shining land would only add noise
exec(os.environ.get('HOOK',''))
if os.environ.get('BIG'):exec(compile(open(os.path.join(HERE,'bigger.py')).read(),'bigger','exec'),dict(globals()))
for v in VIEWS:
    if v=='plan':exec(compile(open(os.path.join(HERE,'liner_plan.py')).read(),'liner_plan.py','exec'));continue
    for o in BULL:o.visible_camera=v!='shell'  # the silver shell has no window cut in it yet
    e,t,f,x=CAMS[v];t0=time.time();co.location=e;c.angle=rad(f);showextra(v);co.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.view_settings.exposure=x;S.render.filepath='/tmp/bld/out/%s_%s.png'%(os.environ.get('PRE','l'),v);bpy.ops.render.render(write_still=True);print('VIEW',v,round(time.time()-t0,1),flush=True)
