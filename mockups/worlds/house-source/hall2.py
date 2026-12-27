# Second rough shape of the villa's main room: open all the way round, so the valley shows from nearly everywhere.
# One solid piece only (the fireplace and hanging map in the middle of the back); balcony on slim columns; the bridge leads to a lookout of its own.
# Run: [SUNK=1] python hall.py 0,1,2 . Units metres, +Y is the open side that looks at the valley.
import os
_s=open('/tmp/bld/station.py').read();exec(compile(_s[:_s.index('# ================= the hall')],'station.py','exec'))
_b=_s.index('def beam(');exec(_s[_b:_s.index('sp=lambda',_b)]);sp=lambda p,k=6:spl(p,k)
SUNK=bool(os.environ.get('SUNK'));HR=9.6;TZ=-.90 if SUNK else 0;ring=lambda r,c=(0,0),n=96:[(c[0]+r*sin(2*pi*i/n),c[1]+r*cos(2*pi*i/n)) for i in range(n)][::-1]
mat('aqua',(.05,.30,.33),.08,.05);mat('fire',(1,.42,.10),.5,14);mat('curtain',(.42,.12,.07),.9);textured('fabric','#2f6478','t_plaster.jpg',.35,.9);textured('stone','#c8bdac','t_stone.jpg',1.5,.5)
for k,c in(('p1',(.42,.075,.05)),('p2',(.10,.115,.32)),('p3',(.12,.36,.58)),('p4',(.09,.10,.11)),('p5',(.15,.32,.11)),('p6',(.38,.27,.44)),('p7',(.72,.36,.04))):mat(k,c,.6)
def person(x,y,a,m,z=0,sit=False):
    h=.80 if sit else 1.0;lathe(sp([(.0,0),(.24,.0),(.235,.10),(.19,.55*h),(.205,1.02*h),(.215,1.22*h),(.15,1.38*h),(.06,1.44*h),(0,1.44*h)],3),m,(x,y,z),n=24);lathe([(sin(t)*.125,-cos(t)*.145) for t in np.linspace(0,pi,13)],'linen',(x,y,z+1.60*h),n=20)
def cushion(r0,r1,a0,a1,z,m,c=(0,0),h=.16):o=arc(r0,r1,a0,a1,z,z+h,m,.05,seg=3);return mv(o,*c)
# ---- floor with a round well in it: the lounge in front, or the table itself ----
PC=(0,6.05);PR=2.35
well=ring(4.75) if SUNK else ring(PR,PC);slab(ring(HR+.35,n=96),-.45,0,'stone',.07,2,hole=well)
if SUNK:
    for r1,r0,z in((4.78,3.98,-.30),(4.00,3.20,-.60)):slab(ring(r1),z-.4,z,'oak',.02,1,hole=ring(r0))
    slab(ring(3.3),-1.3,-.90,'stone',.02,1)
    for r in(4.75,3.98,3.20):pass
    for a0 in range(-150,180,60):
        cushion(4.10,4.68,rad(a0+4),rad(a0+40),-.30,'fabric' if (a0//60)%2 else 'linen',h=.10)
    for a in(-128,-68,52,112):o=pillow(.23,.12,'coral' if a in(-68,112) else 'linen',8);x,y=P(4.55,rad(a));o.matrix_world=Matrix.Translation((x,y,-.02))@Euler((rad(14),0,-rad(a))).to_matrix().to_4x4()
else:
    slab(ring(PR+.02,PC),-1.1,-.72,'oak',.0);o=arc(PR-.02,PR+.12,0,2*pi-.001,-.74,.03,'oak',.02,n=72,cap=False);mv(o,*PC)
    G=(rad(-148),rad(148));o=arc(1.42,PR-.02,*G,-.72,-.36,'walnut',.02);mv(o,*PC);cushion(1.38,PR-.30,*G,-.36,'fabric',PC,.13);cushion(PR-.36,PR-.02,*G,-.36,'fabric',PC,.40)
    for a,m in((-120,'coral'),(-104,'linen'),(-40,'linen'),(38,'coral'),(56,'linen'),(118,'linen')):o=pillow(.23,.12,m,8);x,y=P(PR-.52,rad(a));o.matrix_world=Matrix.Translation((PC[0]+x,PC[1]+y,.02))@Euler((rad(16),0,-rad(a))).to_matrix().to_4x4()
    for i,z in enumerate((-.24,-.48)):o=arc(PR-.38-.34*i,PR+.03,rad(158),rad(202),-.8,z,'oak',.02);mv(o,*PC)
    lathe(fillet([(0,0),(.42,0),(.62,.20),(.66,.34),(.56,.34),(.50,.24),(0,.22)],.04),'stone',(*PC,-.72),n=40)
    for i in range(7):a=i*.9;lathe(spl([(.0,.0),(.07,.05),(.05,.20),(.0,.42+.1*sin(i*2.1))],4),'fire',(PC[0]+cos(a)*.20*(i>0),PC[1]+sin(a)*.20*(i>0),-.48),n=10)
o=arc(3.55,3.62,0,2*pi-.001,-.02,.006,'brass',0,n=72,cap=False) if not SUNK else None
if not SUNK:arc(0,3.55,0,2*pi-.001,-.02,.004,'oak',0,n=72,cap=False)
# ---- the war table ----
BW,BD=3.40,3.12
slab(sq(BW/2+.27,BD/2+.27,6,72),TZ+.74,TZ+.88,'oak',.055,3,hole=sq(BW/2-.008,BD/2-.008,30,72));slab(sq(BW/2+.04,BD/2+.04,30,40),TZ+.76,TZ+.82,'walnut',0);lathe(fillet([(0,0),(.80,0),(.92,.05),(1.05,.30),(1.42,.62),(1.62,.745)],.12,3),'oak',(0,0,TZ),n=44)
def board(V,name='board',flip=False):
    q=new(name,V,[(0,1,2,3)]);u=q.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',w) for i,w in enumerate(((1,0),(0,0),(0,1),(1,1)) if flip else ((0,0),(1,0),(1,1),(0,1)))]
    m=bpy.data.materials.get('board') or bpy.data.materials.new('board');m.use_nodes=True
    if not m.node_tree.nodes.get('BI'):t=m.node_tree.nodes.new('ShaderNodeTexImage');t.name='BI';t.image=bpy.data.images.load('/tmp/bld/board.png');m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    q.data.materials.append(m)
z=TZ+.872;board([(-BW/2,-BD/2,z),(BW/2,-BD/2,z),(BW/2,BD/2,z),(-BW/2,BD/2,z)])
# ---- the balcony: a deep crescent over the back half, with nooks under it ----
def ND(a,r,f=0):x,y=P(r,rad(a));return Matrix.Translation((x,y,0))@Matrix.Rotation(-rad(a)+f,4,'Z')  # local +y points outwards
def put(o,M):o.matrix_world=M@o.matrix_world;return o
BZ=3.05;BA=(rad(98),rad(262));RI=6.35
arc(RI,HR+.2,*BA,BZ-.26,BZ,'oak',.03,n=60);arc(RI-.05,RI+.05,*BA,BZ-.30,BZ+.03,'walnut',.02,n=60);arc(RI+.25,RI+.29,rad(100),rad(260),BZ-.275,BZ-.262,'glow',0,n=60,cap=False)
arc(RI+.02,RI+.13,*BA,BZ+1.03,BZ+1.09,'walnut',.02,n=60)
for i in range(83):a=BA[0]+(BA[1]-BA[0])*(i+.5)/83;x,y=P(RI+.07,a);tube([(x,y,BZ),(x,y,BZ+1.04)],.013,'oak',6)
# slim columns instead of walls, and a rail along the outside edge
for a in(104,128,152,208,232,256):
    x,y=P(RI+.42,rad(a));lathe(fillet([(0,0),(.13,0),(.12,BZ-.26),(0,BZ-.26)],.02),'oak',(x,y,0),n=16);x,y=P(HR-.15,rad(a));lathe(fillet([(0,0),(.12,0),(.11,5.35),(0,5.35)],.02),'oak',(x,y,0),n=16)
def rail(a0,a1,r,z=0,plant=False):
    arc(r-.055,r+.055,rad(a0),rad(a1),z+1.02,z+1.08,'walnut',.02)
    k=int(abs(a1-a0)/3.0)
    for i in range(k+1):x,y=P(r,rad(a0+(a1-a0)*i/k));tube([(x,y,z),(x,y,z+1.03)],.011,'brass',5)
rail(97,160,HR+.12);rail(200,262,HR+.12);rail(98,262,HR+.08,BZ)
# the one solid piece: a stone hearth, open on both sides, with the hanging map on the front
M=ND(180,HR);put(box(-1.75,1.75,-1.45,-.35,0,BZ-.25,'stone',.06,3),M);put(box(-.85,.85,-.34,-.30,.45,1.25,'ink',.04),M)
# behind it, a bench by the fire that looks out over the valley
for i in range(8):put(lathe(spl([(.0,.0),(.075,.06),(.05,.22),(.0,.44+.09*sin(i*2.3))],4),'fire',(-.6+.17*i,-.25,.47),n=10),M)
# left: a deep window bench along the edge. Right: a tall counter to lean on, facing the view
for a0,a1 in((208,250),):
    arc(HR-.95,HR-.08,rad(a0),rad(a1),0,.34,'walnut',.03);cushion(HR-.98,HR-.10,rad(a0),rad(a1),.34,'coral',h=.14)
    for q,m in((212,'linen'),(219,'fabric'),(233,'linen'),(241,'coral'),(247,'linen')):o=pillow(.25,.13,m,8);x,y=P(HR-.22,rad(q));o.matrix_world=Matrix.Translation((x,y,.72))@Euler((rad(-14)*0+rad(12),0,-rad(q))).to_matrix().to_4x4()
arc(HR-.52,HR+.02,rad(112),rad(150),1.02,1.10,'stone',.03,seg=3);arc(HR-.36,HR-.10,rad(113),rad(149),0,1.02,'oak',.02)
for i in range(5):x,y=P(HR-.25,rad(116+i*7.5));lathe(fillet([(0,0),(.04,0),(.045,.16),(.018,.21),(.018,.27),(0,.27)],.01),['zell','coral','brass','linen'][i%4],(x,y,1.10),n=12)
for a in(118,131,144):x,y=P(HR-.3,rad(a));lathe([(sin(t)*.10,-cos(t)*.13) for t in np.linspace(0,pi,11)],'globe',(x,y,2.15),n=16);tube([(x,y,2.27),(x,y,2.8)],.005,'brass',4)
# ---- the stair, curved along the right wall up to the balcony ----
NS=17;A0,A1=rad(48),rad(97)
for i in range(NS):
    a=A0+(A1-A0)*i/NS;z=BZ*(i+1)/NS;arc(7.75,HR+.05,a,a+(A1-A0)/NS+.018,z-.10,z,'oak',.012);x,y=P(7.82,a+.02);tube([(x,y,z),(x,y,z+1.0)],.012,'oak',6)
V=[];tube([Vector((*P(7.82,A0+(A1-A0)*t),BZ*(t*NS+1)/NS+1.0)) for t in np.linspace(0,1,20)],.032,'walnut',8)
for a in(52,66,80):x,y=P(HR-.02,rad(a));tube([(x,y,-.3),(x,y,BZ*(a-48)/49+.1)],.07,'oak',10)
# ---- the stream: in from the back left, under a little bridge, and off the edge ----
path=[Vector((x-20,y,0)) for x,y in spl([(P(q,rad(a))[0]+20,P(q,rad(a))[1]) for q,a in((9.75,-97),(8.15,-84),(7.35,-66),(7.75,-48),(9.9,-37))],8)]
def ribbon(o0,o1,z,m):
    V=[];n=len(path)
    for i,p in enumerate(path):t=(path[min(i+1,n-1)]-path[max(i-1,0)]).normalized();s=Vector((t.y,-t.x,0));V+=[p+s*o0+Vector((0,0,z)),p+s*o1+Vector((0,0,z))]
    F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)];o=new('rib',V,F);bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update();bm.faces.ensure_lookup_table()
    if bm.faces[0].normal.z<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    bm.to_mesh(o.data);bm.free();return o
if True:
    reg(ribbon(-.62,.62,.02,'aqua'),'aqua')
    for s in(-1,1):o=ribbon(s*.60,s*.80,.07,'stone');q=o.modifiers.new('s','SOLIDIFY');q.thickness=.09;reg(o,'stone')
    r=np.random.default_rng(2)
    for i in range(16):p=path[r.integers(2,len(path)-2)];lathe([(sin(t)*1.,-cos(t)*.55) for t in np.linspace(0,pi,8)],'stone',n=10).matrix_world=Matrix.Translation((p.x+r.uniform(-.45,.45),p.y+r.uniform(-.45,.45),.02))@Matrix.Scale(r.uniform(.08,.17),4)
    b=path[len(path)//2];_o=Vector((*P(1,rad(-66)),0));d=Vector((-_o.y,_o.x,0));an=atan2(d.y,d.x) if 'atan2' in globals() else math.atan2(d.y,d.x);Mb=Matrix.Translation(b)@Matrix.Rotation(an-pi/2,4,'Z')
    LK=P(12.3,rad(-66));LKR=3.0
    for i in range(13):t=-1+2*i/12;put(box(t*1.15-.092,t*1.15+.092,-.65,.65,.10+.22*(1-t*t),.15+.22*(1-t*t),'oak',.012),Mb)
    for s in(-1,1):put(tube([(t*1.2,s*.62,.10+.22*(1-t*t)+.55*(1-t**4)) for t in np.linspace(-1,1,15)],.028,'walnut',8),Mb)
    for i in range(3,len(path)-3,5):leafy(path[i].x-1.05,path[i].y+.15,0,9,.42,.05,.16,300+i,'leaf3')
# ---- the lookout across the bridge: a round terrace of its own under a small tree, open to the valley on every side ----
_lk=[(LK[0]+LKR*sin(2*pi*i/96),LK[1]+LKR*cos(2*pi*i/96)) for i in range(96)][::-1];slab(_lk,-.45,.0,'stone',.07,2);slab([((x-LK[0])*.93+LK[0],(y-LK[1])*.93+LK[1]) for x,y in _lk],-.02,.012,'oak',0)
_k=P(9.55,rad(-66));put(box(-1.7,1.7,-1.1,1.1,-.42,-.01,'stone',.05),Matrix.Translation((_k[0],_k[1],0))@Matrix.Rotation(rad(66),4,'Z'))
mv(arc(LKR-1.0,LKR-.12,rad(-150),rad(12),0,.34,'walnut',.03),*LK);cushion(LKR-1.02,LKR-.15,rad(-150),rad(12),.34,'fabric',LK,.14)
for q,m in((-140,'linen'),(-118,'coral'),(-70,'linen'),(-48,'linen'),(-8,'coral')):o=pillow(.25,.13,m,8);x,y=P(LKR-.28,rad(q));o.matrix_world=Matrix.Translation((LK[0]+x,LK[1]+y,.72))@Euler((rad(12),0,-rad(q))).to_matrix().to_4x4()
mv(arc(LKR-.10,LKR+.01,rad(-160),rad(60),1.02,1.08,'walnut',.02),*LK)
for i in range(24):x,y=P(LKR-.04,rad(-160+i*9.5));tube([(LK[0]+x,LK[1]+y,0),(LK[0]+x,LK[1]+y,1.03)],.011,'brass',5)
lathe(fillet([(0,0),(.30,0),(.22,.06),(.16,.32),(.50,.36),(.52,.40),(0,.42)],.02),'walnut',(LK[0]-.3,LK[1]+.1,.01),n=30)
_t=(LK[0]+1.15,LK[1]-2.15);lathe(fillet([(.62,-.02),(.64,.36),(.58,.40),(.46,.40),(.44,.28)],.03),'stone',(*_t,0),n=30);lathe([(.45,.30),(0,.36)],'moss',(*_t,0),n=18);tree(Vector((*_t,.32)),Vector((-.22,.16,1)),1.55,.075,11,110,1.0,'blossom')
# ---- front edge: planted, with a rail at elbow height to lean on ----
for a0,a1 in((-30,44),):
    arc(HR-.30,HR+.18,rad(a0),rad(a1),0,.38,'plaster',.05);arc(HR+.02,HR+.13,rad(a0),rad(a1),1.02,1.08,'walnut',.02)
    for i in range(int((a1-a0)/3.4)):a=rad(a0+1.2+i*3.4);x,y=P(HR-.06,a);leafy(x,y,.34,6,.30,.035,.10,400+i+int(a0),['leaf','leaf3'][i%2]);x,y=P(HR+.08,a);tube([(x,y,.36),(x,y,1.03)],.010,'brass',5)
# ---- branching timber columns that carry the front of the roof ----
RZ=5.35
for a in(-88,-40,0,40,76) if 0 else (-84,-28,26,74):
    x,y=P(HR+.05,rad(a));b=Vector((x,y,0));f=Vector((x,y,2.7));tube([b,b+Vector((0,0,1.4)),f],lambda t:.155-.045*t,'oak',12)
    for da,rr,zz in((-11,HR+.55,RZ+.05),(11,HR+.55,RZ+.05),(-7,HR-2.4,RZ+.72),(7,HR-2.4,RZ+.72)):e=Vector((*P(rr,rad(a+da)),zz));tube([f-Vector((0,0,.15)),f.lerp(e,.45)+Vector((0,0,.22)),e],lambda t:.085-.035*t,'oak',8)
# ---- roof: a shallow timber shell, high in the middle, open to the sky over the table ----
sh=sp([(HR+1.5,RZ-.35),(HR-.2,RZ+.30),(7.4,RZ+.95),(5.2,RZ+1.42),(2.75,RZ+1.62)],5)
lathe(sh,'oak',(0,0,0),n=96);lathe([(HR+1.5,RZ-.35),(HR+1.6,RZ-.25),(HR+1.4,RZ-.10),(7.4,RZ+1.22),(5.2,RZ+1.68),(2.75,RZ+1.88)],'plaster',(0,0,0),n=96);lathe([(2.75,RZ+1.60),(2.75,RZ+1.88)],'plaster',(0,0,0),n=72);arc(2.68,2.92,0,2*pi-.001,RZ+1.50,RZ+1.62,'walnut',.03,n=72,cap=False)
for i in range(36):beam([(q,z-.05) for q,z in sh],.06,.15,'walnut',2*pi*(i+.5)/36)
arc(2.95,3.00,0,2*pi-.001,RZ+1.52,RZ+1.535,'glow',0,n=72,cap=False)
# ---- a second, upright map: woven, hanging from the balcony where everyone can read it without looking down ----
if True:
    w=2.95;h=w*BD/BW;z0=.34;M=ND(180,RI-.12);put(box(-w/2-.10,w/2+.10,-.05,.03,z0+h,z0+h+.09,'walnut',.02),M);put(box(-w/2-.05,w/2+.05,-.045,.025,z0-.05,z0,'walnut',.01),M);board([M@Vector((v[0],v[1],v[2])) for v in((w/2,-.03,z0),(-w/2,-.03,z0),(-w/2,-.03,z0+h),(w/2,-.03,z0+h))[::1]],flip=True) # a room can hide behind it
# ---- hanging nest seats, a tall tree, stools, telescope ----
x,y=P(7.0,rad(33));c=Vector((x,y,1.42));_f=Matrix.Translation(c)@Matrix.Rotation(rad(-33+180),4,'Z')
tube([_f@Vector((1.02*sin(t),0,1.12*cos(t))) for t in np.linspace(0,2*pi,34)],.034,'oak',8);tube([_f@Vector((.80*sin(t),-.42,.05+.90*cos(t))) for t in np.linspace(0,2*pi,30)],.020,'oak',6)
for i in range(18):t=2*pi*i/18;tube([_f@Vector((1.02*sin(t),0,1.12*cos(t))),_f@Vector((.80*sin(t),-.42,.05+.90*cos(t))),_f@Vector((.42*sin(t),-.66,.05+.46*cos(t)))],.011,'oak',5)
put(slab(sq(.72,.26,5,24),-.62,-.44,'linen',.07,3),_f@Matrix.Translation((0,-.16,0)));put(slab(sq(.60,.42,5,24),-.05,.09,'coral',.05,3),_f@Matrix.Translation((0,-.47,.10))@Matrix.Rotation(pi/2,4,'X'));tube([c+Vector((0,0,1.12)),(x,y,6.3)],.014,'walnut',5)
tx,ty=P(7.15,rad(-113));lathe(fillet([(1.0,-.02),(1.02,.42),(.94,.47),(.76,.47),(.72,.32)],.03),'stone',(tx,ty,0),n=40);lathe([(.74,.34),(.4,.41),(0,.43)],'moss',(tx,ty,0),n=24);tree(Vector((tx,ty,.4)),Vector((.10,.16,1)),2.05,.10,5,120,1.05,'leaf3')
for a in range(6):x,y=P(2.62,rad(35+a*60+(6 if a%2 else -6)));lathe(fillet([(0,.0),(.17,.0),(.21,.06),(.21,.31),(.20,.33)],.05),'oak',(x,y,TZ));lathe(fillet([(.205,.33),(.215,.36),(.205,.42),(.13,.445),(0,.45)],.03),'fabric',(x,y,TZ))
x,y=P(8.75,rad(12));lathe(fillet([(0,0),(.22,0),(.05,.06),(.04,1.25),(0,1.25)],.02),'walnut',(x,y,0),n=16);tube([(x-.32,y-.42,1.18),(x+.34,y+.45,1.50)],lambda t:.045+.03*t,'brass',14)
x,y=P(8.6,rad(40));pot(x,y,.38,.45);leafy(x,y,.38,18,.75,.10,.45,71)
# ---- people, so the size can be judged ----
for x,y,a,m,z,s in((-1.6,-2.35,0,'p1',TZ,0),(2.35,.7,0,'p3',TZ,0),(-2.45,.3,0,'p5',TZ,0))+(((4.05,1.6,0,'p7',0,0),(-1.1,-4.1,0,'p2',0,0)) if SUNK else ((PC[0]-1.55,PC[1]-.4,0,'p2',-.33,1),(PC[0]+1.1,PC[1]+1.2,0,'p7',-.33,1)))+((*P(6.85,rad(222)),0,'p6',BZ,0),(*P(6.9,rad(228)),0,'p4',BZ,0),(*P(8.55,rad(131)),0,'p4',0,0),(LK[0]-1.5,LK[1]+1.05,0,'p3',-.31,1)):person(x,y,a,m,z,s)
# ---- light: the villa's low sun and its painted valley ----
sd=Vector((sin(rad(-74))*cos(rad(31)),cos(rad(-74))*cos(rad(31)),sin(rad(31))));su=bpy.data.lights.new('sun','SUN');su.energy=5.4;su.color=(1,.81,.57);su.angle=.03;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=sd.to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links
im=bpy.data.images.load('/tmp/bld/out/pano_small.exr');im.colorspace_settings.name='Linear Rec.709';ev=N.new('ShaderNodeTexEnvironment');ev.image=im;mp=N.new('ShaderNodeMapping');tc=N.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value=(0,0,-pi/2);L.new(tc.outputs['Generated'],mp.inputs[0]);L.new(mp.outputs[0],ev.inputs[0]);gm=N.new('ShaderNodeGamma');hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=1.35;L.new(ev.outputs[0],gm.inputs[0]);L.new(gm.outputs[0],hs.inputs['Color']);lq=N.new('ShaderNodeLightPath');mq=N.new('ShaderNodeMix');mq.data_type='RGBA';L.new(lq.outputs[0],mq.inputs[0]);L.new(ev.outputs[0],mq.inputs[6]);L.new(hs.outputs[0],mq.inputs[7]);gm.inputs[1].default_value=1.7;L.new(mq.outputs[2],N['Background'].inputs[0]);N['Background'].inputs[1].default_value=1.05;lp=N.new('ShaderNodeLightPath');mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=1.05;mr.inputs[4].default_value=.62;L.new(lp.outputs[0],mr.inputs[0]);L.new(mr.outputs[0],N['Background'].inputs[1])
for p,e,c,q in(((0,-1.5,5.6),240,(1,.84,.64),1.2),((*P(9.75,rad(180)),.95),40,(1,.5,.2),.25),((*P(8.6,rad(131)),2.2),30,(1,.76,.48),.25),((*P(8.2,rad(228)),2.4),30,(1,.78,.5),.25),((*P(5.6,rad(180)),2.5),40,(1,.84,.64),.4),((*P(8.0,rad(185)),5.2),110,(1,.82,.6),.8))+((((PC[0],PC[1],.1),30,(1,.48,.18),.3),) if not SUNK else ()):l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p
S.render.engine='CYCLES';S.cycles.max_bounces=5;S.cycles.sample_clamp_indirect=2.;S.cycles.use_denoising=True;S.cycles.samples=int(os.environ.get('SPP',18));S.render.resolution_x,S.render.resolution_y=1120,630;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.75
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co
CAM=(((1.9,-4.9,1.75),(-1.5,3,1.72),100),((2.9,-6.95,BZ+1.72),(-1.6,3.4,.75),98),((.3,9.0,1.80),(-.5,-3.5,1.9),102),((-4.3,2.4,1.75),(LK[0],LK[1]+.3,1.0),92),((.5,1.5,1.70),(*P(9,rad(236)),1.5),98),((LK[0]-.5,LK[1]+1.1,1.68),(1.4,-1.2,1.7),96),((2.0,4.0,1.72),(*P(7.0,rad(33)),1.45),72))
tr=sum(len(p.vertices)-2 for o in OBJ for p in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons);print('ROUGH TRIS',tr)
for i in map(int,sys.argv[1].split(',')):
    e,a,f=CAM[i];co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(a)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.render.filepath='/tmp/bld/out/v%d.png'%i;bpy.ops.render.render(write_still=True)
