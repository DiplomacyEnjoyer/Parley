# Test pictures for the owner (1 January 2027), nothing built: a place that lets a few people drift off from the Iron Wheel for a private talk, and a hidden room behind the large wall map.
#   PLAN=shell|look|hide VIEW=<names below> [SPP=48] [SIZE=1600] python wheeldrift.py still    -> /tmp/bld/out/d_<view>.png      then: python wheeldrift_sheet.py
# shell: the docked shell, now with a glass nose and a map to stand round, casts off on a cable.  look: the lookout in front of the hall unhooks itself.  hide: the map swings open.
# A visitor follows along the cable in a small glass bell and knocks; the people inside open the gate.
# Setup as for wheelbuild.py, plus /tmp/bld/livemap.png and cast.json (livemap.mjs and liner_cast.mjs of the airship branch, claude/project-thread-s7yyhk).
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));PLAN=os.environ.get('PLAN','look');VIEWS=os.environ.get('VIEW','bin').split(',');os.environ['LOOK']='dusk';sys.argv=[sys.argv[0],'still']
HIDE=PLAN=='hide';OPEN=os.environ.get('OPEN')=='1';AWAY=os.environ.get('AWAY','1')=='1'
def sub(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:70]);return s.replace(a,b)
def patch(w):  # what changes in the model of the wheel
    w=sub(w,"    dinner('smoked','iron',seat='wicker',wood='ebony')\n","    bigtable()\n")
    a=w.index("M=Tr(-5.75,4.25,0)@Rz(62)");a2=w.index("board([",a);b=w.index(";[put(tube([(x,.10,0)",a2);w=w[:a2]+"flatmap(M@Tr(0,.04,2.21)@Rx(90)@Ry(180),2.84)"+w[b:]
    if HIDE:
        w=sub(w,"    wallh(Tr(0,Y0,0)@Rz(180)@Tr(0,-.02,0),[(-W,0),(W,0),(W,G),(-W,G)],circ(1.12,3.7,1.32),(3.7,1.32),'oak2')\n","    backwall(G)\n")
        w=sub(w,"for x in np.arange(-.9,7.2,1.35):B_","for x in(3.3,4.65,6.0):B_");w=sub(w,"B_(I4,1.3,6.7,","B_(I4,2.9,7.2,");w=sub(w,"B_(I4,1.2,6.8,","B_(I4,2.8,7.3,");w=sub(w,"x=1.75+.75*i;","x=3.2+.58*i;");w=sub(w,"(1.0+.3*k,Y0+.35","(3.0+.3*k,Y0+.35")
        w=sub(w,"wallh(Tr(0,Y0-.42,0),[(-W,-.4),(W,-.4),(W,3.4),(-W,3.4)],","wallh(Tr(0,Y0-.42,0),[(-W,-.4),(-.62,-.4),(-.62,3.4),(-W,3.4)],")
    a=w.index("    B_(I4,-1.6,.6,Y0+.15");w=w[:a]+w[w.index('\n',a)+1:]   # the sofa under the map
    return w
_b=open(os.path.join(HERE,'wheelbuild.py')).read();_b=sub(_b,"exec(compile(_w,'wheelworld.py','exec'))","_w=patch(_w);exec(compile(_w,'wheelworld.py','exec'));exec(compile(KIT,'kit','exec'))")
_b=sub(_b,"for f,n in((hall,'hall'),(gallery,'gallery'),(west,'garden'),(tub,'tub'),(bath,'bath'),(dining,'dining'),(shell,'shell'),(vault,'vault'),(skins,'skins'),(prow,'prow')):","for f,n in PARTS:")
_b=sub(_b,"np.minimum(2.5,.10*","np.minimum(3.5,.32*");_b=sub(_b,"TA='hall'\nif JOB!='bake':ring()","TA='hall';ring()");_b=_b[:_b.index("if JOB=='still':\n    V3=")]
KIT=r'''
def flat(n,c,r=.6,m=0.):
    mat(n,c,r);MATS[n].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=m
def picture(n,f,k=1.,r=.6):  # a picture as a surface
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f);p=N['Principled BSDF'];x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(k,k,k,1);L.new(t.outputs[0],x.inputs[6]);L.new(x.outputs[2],p.inputs['Base Color']);p.inputs['Roughness'].default_value=r;MATS[n]=m;return m
picture('livemap','/tmp/bld/livemap.png',.62,.5)
def see(n,part,tint=(1,1,1),gloss=.03,img=None):  # glass: nearly nothing, with a faint mirror.  With a picture: painted gauze, solid from the front, a veil from behind
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;o=N['Material Output'];t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*tint,1);x=N.new('ShaderNodeMixShader')
    if img:
        d=N['Principled BSDF'];d.inputs['Roughness'].default_value=.7;q=N.new('ShaderNodeTexImage');q.image=bpy.data.images.load(img);k=N.new('ShaderNodeMix');k.data_type='RGBA';k.blend_type='MULTIPLY';k.inputs[0].default_value=1;k.inputs[7].default_value=(.62,.62,.62,1);L.new(q.outputs[0],k.inputs[6]);L.new(k.outputs[2],d.inputs['Base Color']);g=N.new('ShaderNodeNewGeometry');r=N.new('ShaderNodeMapRange');r.inputs[3].default_value=0;r.inputs[4].default_value=part;L.new(g.outputs['Backfacing'],r.inputs[0]);L.new(r.outputs[0],x.inputs[0]);L.new(d.outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2])
    else:
        f=N.new('ShaderNodeFresnel');f.inputs[0].default_value=1.25;g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.02;a=N.new('ShaderNodeMath');a.operation='ADD';a.inputs[1].default_value=gloss;L.new(f.outputs[0],a.inputs[0]);u=N.new('ShaderNodeMath');u.operation='MULTIPLY';u.inputs[1].default_value=.10;L.new(a.outputs[0],u.inputs[0]);L.new(u.outputs[0],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(g.outputs[0],x.inputs[2])
    L.new(x.outputs[0],o.inputs[0]);MATS[n]=m
see('glass',0);see('gauze',.60,img='/tmp/bld/livemap.png')
def flatmap(M,w,m='livemap'):  # lies in M's plane, its lower edge towards -y
    h=w*.9132;o=new('map',[M@Vector((x,y,0)) for x,y in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))],[(0,1,2,3)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))];return reg(o,m,smooth=False)
def frame(M,w,h,b,m,d=.05):
    for a,b_,c,e in((-w/2-b,w/2+b,h/2,h/2+b),(-w/2-b,w/2+b,-h/2-b,-h/2),(-w/2-b,-w/2,-h/2,h/2),(w/2,w/2+b,-h/2,h/2)):B_(M,a,b_,c,e,-d,.02,m,bev=.006)
def bigtable():  # the table as he wants it now, 6.2 m, drawn plainly here: its own thread designs it
    w=6.2;h=w*.9132;slab([(-w/2-.3,-h/2-.3),(w/2+.3,-h/2-.3),(w/2+.3,h/2+.3),(-w/2-.3,h/2+.3)],.28,.44,'smoked',.04);slab([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],0,.28,'ebony',0);flatmap(Tr(0,0,.452),w);frame(Tr(0,0,.455),w,h,.03,'brass',.01)
    for s in(-1,1):B_(I4,s*3.85-.45,s*3.85+.45,-.8,.8,0,.15,'smoked',bev=.02);B_(I4,s*3.62-.24,s*3.62+.24,-.8,.8,.15,.30,'smoked',bev=.02)
_c=json.load(open('/tmp/bld/cast.json'));cm=bpy.data.materials.new('cast');cm.use_nodes=True;_a=cm.node_tree.nodes.new('ShaderNodeVertexColor');_a.layer_name='c';cm.node_tree.links.new(_a.outputs[0],cm.node_tree.nodes['Principled BSDF'].inputs['Base Color']);cm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.62;MATS['cast']=cm
def who(n,p,to):  # he stands at p and looks towards `to`
    d=_c[n];v=np.array(d['p'],np.float32).reshape(-1,3);V=np.stack([-v[:,0],v[:,2],v[:,1]],-1);o=new('who',V.tolist(),[tuple(f) for f in np.array(d['i']).reshape(-1,3).tolist()]);at=o.data.color_attributes.new('c','FLOAT_COLOR','POINT');c=np.array(d['c'],np.float32).reshape(-1,3);at.data.foreach_set('color',np.concatenate([c,np.ones((len(c),1))],1).astype(np.float32).ravel());p=Vector(p);to=Vector(to);reg(o,'cast');o.matrix_world=Tr(*p)@Rz(math.degrees(math.atan2(-(to.x-p.x),to.y-p.y)));return o
def maptable(M,w=1.42):  # everybody stands round one live map
    h=w*.9132;q=M@Tr(0,0,1.0);put(slab([(w/2+.12,-h/2-.12),(w/2+.12,h/2+.12),(-w/2-.12,h/2+.12),(-w/2-.12,-h/2-.12)],-.06,0,'smoked',.03),q);flatmap(q@Tr(0,0,.006),w);frame(q@Tr(0,0,.004),w,h,.016,'brass',.002);L_(M,spl([(.36,0),(.30,.05),(.10,.14),(.08,.70),(.30,.94)],3),'ebony',20)
def lever(M):  # the winch: out, stop, home
    L_(M,[(.11,0),(.05,.05),(.045,.86)],'brass',14);L_(M@Tr(0,.05,.98)@Rx(90),[(.16,0),(.16,.10),(0,.10)],'brass',22);put(tube([(0,.03,.98),(.12,.03,1.24)],.016,'ebony',6),M)
def glow(p,e,c=(1,.74,.44),q=.10,show=.09):
    light(tuple(p),e,c,q)
    if show:globe(*p,show)
def bell(M,ring=True):  # the visitor's glass bell, hung from two wheels on the cable; its floor is the origin
    L_(M,[(0,-.16),(.30,-.14),(.60,-.02),(.64,0),(.64,.90),(.67,.92),(.67,.99),(.61,.99),(.61,.05),(0,.05)],'copper',36);P_=spl([(.63,.98),(.64,1.3),(.60,1.85),(.46,2.12)],3);L_(M,P_,'glass',40);L_(M,spl([(.47,2.10),(.49,2.14),(.36,2.30),(.14,2.40)],3),'copper',32)
    for i in range(4):a=2*pi*(i+.5)/4;put(tube([(r*cos(a),r*sin(a),z) for r,z in P_],.018,'brass',5),M)
    rivets([tuple(M@Vector((.645*cos(t),.645*sin(t),z))) for t in np.linspace(0,2*pi,21)[:-1] for z in(.10,.82)],r=.014)
    L_(M,[(.16,2.33),(.17,2.38),(.06,2.46),(.03,2.62),(0,2.62)],'brass',16);put(tube([(-.28,0,2.66),(.28,0,2.66)],.022,'brass',6),M);[L_(M@Tr(x,-.025,2.80)@Rx(-90),[(.13,0),(.10,.025),(.13,.05)],'brass',18) for x in(-.25,.25)];[put(tube([(x,0,2.66),(x,0,2.80)],.014,'brass',5),M) for x in(-.25,.25)]
    p=M@Vector((0,0,2.30));glow(p,10,show=.05)
def cable(a,b,sag=.25):a,b=Vector(a),Vector(b);tube([a.lerp(b,t)-Vector((0,0,sag*4*t*(1-t))) for t in np.linspace(0,1,24)],.018,'steel' if 'steel' in MATS else 'iron',5)
def ribs(M,prof,n,r,m,off=0.):
    for i in range(n):a=2*pi*(i+off)/n;put(tube([(q*cos(a),q*sin(a),z) for q,z in prof],r,m,6),M)
def base(M,R,m):  # the flat-footed bottom of a shell, as in Jules Verne
    L_(M,[(0,-1.7),(R*.93,-1.7),(R,-1.58),(R,-.06)],m,56)
    for z in(-1.45,-.16):L_(M,[(R,z-.09),(R+.05,z-.07),(R+.05,z+.07),(R,z+.09)],'brass',56)
    rivets([tuple(M@Vector((R*1.005*cos(t),R*1.005*sin(t),z))) for t in np.linspace(0,2*pi,49)[:-1] for z in(-1.25,-.36)],r=.03)
    for k in range(4):t=pi/4+k*pi/2;L_(M@Tr(1.35*cos(t),1.35*sin(t),-1.75),[(.09,.1),(.09,.0),(.30,-.42),(.26,-.42),(.06,.0)],'copper',18)
def under(M,R,m):  # the closed belly, with four small jets
    L_(M,spl([(0,-2.5),(.5*R/2.95,-2.3),(1.6*R/2.95,-1.5),(R*.97,-.35),(R,-.06)],5),m,48);L_(M,[(R+.02,-.30),(R+.05,-.26),(R+.05,-.06),(R+.02,-.02)],'brass',48);rivets([tuple(M@Vector((R*1.02*cos(t),R*1.02*sin(t),-.42))) for t in np.linspace(0,2*pi,49)[:-1]],r=.03)
    for k in range(4):t=pi/4+k*pi/2;L_(M@Tr(1.35*cos(t),1.35*sin(t),-2.02)@Rx(0),[(.09,.5),(.09,.15),(.24,-.25),(.20,-.25),(.06,.15)],'copper',16)
# ---- A: the shell casts off.  x points away from the ship, as at its berth
SH=WM(23.2,0);DA=Tr(0,0,0) if not AWAY else Matrix.Translation(WM(0,0).to_3x3()@Vector((0,0,0))+ (WM(23.2,0).to_3x3()@Vector((33,-21,5))))
def shellA():
    M=DA@SH;R=2.4;gate=pi;nose=spl([(R,1.10),(R,2.1),(R-.08,2.8),(R-.45,3.8),(1.35,4.75),(.86,5.25)],5)
    with part('shell'):
        L_(M,[(R+.04,-.06),(R+.04,0),(0,0)],'ebony',56);L_(M,[(1.9,0),(1.9,.012),(0,.012)],'ox',48);base(M,R+.06,'copper')
        g=rad(20);put(arc(R-.03,R+.08,rad(-90)+g,rad(270)-g,-.02,1.10,'copper',0,n=60,cap=False),M);put(arc(R-.06,R-.03,rad(-90)+g,rad(270)-g,0,1.08,'leather',0,n=60,cap=False),M)
        put(arc(R-.26,R-.02,rad(-90)+g,rad(270)-g,.80,1.0,'leather',.08,n=60,seg=3),M)   # a padded roll to lean back on
        A=np.linspace(pi+g,3*pi-g,60);put(tube([((R+.02)*cos(a),(R+.02)*sin(a),1.12) for a in A],.05,'brass',8),M);ribs(M,nose,8,.045,'brass',.5);L_(M,nose,'glass',60)
        for z,r in((2.9,R-.10),):put(tube([((r+.01)*cos(a),(r+.01)*sin(a),z) for a in np.linspace(0,2*pi,61)],.024,'brass',6),M)
        L_(M,[(.84,5.20),(.92,5.24),(.90,5.34),(.60,5.72),(.25,6.05),(0,6.15)],'copper',36)
        for s in(-1,1):a=pi+s*g;put(tube([(R*cos(a),R*sin(a),0),(R*cos(a),R*sin(a),2.35)],.05,'brass',8),M)
        put(tube([(R*cos(a),R*sin(a),2.35) for a in np.linspace(pi-g,pi+g,9)],.05,'brass',8),M)
        for i in range(2):B_(M@Rz(180)@Tr(R-.02,0,0),-.02,.03,(-.78 if i else .02),(-.02 if i else .78),.04,1.06,'copper',bev=.01)   # a low gate in two halves, glass above
        put(tube([(-R,0,2.35),(-R,0,2.86),(-R-.05,0,2.9)],.04,'brass',7),M)
        maptable(M@Rz(-90));lever(M@Tr(-1.55,-1.15,0)@Rz(-50));glow(M@Vector((0,0,3.35)),150,q=.16,show=.13);put(tube([(0,0,3.45),(0,0,5.3)],.01,'brass',4),M)
        c=M.translation;q=lambda x,y:M@Vector((x,y,0))
        for n,x,y in(('france:welcome',.30,1.32),('turkey:lapel',1.38,.15),('russia:lapel',.15,-1.42),('austria:relax',-.95,1.05)):who(n,q(x,y),q(0,0))
    if AWAY:
        d=WM(20.95,0);a=d@Vector((0,0,2.9));b=M@Vector((-R-.80,0,2.96));cable(a,b);tube([b,M@Vector((-R-.05,0,2.9))],.018,'iron',5)
        V=M@Tr(-R-.80,0,.05);bell(V);who('italy:welcome',V@Vector((0,0,.05)),q(0,0))
def dockA():  # what stays at the ship: the corridor, its hatch shut, a winch
    with part('dock'):
        d=WM(0,0)
        for q in np.arange(19.2,20.9,.42):put(tube([(x,0,z) for x,z in door_(.80,2.4)],.06,'brass',6),WM(q,0)@Rz(90))
        V=[WM(q,0)@Rz(90)@Vector((x,0,z)) for q in(19,21.1) for x,z in door_(.85,2.45)[1:]+door_(.85,2.45)[:1]];n=len(V)//2;reg(new('neck',V,[(i,i+1,n+i+1,n+i) for i in range(n-1)]),'leather');strip(19,21.15,-.8,.8,-.3,0,'trav',3)
        E_=WM(21.1,0)@Rz(90);put(tube([(x,0,z) for x,z in door_(.84,2.44)],.07,'brass',7),E_);L_(WM(21.05,0,2.9)@Rx(90)@Tr(0,0,-.3),[(.06,0),(.22,0),(.22,.05),(.12,.08),(.12,.52),(.22,.55),(.22,.6),(.06,.6)],'brass',22);glow(WM(20.2,0,2.2).translation,20)
# ---- B: the lookout casts off.  Its gate looks back at the ship
DB=Tr(0,44,2.2) if AWAY else Tr(0,0,0)
def lookB():
    with part('pier'):
        B_(I4,-1.1,1.1,Y1,13.72,-.14,-.004,'smoked',bev=0);rail([(-1.1,Y1+.1,0),(-1.1,13.72,0)]);rail([(1.1,Y1+.1,0),(1.1,13.72,0)])
        for s in(-1,1):tube([(s*1.1,13.72,-.1),(s*1.1,13.72,2.5)],.05,'white2',7)
        tube([(s*1.1*1.0,13.72,2.5) for s in(-1,1)],.05,'white2',7);L_(Tr(-.3,13.72,2.88)@Ry(90),[(.05,0),(.2,0),(.2,.05),(.11,.08),(.11,.52),(.2,.55),(.2,.6),(.05,.6)],'brass',20);[tube([(s*.3,13.72,2.5),(s*.3,13.72,2.9)],.03,'white2',6) for s in(-1,1)]
        if AWAY:
            for s in(-1,1):tube([(s*1.06,13.70,.14),(s*.03,13.70,.14),(s*.03,13.70,1.0),(s*1.06,13.70,1.0)],.024,'brass',6);[tube([(s*x,13.70,.14),(s*x,13.70,1.0)],.011,'white2',5) for x in np.arange(.16,1.05,.13)]
    M=DB@Tr(0,16.6,0);R=2.95
    with part('look'):
        L_(M,[(R,-.14),(R,0),(0,0)],'smoked',56);under(M,R,'hull');a=rad(21);A=np.linspace(-pi/2+a,3*pi/2-a,56);put(tube([(R*.985*cos(t),R*.985*sin(t),1.02) for t in A],.055,'leather',8),M);put(tube([(R*.985*cos(t),R*.985*sin(t),.12) for t in A],.02,'brass',5),M);[put(tube([(R*.985*cos(t),R*.985*sin(t),0),(R*.985*cos(t),R*.985*sin(t),1.0)],.012,'white2',5),M) for t in A[::2]]
        D=[(R*cos(e),1.0+3.1*sin(e)) for e in np.linspace(0,pi/2-.06,16)];ribs(M,D,8,.036,'white2',.5);ribs(M,[(R,0),(R,1.0)],8,.036,'white2',.5);L_(M,[(R,0)]+D,'glass',64)
        for e in(.45,.9):put(tube([(R*cos(e)*cos(t),R*cos(e)*sin(t),1.0+3.1*sin(e)) for t in np.linspace(0,2*pi,49)],.026,'white2',5),M)
        L_(M,[(.20,4.06),(.22,4.12),(.10,4.25),(0,4.3)],'brass',20)
        for s in(-1,1):t=-pi/2+s*a;put(tube([(R*cos(t),R*sin(t),0),(R*cos(t),R*sin(t),2.3)],.045,'brass',7),M);put(tube([(R*cos(t),R*sin(t)-.0,.14),(s*.03,-R-.02,.14),(s*.03,-R-.02,1.0),(R*cos(t),R*sin(t),1.0)],.024,'brass',6),M)
        put(tube([(R*cos(t),R*sin(t),2.3) for t in np.linspace(-pi/2-a,-pi/2+a,9)],.045,'brass',7),M);put(tube([(0,-R,2.3),(0,-R,2.9)],.04,'brass',7),M)
        maptable(M,1.6);lever(M@Tr(1.35,-1.75,0)@Rz(-140));T_=M@Tr(-1.75,1.35,0);scope(T_)
        glow(M@Vector((0,0,3.0)),130,q=.16,show=.13);put(tube([(0,0,3.1),(0,0,4.1)],.01,'brass',4),M);q=lambda x,y:M@Vector((x,y,0))
        for n,x,y in(('england:point',-1.38,-.15),('france:welcome',1.42,.35),('russia:lapel',.35,1.5),('germany:lapel',-.75,1.45)):who(n,q(x,y),q(0,0) if 'point' not in n else q(.2,3))
    if AWAY:
        cable((0,13.72,2.92),M@Vector((0,-R,2.92)));V=M@Tr(0,-R-.78,.05)@Rz(90);bell(V);who('italy:welcome',V@Vector((0,0,.05)),q(0,0))
def scope(M):
    L_(M,spl([(.36,0),(.22,.08),(.10,.3),(.08,.9),(.15,1.15),(0,1.2)],3),'hull',18);T=M@Tr(0,0,1.42)@Rz(8)@Rx(-104)
    for r0,z0,z1 in((.05,-1.0,-.85),(.08,-.85,-.4),(.11,-.4,.2),(.15,.2,1.1)):L_(T,[(r0-.04,z0),(r0-.01,z0),(r0,z0+.012),(r0,z1)],'scope',26)
    L_(T,[(.15,1.08),(.18,1.09),(.18,1.25),(.16,1.26),(.155,1.15),(0,1.16)],'scope',26);[L_(T,[(r0,z-.03),(r0+.014,z-.02),(r0+.014,z+.02),(r0,z+.03)],'scopec',26) for r0,z in((.08,-.62),(.11,-.1),(.15,.6))]
# ---- the room behind the map.  Opening: x -.42 .. 2.34, up to z 2.96
HX0,HX1,HZ=-.42,2.34,2.98;RX0,RX1,RY=-.58,4.3,-15.5
def backwall(G):
    wallh(Tr(0,Y0,0)@Rz(180)@Tr(0,-.02,0),[(.62,0),(W,0),(W,G),(.62,G)],circ(1.12,3.7,1.32),(3.7,1.32),'oak2')
    B_(I4,-1.95,-.85,Y0+.02,Y0+.05,.3,2.7,'smoked',bev=0)
    for a,b,c_,d in((-.62,HX0,0,G),(HX0,HX1,HZ,G),(HX1,W,0,G)):B_(I4,a,b,Y0-.42,Y0+.02,c_,d,'oak2',bev=0)
def mapdoor():  # one leaf: panelled foot, above it the large live map painted on gauze
    with part('mapdoor'):
        w=HX1-HX0;k=len(OBJ);Q=Tr((HX0+HX1)/2,Y0+.10,0)@Rz(180)@Rx(90);mw=2.62;mh=mw*.9132;z0=.50
        flatmap(Q@Tr(0,z0+mh/2,0),mw,'gauze');frame(Q@Tr(0,z0+mh/2,0),mw,mh,.07,'smoked',.06);frame(Q@Tr(0,z0+mh/2,.022),mw-.02,mh-.02,.014,'brass',.004);B_(Q,-w/2,w/2,.03,z0-.07,-.06,.02,'smoked',bev=.01);[B_(Q,x-.40,x+.40,.10,z0-.14,.02,.035,'oak2',bev=.01) for x in(-.9,0,.9)]
        L_(Q@Tr(w/2-.10,1.15,.02),[(.035,0),(.035,.03),(.02,.05),(0,.055)],'brass',14)
        if OPEN:
            bpy.context.view_layer.update();h=Vector((HX1,Y0+.06,0));T=Matrix.Translation(h)@Rz(-82)@Matrix.Translation(-h)
            for o in OBJ[k:]:o.matrix_world=T@o.matrix_world
def hidden():
    flat('night',(.018,.040,.034),.85)
    with part('hidden'):
        y1=Y0-.42;B_(I4,RX0-.05,RX1,RY,y1,-.3,0,'ebony',bev=0);slab([(.1,-14.4),(3.6,-14.4),(3.6,-11.2),(.1,-11.2)],0,.014,'ox',0);ys=-13.55
        for a,b,c_,d,z in((RX0-.02,RX0+.04,RY,y1,1.0),(RX1-.04,RX1+.1,RY,y1,1.0),(RX0,RX1,RY-.1,RY,1.0),(RX0-.02,RX0+.04,ys,y1,3.0),(RX1-.04,RX1+.1,ys,y1,3.0)):B_(I4,a,b,c_,d,0,z,'night',bev=0)
        B_(I4,HX1,RX1,y1-.03,y1,0,3.0,'night',bev=0);B_(I4,RX0,HX0,y1-.03,y1,0,3.0,'night',bev=0);B_(I4,RX0-.05,RX1+.1,ys,y1,2.98,3.14,'smoked',bev=0);B_(I4,RX0-.05,RX1+.1,ys-.12,ys,2.86,3.52,'oak2',bev=0)
        for s_ in np.arange(RX0+.45,RX1,.62):
            if s_>HX1+.2:B_(I4,s_-.25,s_+.25,y1-.045,y1-.03,.25,2.6,'smoked',bev=0)
        sec=[(ys-.06,3.10)]+[(ys-.06-1.89*sin(t),1.0+2.1*cos(t)) for t in np.linspace(0,pi/2,9)]                # glass from the parapet down to the sill, away from the gallery
        for x in np.linspace(RX0+.02,RX1+.02,8):tube([(x,y,z) for y,z in sec],.035,'white2',6)
        for y,z in sec[1::2]:tube([(RX0,y,z),(RX1+.05,y,z)],.024,'white2',5)
        for s_ in(RX0+.01,RX1+.03):tube([(s_,ys,1.0),(s_,RY,1.0)],.04,'white2',6);tube([(s_,ys-.06-.95,1.0),(s_,ys-1.0,2.8)],.022,'white2',5)
        Y_=[(x,RY+.20,.90) for x in(RX0+.2,RX1-.2)];tube(Y_,.095,'leatherg',10);tube([(RX0+.18,RY+.3,.9),(RX0+.18,-11.3,.9)],.095,'leatherg',10);tube([(RX1-.20,RY+.3,.9),(RX1-.20,-11.3,.9)],.095,'leatherg',10)
        M=Tr(1.85,-12.75,0);maptable(M@Rz(180),1.6);L_(Tr(1.85,-12.75,2.05),[(.30,0),(.26,.12),(.10,.22),(0,.24)],'teal2',26);tube([(1.85,-12.75,2.25),(1.85,-12.75,2.98)],.012,'brass',5);light((1.85,-12.75,2.0),42,(1,.74,.42),.10)
        if OPEN:who('russia:lapel',(3.35,-13.0,0),(1.9,-11));who('austria:table',(1.85,-14.05,0),(1.85,-12));who('england:stand',(1.1,-9.0,0),(1.6,-13))
        else:
            who('russia:lapel',(.42,-12.55,0),(1.85,-12.75));who('austria:relax',(3.30,-12.35,0),(1.85,-12.75));who('turkey:lapel',(3.05,-13.75,0),(1.85,-12.6));who('italy:welcome',(.75,-8.9,0),(1.1,-12))
        who('germany:lapel',(-3.9,-1.2,0),(0,0));who('france:table',(3.95,1.2,0),(0,0))
def crowd():
    who('germany:folded',(-1.2,-3.75,0),(0,20));who('turkey:stand',(-.1,-3.9,0),(0,20))
PARTS=[(hall,'hall'),(gallery,'gallery'),(west,'garden'),(tub,'tub'),(bath,'bath'),(dining,'dining'),(vault,'vault'),(skins,'skins')]
PARTS+=dict(shell=[(shellA,'sh'),(dockA,'dock'),(prow,'prow')],look=[(lookB,'lk'),(crowd,'cr'),(shell,'shell')],hide=[(mapdoor,'md'),(hidden,'hd'),(prow,'prow'),(shell,'shell')])[PLAN]
'''
exec(compile(_b,'wheelbuild.py','exec'))
bpy.context.view_layer.update()
Ma=DA@SH;Mb=DB@Tr(0,16.6,0);la=lambda x,y,z:tuple(Ma@Vector((x,y,z)));lb=lambda x,y,z:tuple(Mb@Vector((x,y,z)))
V3=dict(ain=(la(-.95,-1.35,1.78),la(.55,2.0,1.95),100),aback=(la(1.35,-.35,1.85),la(-3.2,-.05,1.45),84),aout=(la(-8.5,-10.5,1.9),la(-.5,0,1.7),62),afar=((27,-47,10),(41,0,3.5),72),
 bin=(lb(.35,-2.35,1.80),lb(-.05,2.2,1.75),98),bback=(lb(.25,1.10,1.90),lb(-.02,-3.5,1.45),84),bout=(lb(-7.5,-9.5,2.2),lb(.6,0,1.5),62),bhall=((-.65,-6.6,1.95),(0,10,2.6),84),bpier=((.62,10.6,1.75),lb(0,0,2.2),70),
 hclosed=((-1.9,-4.9,1.75),(1.0,-10,1.55),80),hopen=((-.9,-5.6,1.75),(1.1,-10,1.55),80),hin=((1.75,-14.75,1.92),(1.1,-9.9,1.55),88),hstars=((.1,-10.95,1.80),(2.3,-14.4,1.75),98))
X=int(os.environ.get('SIZE',1600));S.cycles.samples=int(os.environ.get('SPP',48));S.render.resolution_x,S.render.resolution_y=X,X*9//16;S.view_settings.exposure=float(os.environ.get('EXP',.55));S.cycles.transparent_max_bounces=24;S.render.use_persistent_data=True
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_end=5000;c.clip_start=.05
for v in VIEWS:
    e,a,f=V3[v];co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(a)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/tmp/bld/out/d_{v}.png';bpy.ops.render.render(write_still=True);print('done',v,flush=True)
