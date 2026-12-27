# The orbital hotel: a calm white station above the war. Rough shapes for concept pictures.
# SCENE=lounge|desk|night|bath|tub|lift|outside [SPP=48] [SIZE=1600] python hotel.py view
# Units metres. +Y looks at the Earth. The ring's middle is at (0,-20), the war table stands at (0,0).
import os,json,base64
_s=open('/tmp/bld/station.py').read();exec(compile(_s[:_s.index('# ================= the hall')],'station.py','exec'))
_h=open('/tmp/bld/hall.py').read();sp=lambda p,k=6:spl(p,k);exec(_h[_h.index('def person('):_h.index('def cushion')]);exec(_h[_h.index('def board('):_h.index('z=TZ+.872')])
SC=os.environ.get('SCENE','lounge');NIGHT=SC in('night','tub','lift','outside') or bool(os.environ.get('NIGHT'));TURN=os.environ.get('TURN','1');BW,BD=3.40,3.12;LIGHTS=[];I4=Matrix()
for n,c,r in(('shell',(.86,.86,.84),.42),('shell2',(.70,.71,.70),.5),('carpet',(.020,.100,.125),.95),('carpet2',(.60,.57,.50),.9),('sun1',(.86,.36,.035),.75),('cream',(.80,.74,.62),.9),('paper',(.86,.80,.62),.9),('tape',(.75,.70,.52),.6),('inkb',(.02,.035,.09),.6),('redb',(.70,.035,.02),.35),('green',(.03,.13,.05),.2),('gold',(.70,.45,.10),.4),('door',(.62,.64,.64),.35),('tealt',(.03,.20,.23),.3)):mat(n,c,r)
mat('lamp',(1,.95,.86),.5,6);mat('neon',(1,.10,.025),.5,1.9);mat('neon2',(.20,.75,1),.5,2.2);mat('water2',(.05,.50,.52),.08,.55);mat('win',(1,.66,.32),.5,1.1);mat('board_edge',(.80,.79,.76),.4)
for k,c in(('p1',(.55,.06,.04)),('p2',(.07,.09,.45)),('p3',(.07,.34,.68)),('p4',(.05,.055,.065)),('p5',(.07,.33,.09)),('p6',(.36,.20,.55)),('p7',(.78,.38,.03))):mat(k,c,.5)
PWN={k:'p%d'%(i+1) for i,k in enumerate(('austria','england','france','germany','italy','russia','turkey'))}
FONT={k:bpy.data.fonts.load('/tmp/bld/%s.ttf'%k) for k in('hand','sign','light')}
put=lambda o,M:(setattr(o,'matrix_world',M@o.matrix_world),o)[1]
B_=lambda M,*q,**k:put(box(*q,**k),M);L_=lambda M,p,m,n=24:put(lathe(p,m,n=n),M)
Rx=lambda a:Matrix.Rotation(rad(a),4,'X');Ry=lambda a:Matrix.Rotation(rad(a),4,'Y');Rz=lambda a:Matrix.Rotation(rad(a),4,'Z');Tr=lambda *p:Matrix.Translation(p);At=lambda x,y,z=0,a=0:Tr(x,y,z)@Rz(a)
Q=Vector((0,-20,0));RP=lambda r,a,z=0:Q+Vector((*P(r,rad(a)),z))
def ring_(r0,r1,a0,a1,z0,z1,m,bev=.02,cap=False,**k):return put(arc(r0,r1,rad(a0),rad(a1),z0,z1,m,bev,cap=cap,**k),Tr(*Q))
def light(p,e,c=(1,.90,.76),q=.4):LIGHTS.append((tuple(p),e,c,q))
def sweep(prof,a0,a1,m,n=60,c=Q):  # a profile (radius, height) carried round the ring
    V=[];k=len(prof);F=[]
    for i in range(n+1):
        for r,z in prof:V.append(c+Vector((*P(r,rad(a0+(a1-a0)*i/n)),z)))
    for i in range(n):
        for j in range(k-1):q=i*k+j;F.append((q,q+1,q+k+1,q+k))
    return reg(new('sweep',V,F),m)
def wallM(a,r,z):  # a place on the back wall; x runs to the right for someone facing the wall, +z comes out of it
    s,c=sin(rad(a)),cos(rad(a));o=RP(r,a,z);return Matrix(((-c,0,s,o.x),(s,0,c,o.y),(0,1,0,o.z),(0,0,0,1)))
def text(s,M,size,m,font='sign',ex=.002,align='CENTER',sp_=1.):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=FONT[font];c.size=size;c.extrude=ex;c.align_x=align;c.align_y='CENTER';c.resolution_u=2;c.space_character=sp_;c.space_line=.86;o=bpy.data.objects.new('t',c);C.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);q=bpy.data.objects.new('t',me);C.objects.link(q);q.matrix_world=M;return reg(q,m,smooth=False)
def note(M,w,h,s,size,tilt=0,m='paper',ink='inkb',tape=True):  # a handwritten card stuck up with tape
    M=M@Rz(tilt);B_(M,-w/2,w/2,-h/2,h/2,0,.004,m,bev=0);text(s,M@Tr(0,0,.007),size,ink,'hand')
    if tape:
        for x in(-1,1):B_(M@Tr(x*w*.44,h*.47,.005)@Rz(-x*38),-.055,.055,-.016,.016,0,.002,'tape',bev=0)
# ---- the old men from the villa's grotto, light enough for the headset ----
MEN=json.load(open('/tmp/w/site/house_men.json'));vm=bpy.data.materials.new('men');vm.use_nodes=True;_a=vm.node_tree.nodes.new('ShaderNodeVertexColor');_a.layer_name='c';vm.node_tree.links.new(_a.outputs[0],vm.node_tree.nodes['Principled BSDF'].inputs['Base Color']);vm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6;MATS['men']=vm
def man(k,M,look=None,tilt=0):
    d=MEN[k];nk=Vector(d['neck']);de=lambda s,t:np.frombuffer(base64.b64decode(s),t)
    for part in('body','head'):
        g=d[part];p=de(g['p'],np.int16).reshape(-1,3)/8192;V=[(x,-z,y) for x,y,z in p];F=de(g['i'],np.uint16).reshape(-1,3);c=(de(g['c'],np.uint8).reshape(-1,4)/255.)
        o=new('man',V,[tuple(map(int,f)) for f in F]);at=o.data.color_attributes.new('c','FLOAT_COLOR','POINT');rgb=c[:,:3]**2;n=len(V);st=c[:,3]>.5
        if st.any():z=np.array([v[2] for v in V]);rgb=np.where((st&((z*16).astype(int)%2==0))[:,None],np.array([.05,.13,.26]),rgb)
        at.data.foreach_set('color',np.concatenate([rgb,np.ones((n,1))],1).astype(np.float32).ravel());X=M
        if part=='head':
            X=M@Tr(*nk)
            if look is not None:l=X.inverted()@Vector(look);X=X@Matrix.Rotation(max(-1.25,min(1.25,math.atan2(-l.x,l.y))),4,'Z')@Matrix.Rotation(max(-.4,min(.4,math.atan2(l.z-.17,math.hypot(l.x,l.y)))),4,'X')@Ry(tilt)
        reg(o,'men');o.matrix_world=X
# ---- furniture ----
def chair(M,m='sun1'):  # a round club chair, open towards +y
    L_(M,fillet([(0,0),(.27,0),(.27,.02),(.05,.05),(.045,.24),(.30,.27),(0,.27)],.02),'shell',28);put(arc(.30,.45,rad(62),rad(298),.25,.76,m,.065,n=20,seg=3),M);L_(M,fillet([(0,.26),(.33,.26),(.35,.34),(.33,.44),(0,.46)],.04,3),m,28)
def tulip(M,r=.34,h=.50,m='shell'):L_(M,fillet([(0,0),(.20,0),(.19,.015),(.04,.07),(.028,h*.6),(.07,h-.03),(r,h-.02),(r,h),(0,h)],.02),m,32)
def cup(M,m='sun1'):L_(M,[(0,0),(.03,0),(.036,.07),(.03,.07),(.027,.01),(0,.01)],m,12)
def table():
    put(slab(sq(BW/2+.20,BD/2+.20,6,72),.76,.885,'shell',.05,3,hole=sq(BW/2-.008,BD/2-.008,30,72)),I4);slab(sq(BW/2+.06,BD/2+.06,30,40),.78,.83,'shell',0);lathe(fillet([(0,0),(1.05,0),(1.0,.03),(.45,.14),(.34,.34),(.55,.60),(1.55,.775)],.16,4),'shell',n=56);board([(-BW/2,-BD/2,.873),(BW/2,-BD/2,.873),(BW/2,BD/2,.873),(-BW/2,BD/2,.873)])
    ps={p['c']:p['u'] for p in json.load(open('/tmp/w/site/calm.json'))['prov']}
    for p,k,c in json.load(open('/tmp/bld/state.json'))['units']:
        M=At((ps[c][0]-.5)*BW,(.5-ps[c][1])*BD,.874,25)@Matrix.Scale(.115,4);m=PWN[p]
        if k=='A':
            for s in(-1,1):B_(M,-.48,.48,min(s*.16,s*.31),max(s*.16,s*.31),0,.24,m,bev=0)
            B_(M,-.42,.44,-.18,.18,.10,.33,m,bev=0);L_(M@Tr(-.06,0,.33),[(.22,0),(.21,.12),(.15,.17),(0,.175)],m,12);tube([M@Vector((.05,0,.42)),M@Vector((.66,0,.50))],.042*.115,m,6)
        else:
            pt=[(.72*(1-2*i/8),.20*max(0,1-abs(1-2*i/8)**2.6)**.8) for i in range(9)];put(slab(([(x,y) for x,y in pt]+[(x,-y) for x,y in pt[::-1][1:-1]])[::-1],0,.19,m,0),M);B_(M,-.28,.20,-.10,.10,.19,.31,m,bev=0);B_(M,-.02,.16,-.075,.075,.31,.44,m,bev=0);L_(M@Tr(-.14,0,.3),[(.065,0),(.055,.24),(0,.24)],m,8)
# ======================================================== the lounge: a bend of the ring with one long opening
AE=35
def lounge():
    ring_(13.9,26.3,-AE,AE,-.3,0,'shell2',.0);ring_(16.6,24.9,-AE+1,AE-1,0,.012,'carpet',0);put(slab([(3.05*cos(t),3.05*sin(t)) for t in np.linspace(0,2*pi,65)[:-1]],.0,.020,'carpet2',0),I4)
    sweep(sp([(14.0,0),(14.0,1.4),(14.0,2.7),(14.35,3.6),(15.3,4.15),(17.0,4.32),(22.5,4.32),(24.6,4.24),(25.9,3.98)],3)+[(26.25,3.86),(26.6,3.86),(26.9,4.0)],-AE,AE,'shell')
    sweep([(25.75,0),(25.78,.24),(25.9,.32),(26.5,.32),(26.75,.2),(26.9,-.3)],-AE,AE,'shell');sweep([(26.24,3.862),(26.24,3.852),(26.1,3.93)],-AE,AE,'lamp') if 0 else None
    for i in range(5):  # slim ribs, bowed out into space
        a=-28+14*i;tube([RP(r,a,z) for r,z in spl([(26.2,.30),(26.55,1.1),(26.68,2.1),(26.55,3.1),(26.3,3.88)],4)],.055,'shell',10)
    for r,z,m,q in((25.72,1.06,'shell',.0),):ring_(25.50,25.74,-AE+1,AE-1,1.03,1.075,'shell',.018,seg=3);ring_(25.49,25.505,-AE+1,AE-1,1.04,1.065,'brass',0)
    for i in range(21):p=RP(25.66,-33+3.3*i);tube([p,p+Vector((0,0,1.04))],.013,'brass',6)
    for i in range(9):  # round lamps sunk in the ceiling
        a=-32+8*i;p=RP(19.9,a,4.30);L_(Tr(*p),[(0,.0),(.78,.0)],'lamp',40);L_(Tr(*p),fillet([(.76,.03),(.78,-.03),(.90,-.055),(1.02,-.03),(1.06,.03)],.03),'shell',40);light(p-Vector((0,0,.22)),17 if not NIGHT else 26,q=.75)
    sweep([(14.36,3.44),(14.44,3.40),(14.50,3.44)],-AE,AE,'lamp');sweep([(14.30,3.40),(14.52,3.36),(14.56,3.46)],-AE,AE,'shell')
    for s in(-1,1):  # end walls, each with a round-topped way through to the next stretch of the ring
        dr=20.;hw=.95;arch=[(dr+hw,0)]+[(dr+hw*cos(t),1.55+hw*sin(t)) for t in np.linspace(0,pi,19)]+[(dr-hw,0)];pr=[(14.0,0)]+sp([(14.0,2.7),(14.35,3.6),(15.3,4.15),(17.0,4.32),(22.5,4.32),(24.6,4.24),(25.9,3.98)],3)+[(26.3,3.86),(26.7,2.1),(26.3,.3),(26.3,0)]
        reg(new('end',[RP(r,s*AE,z) for r,z in pr+arch],[tuple(range(len(pr)+len(arch)))]),'shell',smooth=False);tube([RP(r,s*(AE-.1),z) for r,z in arch],.07,'sun1' if s<0 else 'tealt',10)
        ring_(18.6,21.4,min(s*AE,s*(AE+9)),max(s*AE,s*(AE+9)),-.3,0,'carpet',0);sweep([(dr+(hw+.2)*cos(t),1.55+(hw+.2)*sin(t)) for t in np.linspace(0,pi,13)]+[(dr-hw-.2,0)],s*AE,s*(AE+9),'shell',12);sweep([(dr+hw+.2,0),(dr+hw+.2,1.55)],s*AE,s*(AE+9),'shell',12);light(RP(20,s*(AE+4),2.1),18);reg(new('far',[RP(r,s*(AE+9),z) for r,z in((18,0),(22,0),(22,3),(18,3))],[(0,1,2,3)]),'shell',smooth=False)
    table()
    for a,r,t,m in((-24,24.3,8,'sun1'),(-19.5,24.4,-16,'cream'),(-12.5,24.4,12,'cream'),(-8,24.4,-12,'sun1'),(9,24.4,10,'sun1'),(13.5,24.4,-14,'sun1'),(22,24.3,10,'cream'),(26.5,24.4,-14,'sun1')):p=RP(r,a);chair(At(p.x,p.y,.012,-a+t),m)
    for a in(-21.8,-10.2,11.2,24.2):p=RP(24.75,a);tulip(At(p.x,p.y,.012));cup(At(p.x+.1,p.y,.512))
    # a long low sofa with its back to the wall, on the lift side
    for a0,a1 in((-31,-21),):ring_(14.75,15.75,a0,a1,.10,.26,'shell',.02);ring_(14.70,15.80,a0,a1,.26,.45,'cream',.08,seg=3);ring_(14.45,14.80,a0,a1,.26,.86,'cream',.10,seg=3)
    # the lift: round-cornered doors with one porthole, and a dial that says where it is
    M=wallM(-9,14.0,0);fr=[(-.95,0),(-.95,1.9)]+[(-.95+.35-.35*cos(t),1.9+.35*sin(t)) for t in np.linspace(0,pi/2,7)]+[(.95-.35+.35*sin(t),1.9+.35*cos(t)) for t in np.linspace(0,pi/2,7)]+[(.95,0)]
    tube([M@Vector((x,z,.05)) for x,z in fr],.075,'shell',10)
    for s in(-1,1):B_(M,min(s*.006,s*.93),max(s*.006,s*.93),0,2.22,-.02,.03,'door',bev=.01,seg=1)
    L_(M@Tr(.46,1.55,.03),[(.17,0),(.17,.03),(.23,.03),(.23,0)],'brass',28);L_(M@Tr(.46,1.55,.034),[(.17,0),(0,0)],'win' if 1 else 'ink',28)
    D=M@Tr(0,2.52,.03);dial(D,.36);B_(M,1.12,1.24,1.02,1.22,0,.03,'brass',bev=.01);L_(M@Tr(1.18,1.12,.03),[(.028,0),(.026,.012),(0,.014)],'lamp',14);note(M@Tr(-1.45,1.62,.012),.52,.40,'If stuck,\nplease remain\nstuck.',.105,3)
    # reception
    ring_(16.05,16.75,9,25,0,.98,'shell',.10,cap=True,seg=4);ring_(15.95,16.85,8.8,25.2,.98,1.05,'shell',.03,cap=True,seg=3);ring_(16.745,16.765,9.6,24.4,.16,.26,'brass',0);ring_(16.745,16.762,9.6,24.4,.26,.72,'sun1',0)
    M=wallM(17,14.0,1.75);B_(M,-1.62,1.62,-.62,.66,0,.05,'tealt',bev=.015)
    for i in range(7):
        for j in range(4):
            K=M@Tr(-1.32+.44*i,.44-.31*j,.05);B_(K,-.19,.19,-.13,.13,0,.01,'shell',bev=.004,seg=1);L_(K@Tr(0,.08,.01),[(.012,0),(.012,.03),(0,.03)],'brass',8)
            if (i*3+j*5)%7!=2:B_(K@Rz(((i*7+j*3)%5-2)*4),-.03,.03,-.10,.05,.02,.035,'p%d'%(i+1),bev=.006,seg=1)
    text('RECEPTION',wallM(17,14.12,2.70),.27,'brass','light',.012,sp_=1.25);p=RP(16.45,14.2,1.05);L_(Tr(*p),fillet([(0,0),(.075,0),(.075,.015),(.065,.05),(.03,.075),(.008,.08),(.008,.10),(0,.10)],.01),'brass',22)
    M=wallM(18.4,16.62,1.05)@Tr(0,.17,0)@Rx(-14);B_(M,-.31,.31,-.17,.17,-.012,0,'shell',bev=0);note(M,.60,.33,'Back in\n5 minutes',.165,0,tape=False)
    p=RP(16.35,11.2,1.05);L_(Tr(*p),fillet([(0,0),(.10,0),(.12,.20),(.10,.24),(.09,.22),(0,.2)],.02),'tealt',20);leafy(p.x,p.y,1.24,14,.42,.05,.22,14,'leaf3')
    # in case of peace
    M=wallM(3.6,14.0,1.62)@Matrix.Scale(1.45,4);B_(M,-.26,.26,-.40,.40,0,.12,'redb',bev=.02);B_(M,-.20,.20,-.27,.28,.118,.124,'shell',bev=0);L_(M@Tr(0,-.25,.15)@Rx(-90),fillet([(0,0),(.052,0),(.055,.22),(.018,.34),(.018,.44),(0,.44)],.02),'green',18);L_(M@Tr(0,-.25,.15)@Rx(-90),[(.021,.33),(.021,.45),(0,.455)],'gold',14);text('IN CASE OF PEACE',M@Tr(0,.335,.125),.056,'white');text('BREAK GLASS',M@Tr(0,-.335,.125),.062,'white')
def dial(D,R0):  # half-round floor dial, the hand always between two floors
    pts=[(R0*cos(t),R0*sin(t)) for t in np.linspace(0,pi,25)];put(slab(pts,0,.02,'shell',0),D);tube([D@Vector((x,y,.02)) for x,y in pts+[pts[0]]],.014,'brass',6)
    for i in range(3):t=pi*(.83-.33*i);text(str(i+1),D@Tr(R0*.74*cos(t),R0*.74*sin(t)*.98+.0,.024),R0*.32,'inkb')
    t=pi*(.83-.33*1.5);tube([D@Vector((0,.02,.04)),D@Vector((R0*.62*cos(t),R0*.62*sin(t),.04))],.011,'redb',6);L_(D@Tr(0,.02,.02),[(.035,0),(.03,.03),(0,.035)],'brass',14)
# ======================================================== the bathhouse
def porthole_wall(M,a,b,e,r,m,th=.3,n=72,cz=0):
    o=slab(sq(a,b,e,n),0,th,m,0,hole=[(r*cos(2*pi*(i+.5)/n),r*sin(2*pi*(i+.5)/n)+cz) for i in range(n)]);return put(o,M)
def bath():
    glazed('whitet',(.80,.82,.80),(.70,.75,.74),(.42,.46,.46),(.12,.12));glazed('floort',(.70,.74,.73),(.60,.66,.66),(.36,.40,.40),(.16,.16))
    X,Y0,Y1,H=3.7,-3.4,2.6,2.3;W_=Tr(0,Y1+.3,1.72)@Rx(90);porthole_wall(W_,X+.05,2.05,16,1.42,'whitet',.3)
    B_(I4,-X-.2,-X,Y0,Y1+.1,0,H,'whitet',bev=0);B_(I4,X,X+.2,Y0,Y1+.1,0,H,'whitet',bev=0);B_(I4,-X-.2,X+.2,Y0-.2,Y0,0,3.9,'whitet',bev=0)
    V=[(X*cos(t)*1.0,y,H+1.35*sin(t)) for y in(Y0-.1,Y1+.05) for t in np.linspace(0,pi,33)];reg(new('vault',V,[(i,i+1,34+i,33+i) for i in range(32)]),'shell');reg(new('lun',[(X*cos(t),Y1+.0,H+1.35*sin(t)) for t in np.linspace(0,pi,33)],[tuple(range(33))]),'shell',smooth=False) if 0 else None
    o=reg(new('lun',[(X*cos(t),Y1+.02,H+.9+(.46)*sin(t)) for t in np.linspace(0,pi,33)],[tuple(range(33))]),'shell',smooth=False)
    L_(Tr(0,Y1-.02,1.72)@Rx(90),fillet([(1.40,-.10),(1.42,.03),(1.56,.06),(1.64,.0),(1.64,-.05)],.03),'brass',64)
    pc,pr=(0,-.75),1.45;n=64;o=put(slab(sq(X+.1,3.2,20,n),-.2,0,'floort',0,hole=[(pr*cos(2*pi*(i+.5)/n)+0,pr*.82*sin(2*pi*(i+.5)/n)+pc[1]+.4) for i in range(n)]),Tr(0,-.4,0));o=lathe(fillet([(pr-.02,-.5),(pr-.02,.13),(pr+.03,.17),(pr+.24,.17),(pr+.28,.10),(pr+.28,0)],.04),'shell',n=64);o.matrix_world=Tr(pc[0],pc[1],0)@Matrix.Diagonal((1,.82,1,1));o=lathe([(pr,.03),(0,.03)],'water2',n=48);o.matrix_world=Tr(pc[0],pc[1],0)@Matrix.Diagonal((1,.82,1,1))
    B_(I4,-2.6,2.6,1.95,2.62,0,.42,'tealt',bev=.02);B_(I4,-2.66,2.66,1.88,2.62,.42,.50,'shell',bev=.03,seg=3)
    e=Vector(EYE);man('bench',At(-.92,2.24,.03,180),e,4);man('bench',At(.05,2.24,.03,180),e,2);man('bench',At(1.02,2.24,.03,180),e,-6);man('bath',At(-.55,-.30,.04,170),e);man('shower',At(-3.05,.75,0,-100),e);man('duck',At(.45,-.75,.04,200))
    tube([(-3.66,.75,1.2),(-3.62,.75,2.22),(-3.35,.75,2.34),(-3.1,.75,2.28)],.016,'brass',8);L_(Tr(-3.08,.75,2.24),[(0,.03),(.10,.0),(.10,-.015),(0,-.015)],'brass',18)
    for k in range(9):a=k*2.4;x,y=-3.08+cos(a)*.02*k**.5*1.4,.75+sin(a)*.028*k**.5;tube([(x,y,2.22),(x,y,1.84)],.004,'water',4)
    text('BATHS',Tr(0,Y1-.02,3.36)@Rx(90),.21,'brass','light',.01,sp_=1.4) if 0 else None
    note(Tr(2.52,Y1-.02,2.02)@Rx(90),1.10,.80,'These men\nare deaf',.31,-3);note(Tr(2.45,Y1-.02,1.30)@Rx(90),.62,.34,'(please don\'t shout,\nwe tried)',.093,2)
    for i,m in enumerate(('sun1','cream','tealt')):
        M=Tr(3.69,-.2+.5*i,1.65)@Rz(-90)@Rx(90);L_(M,[(.02,0),(.02,.06),(0,.06)],'brass',8);B_(M,-.16,.16,-.85,.02,.01,.06,m,bev=.02)
    for y in(-1.6,.6):L_(Tr(0,y,3.62),[(0,0),(.45,0)],'lamp',36);L_(Tr(0,y,3.62),fillet([(.44,.05),(.45,-.02),(.54,-.04),(.60,.05)],.02),'brass',36);light((0,y,3.35),75,q=.45)
# ======================================================== the jacuzzi, outside, with nothing round it
def tub():
    lathe(fillet([(0,-.75),(1.6,-.70),(3.0,-.30),(3.45,-.02),(3.40,.04),(1.95,.04)],.10,4),'shell',n=80);lathe([(3.30,.045),(3.12,.045)],'lamp',n=80);lathe(fillet([(1.98,.02),(1.98,.42),(1.92,.50),(1.62,.50),(1.56,.44),(1.54,.05)],.05,4),'shell',n=72);lathe([(1.99,.10),(2.0,.12),(2.0,.20),(1.99,.22)],'sun1',n=72);lathe([(1.57,.36),(0,.36)],'water2',n=60)
    B_(I4,-1.0,1.0,-9.0,-3.0,-.18,.03,'shell',bev=.05,seg=3);[tube([(s*.92,-9,.08),(s*.92,-3.2,.08)],.02,'lamp',6) for s in(-1,1)]
    r=np.random.default_rng(3)
    for i in range(60):a,b=r.uniform(0,6.28),1.45*r.random()**.6;o=lathe([(sin(t),-cos(t)) for t in np.linspace(0,pi,6)],'puff',n=8);o.matrix_world=Tr(b*cos(a),b*sin(a),.365)@Matrix.Diagonal((*(.055*r.uniform(.5,1.4),)*2,.02,1))
    e=Vector(EYE);man('bath',At(-1.02,.62,.34,205),e);man('bath',At(.98,.72,.34,150),e,-5);man('duck',At(.15,-.35,.37,140));person(-.28,1.15,0,'p3',-.62);person(.36,1.18,0,'p6',-.66)
    M=At(1.75,2.55,.04,12);tube([M@Vector((0,0,0)),M@Vector((0,0,1.35))],.022,'brass',8);B_(M@Tr(0,-.03,1.42)@Rx(90),-.52,.52,-.24,.24,-.02,.02,'shell',bev=.015);text('NO DIVING',M@Tr(0,-.055,1.45)@Rx(90),.185,'redb','sign',.003)
    tube([M@Vector((-.0,0,.02)),M@Vector((0,0,.05))],.16,'brass',14)
    note(M@Tr(.02,-.058,1.285)@Rx(90),.70,.12,'(this means you, Italy)',.088,0,tape=False)
    for x in(-1,1):L_(Tr(x*1.05,-2.72,.04),fillet([(0,0),(.15,0),(.15,.02),(.022,.05),(.022,.92),(.05,.96),(.035,1.03),(0,1.05)],.01),'brass',18)
    tube([(-1.05+2.1*t,-2.72,.97-.30*(1-(2*t-1)**2)) for t in np.linspace(0,1,15)],.028,'redb',8);light((-2.0,-1.8,2.6),70,(1,.86,.70),.5);light((0,0,1.2),14,(.80,.97,1),.8);light((2.4,-2.6,1.8),24,(1,.86,.70),.4)
# ======================================================== inside the lift, parked between two floors
def lift():
    R0,H=1.55,2.55;lathe([(R0+.1,0),(0,0)],'carpet',n=48);lathe(fillet([(R0+.05,H-.25),(R0-.10,H-.03),(R0-.55,H),(0,H)],.08,4),'shell',n=48);lathe([(0,H-.012),(.42,H-.012)],'lamp',n=36);lathe([(.42,H-.03),(.48,H-.03),(.50,H)],'brass',n=36);light((0,0,H-.22),26,(1,.86,.68),.35)
    n=15;g=34
    for i in range(n):a0=g+(360-2*g)*i/n;a1=g+(360-2*g)*(i+1)/n;put(arc(R0-.03,R0+.12,rad(a0+.25),rad(a1-.25),.50,2.30,'shell',.055,n=4,cap=False,seg=3),I4)
    arc(R0-.05,R0+.1,rad(g),rad(360-g),0,.50,'tealt',0,cap=False);arc(R0-.06,R0+.1,rad(g),rad(360-g),2.28,2.32,'brass',0,cap=False)
    Y=R0*cos(rad(g))+.02;porthole_wall(Tr(0,Y+.12,1.28)@Rx(90),.92,1.30,20,.56,'shell',.14,cz=.13);L_(Tr(0,Y-.02,1.41)@Rx(90),fillet([(.55,-.10),(.56,.02),(.64,.05),(.70,.0),(.70,-.04)],.02),'brass',56)
    for i in range(12):a=2*pi*(i+.5)/12;L_(Tr(.63*cos(a),Y-.055,1.41+.63*sin(a))@Rx(90),[(.018,0),(.014,.012),(0,.014)],'brass',8)
    arc(.95,1.52,rad(62),rad(298),.0,.30,'shell',.02);arc(.90,1.52,rad(60),rad(300),.30,.47,'sun1',.06,seg=4)
    dial(Tr(0,Y-.025,2.15)@Rx(90),.19) if 1 else 0
    inn=lambda a,r,z:Matrix(((cos(rad(a)),0,-sin(rad(a)),r*sin(rad(a))),(-sin(rad(a)),0,-cos(rad(a)),r*cos(rad(a))),(0,1,0,z),(0,0,0,1)));M=inn(45.5,1.485,1.42);B_(M,-.10,.10,-.26,.26,0,.02,'brass',bev=.01)
    for j,s in enumerate(('3','2','1')):L_(M@Tr(0,.17-.13*j,.02),[(.042,0),(.04,.012),(0,.014)],'shell',18);text(s,M@Tr(0,.17-.13*j,.036),.05,'inkb')
    L_(M@Tr(0,-.21,.02),[(.042,0),(.04,.012),(0,.014)],'redb',18);note(M@Tr(0,-.40,.01),.27,.17,'STOP button:\nstops people\ncoming in',.052,-3)
    note(inn(-46,1.47,1.55),.40,.50,'Maximum\n7 persons\nor\n2 alliances',.095,2);person(-1.02,.10,0,'p2',-.46);person(1.05,.0,0,'p7',-.46)
# ======================================================== from outside: a ring with a sign on the roof
def outside():
    c=Q;n=160;prof=spl([(13.6,.2),(13.4,2.2),(14.4,4.3),(17,4.9),(22.5,4.9),(25.6,4.5),(26.7,3.75)],4);lathe(prof,'shell',tuple(c),n=n);lathe([(26.7,3.75),(26.5,3.7),(26.5,.45),(26.7,.4)],'win',tuple(c),n=n);lathe(spl([(26.7,.4),(26.2,-.6),(23,-1.4),(17,-1.4),(14.2,-.8),(13.6,.2)],4),'shell',tuple(c),n=n);lathe([(26.72,4.02),(26.66,4.14)],'sun1',tuple(c),n=n)
    for i in range(30):tube([RP(r,12*i,z) for r,z in((26.7,.4),(26.85,2.1),(26.7,3.75))],.11,'shell',6)
    lathe(spl([(0,7.2),(2.6,7.0),(4.6,5.6),(5.0,3.4),(4.4,.8),(2.6,-1.6),(0,-2.4)],5),'shell',tuple(c),n=64);lathe([(5.02,3.0),(5.08,3.5),(5.02,4.0)],'win',tuple(c),n=64);tube([c+Vector((0,0,7)),c+Vector((0,0,12))],.10,'shell',8);L_(Tr(*(c+Vector((0,0,12)))),[(sin(t)*.32,-cos(t)*.32) for t in np.linspace(0,pi,9)],'neon',14)
    for i in range(4):a=45+90*i;tube([RP(4.2,a,2.6),RP(14.2,a,2.3)],1.15,'shell',18)
    # HOTEL, on the roof, the way hotels do it
    F=Matrix.Translation(RP(20,SA,4.9))@Rz(-SA+SR)@Rx(90)
    for i,ch in enumerate('HOTEL'):
        x=(i-2)*4.1;text(ch,F@Tr(x,3.9,.0),6.2,'neon','sign',.16)
        for s in(-1,1):tube([F@Vector((x+s*1.1,-.1,-.3)),F@Vector((x+s*1.1,6.3,-.3))],.07,'steel',5);tube([F@Vector((x+s*1.1,3.2,-.3)),F@Vector((x+s*1.1,-.1,-2.0))],.06,'steel',5)
    for y in(1.4,4.0,6.2):tube([F@Vector((-10,y,-.3)),F@Vector((10,y,-.3))],.06,'steel',5)
    text('VACANCY',F@Tr(5.0,.75,.5),1.7,'neon2','light',.05,sp_=1.15)
    # the jacuzzi on its long arm
    J=RP(36,JA,1);tube([RP(26,JA,1),J],.45,'shell',10);L_(Tr(*J),fillet([(0,-.9),(1.6,-.8),(3.4,-.1),(3.4,.1),(1.9,.1),(1.9,.6),(1.55,.6),(1.5,.4)],.08),'shell',40);L_(Tr(*J),[(1.55,.45),(0,.45)],'water2',30)
SA,SR,JA=180,180,60
CAM=dict(lounge=((-4.1,-4.5,1.95),(-.15,3.2,1.45),93),night=((-.9,-2.9,1.95),(.22,4.5,1.52),86),desk=((-1.0,-1.9,1.72),(1.45,-6.3,1.55),98),bath=((.95,-3.0,1.66),(-.12,2.4,1.38),88),tub=((-.45,-6.1,2.45),(.10,3,1.12),66),lift=((.12,-1.18,1.62),(0,1.5,1.42),100),outside=((-17,-84,19),(-3.5,-6,5.5),51))
EYE,AT,FV=CAM[SC];{'lounge':lounge,'night':lounge,'desk':lounge,'bath':bath,'tub':tub,'lift':lift,'outside':outside}[SC]()
if SC in('lounge','night','desk'):
    e=Vector(EYE);p=RP(24.4,-8);man('suit',At(p.x,p.y,.02,8) if 0 else Tr(0,0,-50));p=RP(15.45,-26);man('bench',At(p.x,p.y,.0,26),e,5)
    for x,y,a,m,z,s in dict(lounge=((2.5,-.9,0,'p1',0,0),(-.2,2.35,0,'p5',0,0),(3.9,4.7,0,'p4',0,0),(4.7,4.5,0,'p6',0,0)),night=((-2.4,.75,0,'p3',0,0),(2.45,.35,0,'p7',0,0),(3.3,4.6,0,'p1',0,0)),desk=((*RP(17.45,20.5)[:2],0,'p2',0,0),(*RP(14.9,-16.5)[:2],0,'p7',0,0)))[SC]:person(x,y,a,m,z,s)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();print(SC,'TRIANGLES',sum(len(p.vertices)-2 for o in OBJ for p in o.evaluated_get(dg).data.polygons))
# ======================================================== the Earth, far enough away that it doesn't shift as you walk
Rr=600.;E0=Vector(EYE);el=rad(-20);dr=Vector((0,cos(el),sin(el)));Cn=E0+dr*Rr*1.70;nu=-dr;up=Vector((0,0,1));nt=(up-nu*nu.dot(up)).normalized();ne=nt.cross(nu);la,lo=rad(36),rad(14);n0=Vector((cos(la)*cos(lo),cos(la)*sin(lo),sin(la)));e0=Vector((-sin(lo),cos(lo),0));Mx=Matrix((ne,nt,nu)).transposed()@Matrix((e0,n0.cross(e0),n0));V=[];F=[];UV=[];a,b=180,90
for j in range(b+1):
    for i in range(a+1):f=pi*(j/b-.5);l=2*pi*(i/a-.5);V.append(Cn+Mx@Vector((cos(f)*cos(l),cos(f)*sin(l),sin(f)))*Rr);UV.append((i/a,j/b))
for j in range(b):
    for i in range(a):q=j*(a+1)+i;F.append((q,q+1,q+a+2,q+a+1))
o=new('earth',V,F);u=o.data.uv_layers.new(name='u');u.data.foreach_set('uv',np.array([UV[lp.vertex_index] for lp in o.data.loops],np.float32).ravel());o.data.polygons.foreach_set('use_smooth',[True]*len(F));o.visible_shadow=False
m=bpy.data.materials.new('earth');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();out=N.new('ShaderNodeOutputMaterial');em=N.new('ShaderNodeEmission');L.new(em.outputs[0],out.inputs[0]);nm='night' if NIGHT else 'day'
def T(f,ext='REPEAT'):t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f);t.extension=ext;return t
def mix(f,a,b,bt='MIX'):
    q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type=bt
    for i,v in((0,f),(6,a),(7,b)):
        if hasattr(v,'links'):L.new(v,q.inputs[i])
        else:q.inputs[i].default_value=v
    return q.outputs[2]
def mth(op,a,b=0.):
    q=N.new('ShaderNodeMath');q.operation=op
    for i,v in((0,a),(1,b)):
        if hasattr(v,'links'):L.new(v,q.inputs[i])
        else:q.inputs[i].default_value=v
    return q.outputs[0]
tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');sx,sy=360/115,180/55;mp.inputs['Scale'].default_value=(sx,sy,1);mp.inputs['Location'].default_value=(-(140/360)*sx,-(110/180)*sy,0);L.new(tc.outputs['UV'],mp.inputs[0]);g=T('/tmp/bld/globe_%s.jpg'%nm);p_=T('/tmp/bld/%s_%s.jpg'%(nm,TURN),'CLIP');L.new(mp.outputs[0],p_.inputs[0])
s=N.new('ShaderNodeSeparateXYZ');L.new(mp.outputs[0],s.inputs[0]);fd=None
for ax in(0,1):q=mth('SUBTRACT',.5,mth('ABSOLUTE',mth('SUBTRACT',s.outputs[ax],.5)));fd=q if fd is None else mth('MINIMUM',fd,q)
k=N.new('ShaderNodeMapRange');k.interpolation_type='SMOOTHSTEP';k.inputs[2].default_value=.06;L.new(fd,k.inputs[0]);c=mix(k.outputs[0],g.outputs[0],p_.outputs[0])
ge=N.new('ShaderNodeNewGeometry');vm_=N.new('ShaderNodeVectorMath');vm_.operation='DOT_PRODUCT';L.new(ge.outputs['Normal'],vm_.inputs[0]);SUN=Vector((-.62,-.52,.58)).normalized();vm_.inputs[1].default_value=SUN;sh=N.new('ShaderNodeMapRange');sh.inputs[1].default_value=-.05;sh.inputs[2].default_value=.75;sh.inputs[3].default_value=.10;sh.inputs[4].default_value=1.0;L.new(vm_.outputs['Value'],sh.inputs[0])
if not NIGHT:c=mix(1.,c,sh.outputs[0],'MULTIPLY')
lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;fc=lw.outputs[1];rim=mth('POWER',fc,2.4 if not NIGHT else 5.);c=mix(mth('MULTIPLY',rim,.80 if not NIGHT else .55),c,(.22,.47,.95,1) if not NIGHT else (.025,.085,.24,1));L.new(c,em.inputs[0]);em.inputs[1].default_value=float(os.environ.get('EARTH',2.0 if NIGHT else 1.15));o.data.materials.append(m)
# the thin glow of the air, as a flat ring behind the edge
ra=Rr*math.sqrt(1-1/1.7**2);cc=Cn-dr*Rr/1.7;V=[];n=180;k=5
for j in range(k):
    for i in range(n):t=2*pi*i/n;V.append(cc+(ne*cos(t)+nt*sin(t))*ra*(.998+.040*j/(k-1)))
o=new('air',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)]);at=o.data.color_attributes.new('c','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.repeat([[v,v,v,1] for v in(1.,.36,.10,.022,0)],n,0).astype(np.float32).ravel());o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));m=bpy.data.materials.new('air');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();ou=N.new('ShaderNodeOutputMaterial');ad=N.new('ShaderNodeAddShader');tr=N.new('ShaderNodeBsdfTransparent');em=N.new('ShaderNodeEmission');vc=N.new('ShaderNodeVertexColor');vc.layer_name='c';q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type='MULTIPLY';q.inputs[0].default_value=1;q.inputs[7].default_value=(.28,.55,1,1) if not NIGHT else (.05,.13,.34,1);L.new(vc.outputs[0],q.inputs[6]);L.new(q.outputs[2],em.inputs[0]);em.inputs[1].default_value=1.2;L.new(tr.outputs[0],ad.inputs[0]);L.new(em.outputs[0],ad.inputs[1]);L.new(ad.outputs[0],ou.inputs[0]);o.data.materials.append(m)
su=bpy.data.lights.new('sun','SUN');su.energy=(1.3 if SC=='outside' else .35) if NIGHT else 4.6;su.color=(.55,.70,1) if NIGHT else (1,.95,.86);su.angle=.012;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=(Vector((-.70,.42,.42)) if SC!='outside' else Vector((-.75,-.45,.55))).to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=110;tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Generated'],v.inputs['Vector']);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.05;mr.inputs[2].default_value=.015;mr.inputs[4].default_value=1.4;L.new(v.outputs['Distance'],mr.inputs[0]);q=N.new('ShaderNodeMix');q.data_type='RGBA';L.new(mr.outputs[0],q.inputs[0]);q.inputs[6].default_value=(.002,.003,.007,1);q.inputs[7].default_value=(1,.96,.9,1);L.new(q.outputs[2],N['Background'].inputs[0])
for p,e,c,q in LIGHTS:l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p;o.visible_camera=False
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.sample_clamp_indirect=3.;S.cycles.use_denoising=True;S.cycles.samples=int(os.environ.get('SPP',48));X=int(os.environ.get('SIZE',1600));S.render.resolution_x,S.render.resolution_y=X,X*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(os.environ.get('EXP',{'bath':.65,'tub':.55,'outside':.6,'night':.6}.get(SC,.4)))
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_end=5000;co.location=EYE;c.angle=rad(FV);co.rotation_euler=(Vector(AT)-Vector(EYE)).to_track_quat('-Z','Y').to_euler();S.render.filepath='/tmp/bld/out/h_%s.png'%SC;bpy.ops.render.render(write_still=True)
