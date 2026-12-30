# The liner airship: the rooms you can walk in on the Iron Wheel, laid out like an ocean liner and hung under a hull that could fly. Concept pictures only (30 Dec 2026); nothing baked or playable.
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
patch("slab([(-W-.5,Y0-.4),(W+.5,Y0-.4),(W+.5,Y1+.4),(W*.6,Y1+2.2),(-W*.6,Y1+2.2),(-W-.5,Y1+.4)],-3.6,-.41,'hull',0);","")
patch("J=(-5.6,3.6)  # the wings open here","J=(-.1,-.1)")                                                     # no wings: glass along both sides
patch("a,b,-.4,.9,'hull',bev=0);[tube([(s*W,a,z)","a,b,-.4,.22,'cream_',bev=0);[tube([(s*W,a,z)")              # low sills, so the land shows from the table
patch("dinner('smoked','iron',seat='wicker',wood='ebony')","dinner('smoked','iron',seat='',wood='ebony')")      # one stands at the war table
patch("wallh(Tr(0,Y0,0)@Rz(180)@Tr(0,-.02,0),[(-W,0),(W,0),(W,G),(-W,G)],circ(1.12,3.7,1.32),(3.7,1.32),'oak2')",
 "wallh(Tr(0,Y0,0)@Rz(180)@Tr(0,-.02,0),[(1.2,0),(W,0),(W,G),(1.2,G)],circ(1.12,3.7,1.32),(3.7,1.32),'oak2');wallh(Tr(0,Y0,0)@Rz(180)@Tr(0,-.02,0),[(-W,0),(1.2,0),(1.2,G),(-W,G)],door_(.85,2.45),(0,1.1),'oak2');put(tube([(x,.0,z) for x,z in door_(.89,2.5)],.055,'brass',7),Tr(0,Y0+.03,0))")  # a way aft beside the vault
patch("for x in np.arange(-.9,7.2,1.35)","for x in np.arange(1.75,7.2,1.35)")
patch("B_(I4,-1.6,.6,Y0+.15,Y0+.7,0,.45,'leatherg',bev=.06,seg=2);B_(I4,-1.6,.6,Y0+.06,Y0+.25,.4,.95,'leatherg',bev=.06,seg=2)","pass")
patch("for x in(-5.4,0,4.0):lamp((x,-8.2,2.72)","for x in(-5.4,4.0):lamp((x,-8.2,2.72)")
patch("sign(WM(-18.94,1.55,1.62)@Rz(90)@Rx(90))","pass")                                                        # the sign hangs only inside the bath
patch(";[rail([WP(s,WS+.1),WP(s,5.8)]) for s in(-14.4,-12.8)]","")                                             # the way to the ball crosses the promenade
patch("H=[(-12,10,24),(101.5,-2,17.5),(0,90,66 if TA=='plan' else 9)]","H=[(-102,10,24),(11.5,-2,17.5),(0,90,66 if TA=='plan' else 9)]")
patch("with roof():lathe([(R*1.03*cos(e),1.1+R*1.03*sin(e)) for e in np.linspace(-.3,1.40,18)],'white2',tuple(c-Vector((0,0,1.1))),n=48) if TA!='bath' else None","dome_(R*1.03,c,H,'white2',72,36,lo=-17);hoop(R*1.03,c,-102,10,24,.16,'brass')")
patch("e=Vector(EYE) if TA=='bath' else WP(-20,0,1.7)","e=BATHEYE")
patch("B_(I4,-1.1,1.1,Y1,14.7,-.14,-.004,'smoked',bev=0);","")
patch("rail([(-1.1,Y1+.1,0),(-1.1,13.95,0)]);rail([(1.1,Y1+.1,0),(1.1,13.95,0)]);","")
patch("max(t,t*1.06),-.4,.45 if t>0 else .8,'hull')","max(t,t*1.06),-.4,.35,'cream_')")
patch("if not inside:bullet(M@Tr(0,0,2.6),1.32,'p4')","BUL=len(OBJ);bullet(M@Tr(0,0,3.6),1.34,'p4');BULL.extend(OBJ[BUL:])");BULL=[]
patch("[(r-.05,-.3),(r-.03,.16),(r+.10,.20),(r+.17,.12),(r+.17,-.1)]","[(r-.05,-.18),(r-.03,.16),(r+.10,.20),(r+.17,.12),(r+.17,-.1)]")
patch("def folk(x,y,m,z=0,a=0):person(x,y,a,m,z)","def folk(x,y,m,z=0,a=0):pass")                               # the seven characters come later, in person
patch("dome_(R,c,H,'hamm',72,36,lo=-17)","dome_(R,c,H,'hamm',72,36,lo=-17)")
__file__=WW;_i0=_w.index("TA=os.environ.get('TAKE','hall')");exec(compile(_w[:_w.index('DAYL=dict(')].replace("TA=os.environ.get('TAKE','hall')","TA='liner'"),'wheelworld.py','exec'));__file__=os.path.join(HERE,'liner.py')
mat('cream_',(.80,.77,.69),.55);mat('cream3',(.80,.76,.67),.7);mat('keel',(.030,.105,.082),.42);mat('goldp',(.62,.42,.14),.35);MATS['goldp'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.6;mat('rust',(.52,.13,.055),.8);mat('win2',(.10,.15,.17),.12);mat('rope',(.45,.37,.24),.9);mat('black_',(.02,.02,.022),.5)
textured('teak','#c08c58','t_oak.jpg',1.7,.45);speckle('lawn',(.045,.105,.022),(.110,.190,.050),7)
def planks(n,base,w=.14):  # a scrubbed deck: caulked planks along the ship
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,pi/2);L.new(g.outputs['Position'],mp.inputs[0]);k=N.new('ShaderNodeTexBrick');k.inputs['Scale'].default_value=1;k.inputs['Brick Width'].default_value=3.2;k.inputs['Row Height'].default_value=w;k.inputs['Mortar Size'].default_value=.006;k.inputs['Mortar Smooth'].default_value=.1;k.inputs['Bias'].default_value=0;k.inputs['Color1'].default_value=(*[c*.86 for c in base],1);k.inputs['Color2'].default_value=(*[min(1,c*1.12) for c in base],1);k.inputs['Mortar'].default_value=(.05,.035,.02,1);L.new(mp.outputs[0],k.inputs['Vector']);t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(TX+'t_oak.jpg');t.projection='BOX';mq=N.new('ShaderNodeMapping');mq.inputs['Scale'].default_value=(.5,.5,.5);L.new(g.outputs['Position'],mq.inputs[0]);L.new(mq.outputs[0],t.inputs[0]);x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=.6;L.new(k.outputs[0],x.inputs[6]);L.new(t.outputs[0],x.inputs[7]);L.new(x.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.62;MATS[n]=m
planks('deckp',(.60,.40,.23))
def cloth(n,out,glow,k):  # doped cotton over the frame: matt and a little uneven outside; light soaks through inside
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.62;g=N.new('ShaderNodeNewGeometry');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=.22;t.inputs['Detail'].default_value=5;L.new(g.outputs['Position'],t.inputs['Vector']);q=N.new('ShaderNodeMix');q.data_type='RGBA';q.inputs[6].default_value=(*[c*.90 for c in out],1);q.inputs[7].default_value=(*[min(1,c*1.05) for c in out],1);L.new(t.outputs[0],q.inputs[0]);L.new(q.outputs[2],b.inputs['Base Color']);MATS[n]=m
cloth('hullc',(.80,.765,.67),(1,.8,.5),.2);cloth('hullg',(.035,.135,.105),(1,.8,.5),.2)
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
hall();gallery();vault();moved(prow,LOOK)
FR[0]='din';dining();FR[0]='gar';BATHEYE=WP(-20.4,0,1.7);west();tub();bath();M=WM(-24,0);D=M@Rz(0);_s=M@Tr(0,0,0)
FR[0]='shell';shell();FR[0]='gar'
light((0,2,6.5),30,(1,.86,.66),1.)
def wallsign(M,x,y,z):  # flat against the round wall, turned to the middle of the room
    n=Vector((-x,-y,0)).normalized();u=Vector((0,0,1));e=u.cross(n);sign(M@Matrix(((e.x,0,n.x,x),(e.y,0,n.y,y),(0,1,0,z),(0,0,0,1))))
wallsign(WM(-24,0),-2.62,-2.62,2.02)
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
        e=max(0,(y-9.6)/(BOWY-9.6));f=max(0,(-37-y)/(-37-STY));d=1-.45*e**2-.55*f**2
        for u,z in rows:
            zz=z*(d if z<-1.2 else 1);rk=(-zz)*.55*e**3;V.append((wd(y)*u*(1-.30*e*(1-u)),0,0,y,zz,rk))
    out=[]
    for s in(-1,1):
        P_=[(s*a,y-rk+(.35*-zz if y<-49 else 0),zz) for a,_,_,y,zz,rk in V];F=[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(n-1) for j in range(k-1)];out.append(reg(new('body',P_,F if s>0 else [q[::-1] for q in F]),m))
    return out
def notch(o):  # the bow sheer strake is left out where the lower foredeck lies behind it? no: it stays as the bulwark
    return o
bodyrows([(1.0,.0),(1.012,-.4),(1.012,-1.35),(1.0,-1.62)],'cream_');bodyrows([(1.006,-1.62),(1.0,-1.72)],'goldp');bodyrows([(1.0,-1.72),(.965,-2.4),(.86,-3.1),(.64,-3.65),(.34,-3.95),(0,-4.05)],'keel')
def ringat(z,out=.03,y0=STY,y1=BOWY):
    e=[(y,max(0,(y-9.6)/(BOWY-9.6))) for y in YS if y0<=y<=y1];return [Vector(((wd(y)+out)*1.012,y-(-z)*.55*q**3,z)) for y,q in e]
for z,r,m in((-.02,.075,'smoked'),(-1.67,.05,'brass')):
    P_=ringat(z);tube(P_,r,m,6);tube([Vector((-p.x,p.y,p.z)) for p in P_],r,m,6)
for y in np.arange(-46,21,2.1):  # portholes with brass rims, plate seams with rivets
    w0=(wd(y+.05)-wd(y-.05))/.1;a=math.degrees(math.atan(w0))
    for s in(-1,1):
        e=max(0,(y-9.6)/(BOWY-9.6));N_=Vector((s,-w0,0)).normalized();c=Vector((s*(wd(y)*1.012+.005),y-.85*.55*e**3,-.85));Q=Matrix.Translation(c)@N_.to_track_quat('Z','Y').to_matrix().to_4x4()
        if abs(wd(y))<2:continue
        L_(Q,[(.24,.004),(.24,.04),(.32,.04),(.32,.004)],'brass',18);L_(Q,[(.25,.012),(0,.012)],'win',16)
        p=y+1.05;rivets([(s*(wd(p)*1.012+.004),p,z) for z in np.arange(-1.5,-.15,.22)],'cream_',.022)
# ---- decks
def deckpoly(y0,y1,inset=.0,n=60):Y_=[y for y in np.linspace(y0,y1,n)];return [(wd(y)-inset,y) for y in Y_]+[(-(wd(y)-inset),y) for y in Y_[::-1]]
slab(deckpoly(STY+.02,-10.2,.02),-.16,-.02,'deckp',0);slab(deckpoly(9.9,BOWY-1.3,.10),FD-.12,FD,'deckp',0)
for s in(-1,1):slab([(s*7.4,-10.3),(s*(HB-.02),-10.3),(s*(HB-.02),10.3),(s*7.4,10.3)][::s],-.16,-.02,'deckp',0)
B_(I4,-HB+.1,HB-.1,9.95,10.12,FD-.1,-.02,'cream_',bev=0)
for i in range(6):B_(I4,-1.5,1.5,10.05+.30*i,10.37+.30*i,FD,FD*(i+1)/6.,'smoked' if i%1==0 else 'deckp',bev=0)
[tube([(s*1.5,10.05,.98),(s*1.5,11.85,FD+.98)],.035,'brass',7) for s in(-1,1)];[tube([(s*1.5,y,z),(s*1.5,y,z+1.0)],.016,'white2',5) for s in(-1,1) for y,z in((10.05,-.02),(10.95,-.52),(11.85,FD))]
P_=[p for p in ringat(-.02,-.06,10.2,BOWY-.4)];  # the bulwark is the sheer strake itself; a rail runs on top of it
for s in(-1,1):rail([Vector((s*p.x,p.y,-.02)) for p in P_ if p.y<BOWY-1.6],h=.42,gap=1.0)
for i in range(5):B_(I4,-1.05,1.05,19.7-.30*i-.32,19.7-.30*i,FD,FD*(i)/5.-.012,'smoked',bev=0)
for s in(-1,1):tube([(s*1.05,19.6,.98),(s*1.05,18.1,FD+.98)],.03,'brass',7);[tube([(s*1.05,y,z),(s*1.05,y,z+.98)],.016,'white2',5) for y,z in((18.1,FD),(18.9,-.5),(19.6,0))]
# foredeck: bell, skylight, coiled ropes, benches
L_(Tr(0,14.6,FD),fillet([(0,0),(1.55,0),(1.55,.34),(1.42,.42),(1.42,.5)],.03),'white2',40);[put(tube([(1.42*cos(a),1.42*sin(a),.48),(0,0,1.02)],.035,'white2',5),Tr(0,14.6,FD)) for a in np.linspace(0,2*pi,13)[:-1]];put(tube([(.75*cos(a),.75*sin(a),.77) for a in np.linspace(0,2*pi,25)],.028,'white2',5),Tr(0,14.6,FD));L_(Tr(0,14.6,FD),[(1.40,.47),(0,1.0)],'win2',30);L_(Tr(0,14.6,FD),[(.1,1.0),(.1,1.1),(0,1.16)],'brass',12)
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
deckrail(-50.2,-10.7,-1,[(-40.2,-32.4)]);deckrail(-50.2,-10.7,1,[(-30.9,-27.1)])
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
for s,Y_ in((-1,(-13.2,-28.2)),(1,(-13.2,-36.4))):
    for y in Y_:davits(s*(HB-.25),y,s)
for s,Y_ in((-1,(-17.6,-18.7,-24.0,-25.1)),(1,(-17.6,-24.1,-32.6,-33.7,-39.6,-40.7))):
    for i,y in enumerate(Y_):deckchair(At(s*5.5,y,-.02,-s*90),('canvas','rosef','canvas','teal2')[i%4])
# ---------------------------------------------------------------- the two deckhouses and the trunks up to the hull, dressed as funnels
G=3.3
def bwin(x,y,z,s,w=.62,h=.95):  # a round-topped cabin window on a wall that faces x
    M=Tr(x,y,z)@Rz(-90*s)@Rx(90);p=[(-w/2,0),(w/2,0),(w/2,h-w/2)]+[(w/2*cos(t),h-w/2+w/2*sin(t)) for t in np.linspace(0,pi,9)[1:-1]]+[(-w/2,h-w/2)];put(slab(p,-.01,.02,'win2',0),M);put(tube([(a,b,.03) for a,b in p+[p[0]]],.035,'brass',5),M)
B_(I4,-7.35,-6.78,-15.9,-10.4,-.02,G-.12,'cream_',bev=0);B_(I4,-7.35,-.78,-15.9,-15.4,-.02,G-.12,'cream_',bev=0);B_(I4,1.55,7.35,-15.9,-10.4,-.02,G-.12,'cream_',bev=0)
B_(I4,-7.7,7.7,-16.1,-10.15,G-.14,G,'deckp',bev=0);B_(I4,-7.78,7.78,-16.18,-10.12,G-.20,G-.13,'cream_',bev=0)
[bwin(s*7.36,y,1.05,s) for s in(-1,1) for y in np.arange(-15.2,-10.6,1.12)]
B_(I4,-.78,1.55,-16.0,-10.2,.0,.012,'velvet',bev=0);B_(I4,1.50,1.55,-15.6,-10.6,0,G-.2,'oak2',bev=0);B_(I4,-.82,-.76,-15.6,-10.6,0,G-.2,'oak2',bev=0)
[tube([(x,-10.3,z),(x,-15.7,z)],.03,'brass',5) for x in(1.47,-.74) for z in(.95,)];lamp((.4,-13,2.55),36,G-.2)
rail([(-7.6,-10.3,G),(-7.6,-16.0,G),(7.6,-16.0,G),(7.6,-10.3,G)],'smoked')
WALLD=lambda y,th=.3:wallh(Tr(0,y,0)@Tr(0,-th,0),[(-4.1,0),(4.1,0)]+[(4.1*cos(t),.8+4.1*sin(t)) for t in np.linspace(0,pi,25)],door_(.78,2.35),(0,1.1),'oak2',th)
WALLD(DIN+.02,.12);WALLD(GAR+.30,.12)
for y in(DIN-.12,GAR+.16):put(tube([(x,0,z) for x,z in door_(.82,2.4)],.05,'brass',7),Tr(0,y,0));[put(tube([(r_*cos(t),0,.8+r_*sin(t)) for t in np.linspace(a_,pi-a_,28)],.035,'smoked',5),Tr(0,y,0)) for r_,a_ in((2.15,.25),(3.05,0.))]
L1,L0=DIN-11.5-.45,GAR+.20  # the lobby between dining room and garden, with a door to either side
B_(I4,-4.3,4.3,L0,L1,-.02,.012,'enc',bev=0);B_(I4,-4.35,4.35,L0-.02,L1+.05,2.95,3.25,'cream_',bev=0);[B_(I4,min(s*4.1,s*4.35),max(s*4.1,s*4.35),L0-.02,L1+.05,2.4,3.1,'cream_',bev=0) for s in(-1,1)]
[tube([(s*4.25,y,0),(s*4.25,y,3.0)],.09,'white2',7) for s in(-1,1) for y in(L0+.1,L1-.05)];lamp((0,LOB,2.5),40,2.95)
B_(I4,4.3,6.6,LOB-.8,LOB+.8,-.02,.012,'velvet',bev=0)
RAKE=.13;_up=len(OBJ)
HZC,HR,HL,HY=31.0,15.6,206.,-54.   # the hull: height of its middle line, radius, length, middle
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
hullpart('env',F,'hullc')
hp_=lambda a,Y,d=.03:Vector(((hr(Y)+d)*sin(a),Y,HZC-(hr(Y)+d)*cos(a)))  # a: from the keel, round to starboard
for i in range(NS):
    a=2*pi*(i+.5)/NS;_tube([HM@Vector((r*sin(a)*1.001,r*cos(a)*1.001,q)) for r,q in hs[6:-1:2]],.045,'cream3',4)
for y in np.arange(HY+HL/2-6,HY-HL/2+8,-9.2):_tube([hp_(2*pi*(k+.5)/NS,y,.02) for k in range(NS+1)],.055,'cream3',4)
for s in(-1,1):  # the liner's line along the hull: a green band edged in gold
    Y_=np.linspace(HY+HL*.485,HY-HL*.40,70);A0,A1=s*(1.5*2*pi/NS+2*pi*.0),0
    a0,a1=[2*pi*(k+.5)/NS for k in(4,5)];V_b=[hp_(s*a,y,.05) for y in Y_ for a in(a0,a1)];reg(new('band',V_b,[(2*i,2*i+1,2*i+3,2*i+2) if s>0 else (2*i,2*i+2,2*i+3,2*i+1) for i in range(len(Y_)-1)]),'hullg',smooth=False);[_tube([hp_(s*a,y,.06) for y in Y_],.10,'goldp',4) for a in(a0,a1)]
L_(Tr(0,HY+HL/2-1.2,HZC)@Rx(-90),[(hr(HY+HL/2-1.2-d)+.10,-d) for d in(4.2,3.4,2.6,1.8,1.1,.5,.0,-.5,-.8,-1.0,-1.1,-1.16)]+[(0,1.26)],'goldp',40)   # the brass nose cap with its mooring ring
for i in range(4):  # fins in two parts, each with its rudder
    s=15.;M=Tr(0,HY-HL*.385,HZC)@Ry(90*i);V=[(-.35,s*.95,HR*.55),(-.35,-s*.45,HR*.18),(-.35,-s*.45,HR*1.22),(-.35,-s*.05,HR*1.28)];V+=[(-a,b,c) for a,b,c in V];put(reg(new('fin',V,[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4)]),'hullc',smooth=False),M)
    V=[(-.25,-s*.49,HR*.22),(-.25,-s*.80,HR*.30),(-.25,-s*.80,HR*1.10),(-.25,-s*.49,HR*1.20)];V+=[(-a,b,c) for a,b,c in V];put(reg(new('rud',V,[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4)]),'hullg',smooth=False),M)
def funnel(y,z0,r=1.75,fy=1.45):
    top=HZC-hr(y-1.6)+1.0;n=40;A=lambda z:(0,y-(z-z0)*RAKE,z);prof_=[(z0,1.0,'cream_'),(z0+.5,1.0,'keel'),(z0+(top-z0)*.62,1.0,'goldp'),(z0+(top-z0)*.65,1.0,'cream_'),(z0+(top-z0)*.80,1.0,'goldp'),(z0+(top-z0)*.83,1.0,'keel'),(top,1.0,None)]
    for (za,ra,m),(zb,rb,_) in zip(prof_,prof_[1:]):
        V=[Vector(A(z))+Vector((r*cos(2*pi*i/n),r*fy*sin(2*pi*i/n),0)) for z in(za,zb) for i in range(n)];reg(new('fun',V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]),m)
    for z,q in((z0+.03,.12),(z0+.5,.05)):tube([Vector(A(z))+Vector(((r+.03)*cos(a),(r+.03)*fy*sin(a),0)) for a in np.linspace(0,2*pi,41)],q,'smoked' if q>.1 else 'brass',6)
    for s in(-1,1):tube([Vector(A(z))+Vector((s*(r+.13),0,0)) for z in(z0,top)],.05,'brass',6)
funnel(-13.0,G);funnel(-29.0,3.2,1.55)
# ---- what carries the weight besides: lattice struts and wire stays, like a liner's shrouds
def strut(p,q,w=.30,k=12,r=.045):
    p,q=Vector(p),Vector(q);d=(q-p).normalized();a=d.cross(Vector((0,1,0))).normalized()*w/2;b=d.cross(a).normalized()*w/2;C_=[a+b,a-b,-a-b,-a+b];[tube([p+c*.3,p.lerp(q,.12)+c,p.lerp(q,.88)+c,q+c*.3],r,'white2',5) for c in C_]
    for i in range(k):
        u,v=.12+.76*i/k,.12+.76*(i+1)/k
        for j in range(4):c0,c1=C_[j],C_[(j+1)%4];tube([p.lerp(q,u)+(c0 if i%2 else c1),p.lerp(q,v)+(c1 if i%2 else c0)],r*.55,'white2',4)
KEEL=lambda s,y,a=.62:hp_(s*a,y,-.25)
for y,yy in((10.1,14.5),(-10.3,-7.5),(-28.9,-30.5),(-42.6,-46.0)):
    for s in(-1,1):strut((s*(wd(y)-.15),y,.0),KEEL(s,yy),.34)
for y0,y1,n in((8.6,-8.4,0),(-11.2,-27.4,5),(-30.4,-42,4)):
    for s in(-1,1):
        for y in(np.linspace(y0,y1,n) if n else []):tube([(s*(HB-.08),y,.0),KEEL(s,y-1.5,.70)],.022,'steel',4)
for s in(-1,1):tube([(s*1.2,BOWY-1.8,.2),KEEL(s,34,.35)],.03,'steel',4);tube([(s*4.2,-49.2,.2),KEEL(s,-56,.4)],.03,'steel',4)
_a0=open(os.path.join(HERE,'../hotel-source/airships.py')).read();exec(_a0[_a0.index('def prop('):_a0.index('def deck(')])
# ---- engines, well aft of the rooms so the noise and the wash stay behind
def engine(x,y,z,s=1.7):
    M=Tr(x,y,z)@Rx(90);p=spl([(0,-2.9*s),(.5*s,-2.7*s),(.95*s,-1.9*s),(1.1*s,-.6*s),(1.05*s,.8*s),(.5*s,2.35*s),(0,2.6*s)],5);put(_lathe(p,'cream_',n=28),M);[put(_tube([((np.interp(q,[-.6*s,.8*s],[1.1*s,1.05*s])+.02)*cos(a),(np.interp(q,[-.6*s,.8*s],[1.1*s,1.05*s])+.02)*sin(a),q) for a in np.linspace(0,2*pi,33)],.06,'goldp',5),M) for q in(-.6*s,.8*s)]
    g=1 if x>0 else -1
    for i in range(3):L_(M@Ry(90*g)@Tr(0,0,0)@Tr(-(-.7+.75*i)*1.0,.25,1.03*s),[(.30,0),(.30,.12),(.38,.12),(.38,0)],'brass',16)
    prop(Tr(x,y-3.0*s,z)@Rx(90),2.7*s,'smoked');r=hr(y)
    for dy in(-1.5,1.7):
        for a in(1.42,.92):e=hp_(g*a,y+dy*1.4,-.2);tube([(x-g*.4*s,y+dy,z+(.5 if a>1 else -.3)*s),e],.11,'white2',6)
for s in(-1,1):engine(s*20.5,-72,22.5);engine(s*18.2,-104,24.0)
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
FR[0]='din';p=WP(14.9,-3.2);c=WP(13.6,-1.35)
for n,ang in(('turkey:sitBack',150),('france:sitTalk',215),('italy:sitBack',250)):q=WM(13.6,-1.35)@Vector((2.0*cos(rad(ang)),2.0*sin(rad(ang)),0));who(n,q.x,q.y,0,(c.x,c.y),seat=.50)
for i,n in((2,'germany:lapel'),):q=WP(9.2,.3);who(n,q.x,q.y,0,tuple(c)[:2])
FR[0]='gar';q=WP(-12.6,-.75);who('italy:welcome',q.x,q.y,0,tuple(WP(-11.6,.6))[:2]);q=WP(-11.4,.45);who('england:stand',q.x,q.y,0,tuple(WP(-12.6,-.7))[:2])
c=WP(-13.6,8.6)
for n,a in(('russia_swim:sitBack',200),('turkey_swim:sitTalk',255),('france_swim:sitTalk',320),('germany_swim:sitBack',20)):q=c+Vector((1.28*cos(rad(a)),1.28*sin(rad(a)),0));who(n,q.x,q.y,0,(c.x,c.y),seat=.02)
who('germany:lapel',5.6,-20.2,-.02,(6.6,-21.6));who('austria:relax',6.7,-21.7,-.02,(5.6,-20.2));who('russia:lean',-7.55,-33.0+1.6,-.02,(-30,-30))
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
# ---------------------------------------------------------------- pictures: eye, looks at, opening, exposure
Z=1.72;G=3.3;FR[0]='gar'
CAMS=dict(out=((-142,108,11),(0,-42,18),50,.0),out2=((-33,33,8.5),(1,-10,6.8),62,.0),side=((-190,-40,16),(0,-52,20),48,.0),hall=((-1.75,-4.7,1.95),(.55,4,2.0),92,.05),hall2=((3.9,-4.3,1.85),(-3.4,3.4,1.75),90,.05),gallery=((1.7,-7.7,G+Z),(-.35,3,1.6),88,.15),
 look=((1.0,20.15,1.8),(-1.5,26.5,1.35),88,.1),dine=((-1.0,-26.9,1.75),(1.4,-19.5,1.15),92,.45),table=((-.1,-20.6,1.95),(6,-22.0,1.0),84,.3),garden=(tuple(WP(-8.1,.9,1.8)),tuple(WP(-14,-.6,1.45)),90,.45),ball=((-5.35,-36.4,1.85),(-12,-35.4,.75),92,.15),bath=(tuple(WP(-20.9,-.5,1.75)),tuple(WP(-25,.6,1.35)),92,1.0),
 prom=((6.95,-16.6,1.75),(5.9,-27,1.2),80,.1),fore=((-3.9,18.3,FD+1.8),(1.2,8,2.6),84,.2),shell=(tuple((6.5+3.2,LOB-1.5,1.72)),tuple((6.5+4.5,LOB+1.3,1.35)),100,.9),vault=((-2.2,-10.75,1.75),(-4.35,-14.5,1.1),96,1.35))
if os.environ.get('BUILD'):
    [bpy.data.images[i.name].pack() for i in bpy.data.images if i.filepath];bpy.ops.wm.save_as_mainfile(filepath='/tmp/bld/liner.blend')
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();print('TRIANGLES',sum(len(p.vertices)-2 for o in OBJ for p in o.evaluated_get(dg).data.polygons),flush=True)
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.transparent_max_bounces=24;S.cycles.sample_clamp_indirect=3.;S.cycles.use_denoising=True;S.cycles.samples=int(os.environ.get('SPP',24));X=int(os.environ.get('SIZE',1280));S.render.resolution_x,S.render.resolution_y=X,X*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.use_persistent_data=True
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_start=.05;c.clip_end=40000
if os.environ.get('BORDER'):S.render.use_border=S.render.use_crop_to_border=True;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=map(float,os.environ['BORDER'].split(','))
for m in bpy.data.materials:m.cycles.emission_sampling='NONE'  # the shining land would only add noise
exec(os.environ.get('HOOK',''))
for v in VIEWS:
    if v=='plan':exec(compile(open(os.path.join(HERE,'liner_plan.py')).read(),'liner_plan.py','exec'));continue
    for o in BULL:o.visible_camera=v!='shell'  # the silver shell has no window cut in it yet
    e,t,f,x=CAMS[v];t0=time.time();co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.view_settings.exposure=x;S.render.filepath='/tmp/bld/out/%s_%s.png'%(os.environ.get('PRE','l'),v);bpy.ops.render.render(write_still=True);print('VIEW',v,round(time.time()-t0,1),flush=True)
