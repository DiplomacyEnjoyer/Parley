# What people of about 1900 had really built, drawn or written about, aboard the Iron Wheel. Rough pictures for the owner to choose from (30 Dec 2026); nothing is in the game.
# LOOK=dusk SHOTS=telescope,organ,... [SPP=24] [SIZE=960] python wheel_inventions.py      setup as for wheelbuild.py, plus earthview.py. Sources: the page named in ../airship-source/README.md
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('LOOK','dusk');sys.argv=[sys.argv[0],'still'];_b=open(os.path.join(HERE_,'wheelbuild.py')).read();BI_=_b.index("TA='hall'\nif JOB!='bake':ring()");BJ_=_b.index("if JOB=='still':")
BT_=_b[BI_:BJ_]
exec(compile(_b[:BI_],'wheelbuild.py','exec'));exec(open(os.path.join(HERE_,'..','airship-source','inv_kit.py')).read())
p_=lambda M,*q:tuple(M@V_(q))
def gone(M,r,z0,z1,only=None):  # take out what stood there
    bpy.context.view_layer.update();c=M.translation
    for o in list(OBJ):
        b=[o.matrix_world@Vector(q) for q in o.bound_box]
        if all(math.hypot(q.x-c.x,q.y-c.y)<r and z0<q.z-c.z<z1 for q in b) and (only is None or o.data.materials[0].name in only):o.hide_render=True
# ---------------- 1 the Great Telescope (Paris 1900): the tube lies still, a turning mirror throws the picture into it
def telescope():
    z=2.05;y=17.3;X0,X1=-4.4,-25.;M=Tr(0,y,z)
    for i in range(12):a=X0+(X1-X0)*i/12;b=X0+(X1-X0)*(i+1)/12;lt(M@Tr(a,0,0)@Ry(-90),[(.76,0),(.76,a-b)],'greent',48);hp_(M,(a,0,0),.775,.035,'ibrass','x',48);rivets([M@V_((a-.10,.77*cos(t),.77*sin(t))) for t in np.linspace(0,2*pi,25)[:-1]],'ibrass',.022)
    hp_(M,(X1,0,0),.80,.07,'ibrass','x',48);lt(M@Tr(X0,0,0)@Ry(90),spl([(.76,0),(.70,.12),(.36,.34),(.24,.42),(.24,.95)],4),'ibrass',44);lt(M@Tr(X0+.95,0,0)@Ry(90),[(.20,0),(.20,.50),(.225,.50),(.225,.56),(.12,.58),(.12,.80),(.15,.82),(.15,.88),(.07,.90),(.05,.87),(0,.87)],'icopper',36);[rd(M@Tr(X0+.62,0,0),(0,0,s*.24),(0,0,s*.36),.018,'ibrass',10) for s in(-1,1)];hp_(M@Tr(X0+.62,-.28,0),(0,0,0),.15,.016,'ibrass','y',28);[tb(M@Tr(X0+.62,-.28,0),[(0,0,0),(.15*cos(a),0,.15*sin(a))],.009,'ibrass',6) for a in(0,2.1,4.2)]
    for x in(-6.2,-11.4,-16.6,-21.8):  # iron arms from the rim
        b=V_((x,118-math.sqrt(max(0,R0*R0-x*x))+4.3,-.35))
        for s in(-.5,.5):tb(I4,[b+V_((s,0,.1)),(x+s*.8,y-.35,z-.80)],.075,'iron',7);tb(I4,[b+V_((s,.1,-2.3)),(x+s*.8,y+.3,z-.85)],.065,'iron',7);tb(I4,[b+V_((s,.1,-2.3)),b+V_((s,0,.1))],.06,'iron',7)
        for k in range(5):t0,t1=k/5,(k+1)/5;q0,q1=b.lerp(V_((x,y,z-.8)),t0),b.lerp(V_((x,y,z-.8)),t1);tb(I4,[q0+V_((-.45,0,0)),q1+V_((.45,0,0))],.035,'iron',5)
        hp_(M,(x,0,0),.84,.06,'iron','x',40)
    S=Tr(-29.2,y,z);b=V_((-29.2,118-math.sqrt(R0*R0-29.2**2)+4.2,-.35));[tb(I4,[b+V_((s,0,0)),(-29.2+s,y,z-2.0)],.10,'iron',7) for s in(-1.1,1.1)];lt(S@Tr(0,0,-2.0),[(0,-.15),(1.7,-.15),(1.7,0),(1.3,.12),(0,.12)],'hull',40);hp_(S@Tr(0,0,-1.85),(0,0,.05),1.35,.07,'ibrass','z',48)
    for s in(-1,1):tb(S@Rz(38),[(s*.9,0,-1.85),(s*1.24,0,-1.0),(s*1.22,0,0)],.10,'igreen',10,5);rd(S@Rz(38),(s*1.05,0,0),(s*1.34,0,0),.10,'ibrass',18)
    Q=S@Rz(38)@Rx(-12)@Rx(90);lt(Q,[(0,-.22),(.9,-.22),(1.08,-.12),(1.08,.10),(1.0,.12)],'ibrass',56);lt(Q,[(1.0,.09),(0,.09)],'imirror',56);k_=Q
    rd(S@Rz(38),(-1.5,-.4,-1.7),(-1.5,-.4,-1.35),.16,'ibrass',18)
    # the observer's iron chair and steps on the balcony, a lamp, a drawing board
    C_=Tr(-1.42,17.18,0);bx(C_,-.30,.30,-.30,.30,.30,.34,'smoked');bx(C_,-.26,.26,-.26,.26,.34,.40,'leatherg',.02);[tb(C_,[(x,y_,.3),(x*1.2,y_*1.2,0)],.02,'smoked',7) for x in(-.26,.26) for y_ in(-.26,.26)];tb(C_,[(.27,-.26,.34),(.36,-.26,.95),(.36,.26,.95),(.27,.26,.34)],.018,'smoked',7,4)
    q=C_@V_((0,0,0));person(q.x,q.y,0,'p6',-.02);light((-3.0,16.4,2.7),30,(1,.82,.56),.2);light((-9,14.6,4.6),150,(1,.76,.50),1.);light((-19,14.4,5.0),220,(1,.76,.50),1.)
metal_('imirror',(.92,.94,.95),.02,1.)
gone(Tr(-1.1,17.6,0),.5,-.1,2.2);gone(Tr(-1.75,16.9,0),.5,-.1,2.2);telescope()
# ---------------- 2 the electric organ (Cahill's Telharmonium, patent 1897, New York 1906): music made by dynamos and sung by horns
def organ(M):
    bx(M,-1.18,1.18,-.46,.22,0,.78,'imahog',.02);bx(M,-1.22,1.22,-.50,.26,.78,.82,'idark',.008);bx(M,-1.18,1.18,-.46,-.10,.82,1.62,'imahog',.02);bx(M,-1.24,1.24,-.50,-.05,1.62,1.69,'idark',.012);[bx(M,s*1.10-.07,s*1.10+.07,-.12,.56,.0,1.06,'imahog',.02) for s in(-1,1)]
    for k in range(3):  # three rows of keys
        z=.82+.095*k;y0=.50-.145*k;bx(M,-1.02,1.02,y0-.17,y0+.02,z-.035,z-.004,'imahog',.006)
        for i in range(43):x=-1.0+.0465*i;bx(M,x,x+.0445,y0-.145,y0+.015,z-.004,z+.016,'ivoryk',0);i%7 in(0,1,3,4,5) and bx(M,x+.034,x+.056,y0-.145,y0-.05,z+.016,z+.030,'iblack',0)
    bx(M,-1.02,1.02,.30,.50,.70,.785,'imahog',.01);[rd(M,(s*(1.02-.06*(i%4)) if 0 else s*(.62+.105*(i%4)),-.10,1.16+.10*(i//4)),(s*(.62+.105*(i%4)),-.055,1.16+.10*(i//4)),.028,'ivoryk',14) for s in(-1,1) for i in range(12)]
    [dial(M@Tr(x,-.10,1.40)@Rx(-90),r) for x,r in((-.36,.085),(0,.115),(.36,.085))];bx(M,-.42,.42,-.10,.02,1.16,1.18,'idark',.004);bx(M@Tr(0,-.02,1.19)@Rx(14),-.20,.20,-.004,.004,0,.24,'ipaper',0)
    for i in range(9):x=-.96+.24*i;q=M@Tr(x,-.28,1.69);lt(q,[(.045,0),(.045,.05),(.030,.06)],'ibrass',18);ball(q,(0,0,.125),.055,'iglow' if i%2==0 else 'iglass',16,(1,1,1.35))  # glowing valves
    for i,(x,h,r,t,sz) in enumerate(((0,1.05,.52,0,.95),(-.62,.62,.40,-16,.78),(.62,.62,.40,16,.78),(-1.10,.22,.30,-30,.62),(1.10,.22,.30,30,.62))):
        p=V_((x,-.34,1.69));e=V_((x*1.10,-.42,1.69+h));tb(M,[p,p.lerp(e,.55)+V_((0,-.10,0)),e+V_((0,-.02,.02)),e+V_((x*.02,.14,.06))],.042,'ibrass',14,7);horn(aim(M@(e+V_((x*.02,.13,.058))),M.to_3x3()@V_((sin(rad(t))*.9,1,.16))),sz,.042,r,'ibrass',2.5,48,'ired')
    [bx(M,-.30+.12*i,-.21+.12*i,.10,.50,.05,.08,'ibrass',.006) for i in range(6)];bx(M,-.62,.62,.66,.96,.46,.52,'leatherg',.02);[tb(M,[(x,y_,0),(x,y_,.47)],.024,'imahog',10) for x in(-.55,.55) for y_ in(.70,.92)]
OG=At(2.95,-9.18,3.3,0);gone(At(.6,-9.6,3.3),0,0,0);organ(OG);light((2.7,-7.2,6.1),46,(1,.80,.52),.4);light((4.6,-7.4,5.6),18,(1,.72,.42),.3)
# ---------------- 3 Tesla's coil (Colorado Springs, 1899)
def tesla(M):
    lt(M,[(0,0),(1.02,0),(1.02,.10),(.96,.14),(0,.14)],'imahog',56);hp_(M,(0,0,.13),.99,.014,'ibrass','z',56);[rd(M,(.80*cos(a),.80*sin(a),.12),(.80*cos(a),.80*sin(a),.60),.028,'ivoryk',14) for a in np.linspace(0,2*pi,9)[:-1]];coil(M,.80,.20,.56,7,.021,'icopper',40,9)
    lt(M,[(.27,.14),(.30,.18),(.27,.22),(.27,2.18),(.30,2.21),(.27,2.26)],'imahog',40);coil(M,.279,.26,2.14,64,.0115,'icopper',26,6);rd(M,(0,0,2.2),(0,0,2.55),.05,'ivoryk',18);n=40;put(_L([(.46+.17*cos(t),2.66+.17*sin(t)) for t in np.linspace(0,2*pi,21)],'icopper',n=56),M);lt(M,[(.32,2.62),(0,2.60)],'icopper',40);lt(M,[(.32,2.72),(0,2.74)],'icopper',40);rd(M,(0,0,2.72),(0,0,3.02),.018,'ibrass',12);ball(M,(0,0,3.10),.10,'ibrass',28)
    for s in(0,):  # the switch with its marble plate
        q=M@Tr(-.62,.98,0)@Rz(28);tb(q,[(0,0,0),(0,0,.95)],.03,'igun',10);bx(q,-.20,.20,-.03,.03,.80,1.32,'iwhite',.01);[rd(q,(x,.03,z),(x,.08,z),.016,'ibrass',12) for x in(-.09,.09) for z in(.90,1.18)];[tb(q,[(x,.08,.90),(x,.20,1.12)],.011,'icopper',7) for x in(-.09,.09)];rd(q,(-.12,.20,1.12),(.12,.20,1.12),.014,'imahog',12)
    A=lambda *p:M@V_(p)
    for i,(a,b) in enumerate((((.62,.05,2.68),(1.75,.55,3.25)),((-.62,.1,2.70),(-1.85,.3,2.55)),((.35,-.5,2.72),(1.0,-1.7,3.45)),((-.3,-.52,2.70),(-.95,-1.55,2.05)),((0,0,3.2),(-.55,.5,4.6)),((.0,.05,3.2),(.75,-.35,4.45)),((-.45,.42,2.78),(-1.25,1.45,3.55)))):bolt(A(*a),A(*b),21+i,.20,16,.0085,3)
    light(A(0,-.75,3.2),75,(.52,.64,1),.25);light(A(-1.2,.3,2.7),24,(.52,.64,1),.15);light(A(1.2,.3,3.1),24,(.52,.64,1),.15)
TS=At(5.75,4.05,0,150);gone(TS,.0,0,0);tesla(TS)
# ---------------- 4 the radium hearth (French cards of the year 2000: a room warmed by a lump of radium)
FC=WM(13.6,-1.35);gone(FC@Tr(0,0,0),1.0,.35,.80,('coal',));_k=[l for l in LIGHTS if (V_(l[0])-FC@V_((0,0,.95))).length<.1];[LIGHTS.remove(l) for l in _k]
def radium(M):
    ball(M,(0,0,.64),.15,'irad',18,(1.1,.95,.85));q=np.random.default_rng(5);[ball(M,(.33*cos(a),.33*sin(a),.565),.065*q.uniform(.8,1.3),'irad',9,(1.2,.9,.8),Rz(q.uniform(0,90))) for a in np.linspace(0,2*pi,10)[:-1]]
    lt(M,[(.47,.565),(.47,.66),(.44,.86),(.36,1.03),(.22,1.15),(.07,1.20),(0,1.205)],'iradglass',56);hp_(M,(0,0,.585),.475,.022,'ibrass','z',56);[tb(M,[(.475*cos(a),.475*sin(a),.59),(.475*cos(a),.475*sin(a),.67),(.445*cos(a),.445*sin(a),.87),(.36*cos(a),.36*sin(a),1.045),(.21*cos(a),.21*sin(a),1.165),(0,0,1.22)],.010,'ibrass',8,3) for a in np.linspace(0,2*pi,9)[:-1]];lt(M@Tr(0,0,1.21),[(.06,0),(.035,.03),(.02,.07),(.045,.11),(0,.15)],'ibrass',22)
    text('RADIUM',M@Rz(0)@Tr(0,-.705,.565)@Rx(90),.075,'ivoryk') if 0 else None;light(M@V_((0,0,.95)),58,(.42,1,.40),.25);light(M@V_((0,0,2.3)),14,(1,.80,.55),.4)
mat('irad',(.10,1,.12),.5,3.2);radium(FC)
# ---------------- 5 the Brick Moon (E. E. Hale, 1869): a brick ball in orbit with 37 people aboard who signal by jumping
def brickmoon(c,R):
    glazed('ibrick',(.40,.125,.07),(.25,.075,.045),(.62,.55,.46),(1.5,.5));M=Matrix.Translation(V_(c));H=[(a,e,17) for a in(-150,-90,-30,30,90,150) for e in(-24,)]+[(a+30,30,15) for a in(-150,-90,-30,30,90,150)];q=len(OBJ);dome_(R,V_(c),H,'ibrick',96,48);[hoop(R,V_(c),a,e,s,R*.022,'trav',34) for a,e,s in H]
    [light(V_(c)+V_((R*.5*cos(a),R*.5*sin(a),0)),1500,(1,.66,.34),1.5) for a in(0,2.1,4.2)];ball(M,(0,0,0),R*.62,'ibrick',48)
    r=np.random.default_rng(8)
    for i in range(37):  # everybody aboard, on the upper half; some have just jumped
        a=r.uniform(0,2*pi);e=r.uniform(.60,1.45);d=V_((cos(a)*cos(e),sin(a)*cos(e),sin(e)));j=R*(.12 if i%5<3 else 0)*r.uniform(.6,1.1);X=aim(V_(c)+d*(R*1.004+j),d)@Matrix.Scale(R/11,4);m='p%d'%(i%7+1);lt(X,spl([(0,0),(.24,0),(.19,.55),(.21,1.2),(.06,1.44),(0,1.44)],2),m,12);ball(X,(0,0,1.60),.14,'linen',10);[tb(X,[(s*.18,0,1.15),(s*.42,0,1.85)],.05,m,6) for s in(-1,1)]
    for i in range(7):
        a=r.uniform(0,2*pi);e=r.uniform(.8,1.4);d=V_((cos(a)*cos(e),sin(a)*cos(e),sin(e)));X=aim(V_(c)+d*R,d)@Matrix.Scale(R/11,4)
        if i<3:bx(X,-1.0,1.0,-.8,.8,-.2,1.5,'iwhite',.02);lt(X@Tr(0,0,1.5)@Rz(45),[(1.45,0),(0,1.0)],'ired',4)
        else:tb(X,[(0,0,0),(0,0,1.6)],.10,'bark',6);[ball(X,(0,0,1.9+.5*k),.75-.2*k,'leaf',12) for k in range(3)]
BM=(37.,34.,9.);brickmoon(BM,6.2)
# ---------------- 6 the electric light bath (J. H. Kellogg, 1890s): one sits in a box full of lamps, the head stays out
def lightbath(M,eye):
    W_,D_,H_=.50,.54,1.18;P=[(-W_,-D_+.14),(-W_+.14,-D_),(W_-.14,-D_),(W_,-D_+.14),(W_,D_-.14),(W_-.14,D_),(-W_+.14,D_),(-W_,D_-.14)]
    ob=[(p[0]*1.0,p[1]) for p in P];put(slab([(x*1.06,y*1.06) for x,y in ob],0,.08,'idark',.01,1),M);n=8;_h=[(.155*cos(2*pi*(i+.5)/48),-.07+.165*sin(2*pi*(i+.5)/48)) for i in range(48)];o_=[rayhit((0,0),(cos(2*pi*(i+.5)/48),sin(2*pi*(i+.5)/48)),[(x*1.05,y*1.05) for x,y in ob]) for i in range(48)];put(slab(o_,H_,H_+.045,'imahog',.0,1,hole=_h),M);hp_(M,(0,-.07,H_+.045),.165,.018,'ired','z',40)
    for i in range(8):
        a,b=V_((*ob[i],0)),V_((*ob[(i+1)%8],0));d=(b-a).normalized();o=V_((d.y,-d.x,0));L=(b-a).length;Q=M@Matrix(((d.x,o.x,0,a.x),(d.y,o.y,0,a.y),(0,0,1,0),(0,0,0,1)));front=o.y>.5
        tb(Q,[(0,0,.08),(0,0,H_)],.028,'imahog',8);bx(Q,0,L,-.012,.012,.08,.20 if front else .56,'imahog',.004);bx(Q,0,L,-.012,.012,H_-.10,H_,'imahog',.004)
        if front or abs(o.x)>.5 or o.y>.2:  # lamps behind thin rods of brass, glowing through the opening
            z0=.20 if front else .56;k=max(2,round(L/.12));[tb(Q,[(L*(j+.5)/k,.004,z0),(L*(j+.5)/k,.004,H_-.10)],.006,'ibrass',6) for j in range(k)]
            for j in range(k):[bulb(Q,(L*(j+.5)/k+.03,-.055,z),.030) for z in np.arange(z0+.09,H_-.12,.155)]
        else:bx(Q,0,L,-.012,.012,.56,H_-.1,'imahog',.004)
    man('bench',M@Tr(0,-.13,-.02),eye,0);light(M@V_((0,.35,.75)),16,(1,.74,.36),.1);light(M@V_((0,1.0,.6)),12,(1,.72,.36),.15);q=M@Tr(W_+.07,.1,.95);bx(q,0,.05,-.12,.12,-.17,.17,'iwhite',.006);[rd(q,(.05,y,.06),(.10,y,.02),.012,'ibrass',10) for y in(-.06,0,.06)]
BA=WM(-24,0);LB=BA@Tr(2.05,-2.25,0)@Rz(48);gone(BA@Tr(1.9,-2.6,0),.62,-.1,2.1,('men',));lightbath(LB,p_(BA,.75,.35,1.60))
# ---------------- 7 the learning machine ("At School", French cards of the year 2000): books go in at the top, knowledge comes out in the helmets
def school(M):
    bx(M,-.42,.42,-.32,.32,.0,.10,'idark',.015);bx(M,-.36,.36,-.27,.27,.10,.92,'imahog',.02);[bx(M,-.38,.38,-.29,.29,z,z+.025,'ibrass',.004) for z in(.12,.89)];put(slab([(-.20,-.16),(.20,-.16),(.20,.16),(-.20,.16)],.915,.98,'igun',.01,1),M)
    V=[(x*a,y*b,z) for a,b,z in((.18,.15,.98),(.46,.40,1.42)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];put(reg(new('hopper',[V_(v) for v in V],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),'icopper',smooth=False),M);tb(M,[V_(V[i]) for i in(4,5,6,7,4)],.016,'ibrass',8)
    r=np.random.default_rng(4)
    for i in range(9):c=('ired','igreen','leather','navy','ileath')[i%5];q=M@Tr(r.uniform(-.2,.2),r.uniform(-.16,.16),1.24+.045*i)@Euler((r.uniform(-.7,.7),r.uniform(-.7,.7),r.uniform(0,6))).to_matrix().to_4x4();bx(q,-.10,.10,-.14,.14,-.022,.022,c,.003);bx(q,-.092,.104,-.132,.132,-.016,.016,'ipaper',0)
    C_=M@Tr(.40,0,.62);hp_(C_,(0,0,0),.22,.020,'igun','x',36);[tb(C_,[(0,0,0),(0,.22*cos(a),.22*sin(a))],.012,'igun',6) for a in np.linspace(0,2*pi,6)[:-1]];rd(C_,(-.05,0,0),(.05,0,0),.035,'ibrass',14);rd(C_,(.0,.16,.14),(.13,.16,.14),.020,'imahog',12);dial(M@Tr(-.12,.27,.64)@Rx(-90),.11);[bulb(M,(.08+.09*i,.30,.70),.022) for i in range(3)];[rd(M,(.08+.09*i,.27,.70),(.08+.09*i,.29,.70),.024,'ibrass',12) for i in range(3)];text('KNOWLEDGE',M@Tr(0,.274,.42)@Rz(180)@Rx(90),.085,'ivoryk')
    tb(M,[(0,-.24,.9),(0,-.30,1.7),(0,-.30,2.42)],.024,'ibrass',10,4);tb(M,[(-1.55,.55,2.40),(-.8,.05,2.44),(0,-.30,2.42),(.8,.05,2.44),(1.55,.55,2.40)],.018,'ibrass',8,6)
def pupil(M,m,W_,seat=.45):  # a peg man on a stool, wearing the helmet
    lt(M,[(0,0),(.19,0),(.17,.03),(.03,.06),(.025,seat-.05),(.18,seat-.04),(.20,seat-.02),(.19,seat),(0,seat)],'imahog',26);p=M.translation;k=len(OBJ);person(p.x,p.y,0,m,p.z+seat-.50);T=M@Tr(0,0,seat-.50+1.62)
    lt(T,[(.158,-.03),(.165,.0),(.155,.08),(.11,.145),(.04,.175),(0,.178)],'ibrass',36);hp_(T,(0,0,-.02),.165,.016,'icopper','z',36);[(rd(T,(s*.135,0,-.01),(s*.20,0,-.01),.062,'icopper',22),bulb(T,(s*.08,.13,.10),.020)) for s in(-1,1)];rd(T,(0,0,.17),(0,0,.24),.028,'ibrass',14);e=T@V_((0,0,.24));tb(I4,[e,e.lerp(W_,.35)+V_((0,0,-.10)),e.lerp(W_,.75)+V_((0,0,-.02)),W_],.012,'ired',7,7)
SC_=At(-4.85,-9.35,3.3,0);gone(At(-5.6,-8.3,3.3),.72,-.1,1.);gone(At(-3.9,-8.3,3.3),.72,-.1,1.);school(SC_)
for x,y,m in((-1.55,.62,'p1'),(-.62,1.02,'p5'),(.62,1.02,'p3'),(1.55,.62,'p7')):pupil(SC_@Tr(x,y,0),m,SC_@V_((x,.55 if abs(x)>1 else .05,2.42)))
light(SC_@V_((0,1.5,2.7)),42,(1,.80,.54),.4)
# ---------------- 8 Tesla's boat (Madison Square Garden, 1898): the first thing ever steered by radio
def boat(M):
    n=15;V=[];F=[];prof=[(0,1.0),(.45,.86),(.82,.45),(1,0)];
    for i in range(n+1):
        t=i/n*2-1;w=.135*max(0,1-abs(t)**2.6)**.7;y=.62*t
        for a in np.linspace(0,pi,9):V.append(V_((-w*cos(a),y,.10-(.17*(1-abs(t)**3.5)**.6)*sin(a))))
    put(reg(new('hull',V,[(i*9+j,(i+1)*9+j,(i+1)*9+j+1,i*9+j+1) for i in range(n) for j in range(8)]),'isteel'),M);dk=[V[i*9] for i in range(n+1)]+[V[i*9+8] for i in range(n,-1,-1)];put(reg(new('deck',[p+V_((0,0,.002)) for p in dk],[tuple(range(len(dk)))]),'imahog',smooth=False),M);tb(M,[p for p in dk[:n+1]],.008,'ibrass',6);tb(M,[p for p in dk[n+1:]],.008,'ibrass',6)
    lt(M@Tr(0,-.02,.10)@Matrix.Diagonal((.62,1.5,1,1)),spl([(.16,0),(.158,.05),(.12,.10),(0,.125)],4),'isteel',32);[(tb(M,[(0,y,.12),(0,y,h)],.006,'ibrass',7),bulb(M,(0,y,h+.012),.021)) for y,h in((.36,.40),(-.38,.40))];tb(M,[(0,.02,.2),(0,.02,.78)],.005,'ibrass',6);ball(M,(0,.02,.79),.016,'ibrass',10);tb(M,[(0,.36,.40),(0,.02,.74),(0,-.38,.40)],.0025,'icopper',4)
    [tb(M,[(s*.02,-.60,.06),(s*.02,-.72,.05)],.004,'ibrass',5) for s in(-1,1)];bx(M,-.004,.004,-.74,-.64,-.05,.09,'ibrass',.001)
def boatbox(M):
    [tb(M,[(.05*cos(a),.05*sin(a),.80),(.26*cos(a),.26*sin(a),0)],.018,'imahog',8) for a in(.5,2.6,4.7)];bx(M,-.19,.19,-.14,.14,.80,1.0,'imahog',.012);bx(M,-.20,.20,-.15,.15,1.0,1.018,'idark',.004);lt(M@Tr(0,0,1.018),[(.085,0),(.085,.008),(0,.010)],'ibrass',30);tb(M,[(0,0,1.03),(.02,.03,1.10)],.009,'ibrass',8);tb(M,[(-.045,.05,1.105),(.02,.03,1.10),(.085,.01,1.105)],.011,'imahog',8);tb(M,[(-.14,-.08,1.0),(-.14,-.08,1.62)],.006,'ibrass',7);ball(M,(-.14,-.08,1.63),.018,'ibrass',12);[rd(M,(x,.14,.90),(x,.165,.90),.016,'ibrass',12) for x in(-.1,0,.1)]
PO=WM(-11.2,-2.5);boat(PO@Tr(.12,.12,.115)@Rz(118));boatbox(PO@Tr(-1.05,1.25,0)@Rz(150));light(PO@V_((.3,.6,1.9)),20,(1,.80,.54),.3);light(PO@V_((.1,-.2,.75)),2,(1,.8,.5),.04)
# the wake
[tb(PO@Tr(.12,.12,.166)@Rz(118),[(s*.05,-.55,0),(s*.16,-.80,0),(s*.32,-1.12,0)],lambda t:.012*(1-t*.7),'iwhite',5,4) for s in(-1,1)]
# ---------------- 9 Satellite, the dead dog of Verne's moon travellers (Around the Moon, 1870): put out of the window, it flew along beside them
def dog(M):
    B=M;ball(B,(0,0,0),.20,'idog',20,(.92,1.75,.66));ball(B,(0,.24,.02),.185,'idog',18,(1,1,.70));ball(B,(0,-.26,0),.165,'idog',18,(1,1.1,.70));tb(B,[(0,.36,.04),(0,.50,.12),(0,.56,.17)],lambda t:.115-.02*t,'idog',14,4)
    H=B@Tr(0,.62,.20)@Rx(-24)@Ry(16);ball(H,(0,0,0),.118,'idog',20,(1,1.05,.92));tb(H,[(0,.06,-.02),(0,.17,-.035),(0,.225,-.04)],lambda t:.068-.018*t,'idog',14,4);ball(H,(0,.235,-.022),.026,'iblack',12);[tb(H,[(s*.095,-.02,.055),(s*.20,-.03,.07),(s*.27,.0,.015)],lambda t:.050*(1-.35*t),'idog',9,5) for s in(-1,1)]
    for s in(-1,1):[tb(H,[(s*.052+d*.018,.095,.043+e*.018),(s*.052-d*.018,.099,.043-e*.018)],.0045,'iwhite',5) for d,e in((1,1),(1,-1))]  # the eyes are crosses
    tb(H,[(.02,.20,-.075),(.035,.225,-.13),(.04,.215,-.165)],lambda t:.020,'ipink',8,4)
    for s,y,a,b in((-1,.26,.10,.30),(1,.26,.24,.33),(-1,-.30,-.16,.32),(1,-.30,-.05,.36)):tb(B,[(s*.11,y,.05),(s*.15,y+a*.5,.05+b*.6),(s*.14,y+a,.05+b)],lambda t:.054-.016*t,'idog',10,5);ball(B,(s*.14,y+a,.06+b),.048,'idog',12,(1,1.2,.9))
    tb(B,[(0,-.42,.03),(.05,-.60,.10),(.12,-.72,.24)],lambda t:.040-.018*t,'idog',9,5);hp_(B@Tr(0,.44,.085)@Rx(-58),(0,0,0),.122,.014,'ired','z',28);lt(B@Tr(0,.52,-.02),[(0,-.03),(.03,-.03),(.03,-.025),(0,-.025)],'ibrass',14)
SH=WM(23.2,0);DG=SH@Tr(.42,4.75,1.68);dog(DG@Rz(78)@Ry(-14)@Rx(10)@Matrix.Scale(1.05,4));light(SH@V_((-1.0,3.4,2.5)),70,(1,.84,.62),.2);light(SH@V_((1.0,3.3,1.2)),26,(.7,.82,1),.2)
gone(SH@Tr(.95,.75,0),.45,-1.,2.)
# ---------------- 10 the telegraphone (Poulsen, 1898): a voice kept on a steel wire. Speak, and the next one to pick it up hears you
def telegraphone(M):
    bx(M,-.30,.30,-.17,.17,0,.035,'imahog',.01);[bx(M,x-.012,x+.012,-.09,.09,.035,.20,'ibrass',.006) for x in(-.21,.21)];rd(M,(-.19,0,.135),(.19,0,.135),.075,'ibrass',36,.04);coil(M@Tr(-.18,0,.135)@Ry(90),.0765,0,.36,48,.0022,'isteel',28,4);rd(M,(-.27,0,.135),(.27,0,.135),.010,'isteel',12);rd(M,(-.27,0,.135),(-.245,0,.135),.05,'idark',20)
    rd(M,(-.21,.11,.215),(.21,.11,.215),.007,'isteel',10);bx(M,-.05,.03,.075,.125,.175,.235,'igun',.006);tb(M,[(-.01,.08,.18),(-.01,.05,.205)],.007,'isteel',7);[rd(M,(-.035+.05*i,.10,.235),(-.035+.05*i,.10,.262),.013,'icopper',14) for i in range(2)]
    S_=M@Tr(.26,-.08,0);tb(S_,[(0,0,.03),(0,0,.36)],.009,'ibrass',9);tb(S_,[(-.045,0,.36),(0,0,.345),(.045,0,.36)],.007,'ibrass',7,4)
    R_=aim(M@V_((.26,-.115,.33)),M.to_3x3()@V_((0,.10,1)));lt(R_,[(0,-.14),(.013,-.14),(.016,-.03),(.014,0),(.038,.012),(.042,.030),(.036,.042),(0,.036)],'iblack',26);tb(M,[(.255,-.13,.19),(.20,-.20,.05),(.02,-.21,.012),(-.10,-.15,.04)],.005,'ired',7,6)
    lt(aim(M@V_((-.34,.09,.10)),M.to_3x3()@V_((-.35,1,.55))),[(.012,-.05),(.016,.02),(.045,.07),(.050,.075)],'ibrass',26);tb(M,[(-.26,.06,.035),(-.32,.06,.06),(-.335,.075,.085)],.007,'ibrass',7,4);[(rd(M,(x,.13,.035),(x,.13,.045),.018,'ivoryk',14)) for x in(.05,.11,.17)]
VT=Tr(-3.8,-12.9,.796);gone(VT@Tr(.45,.2,0),.32,-.05,.06,('paperw','rosef'));telegraphone(VT@Tr(.46,.32,0)@Rz(-28));light((-2.6,-11.6,2.3),20,(1,.80,.52),.2)
# ---------------- 11 the electric scrubber ("Electric Scrubbing", French cards of the year 2000)
def scrubber(M):
    bx(M,-.28,.28,-.36,.36,.17,.23,'igun',.015);[rd(M,(s*.30,y,.12),(s*.345,y,.12),.12,'igun',26) for s in(-1,1) for y in(-.24,)];rd(M,(-.04,.30,.055),(.04,.30,.055),.055,'igun',18);rd(M,(-.17,-.16,.40),(.17,-.16,.40),.165,'igreen',36);[hp_(M,(x,-.16,.40),.168,.010,'ibrass','x',32) for x in(-.13,.13)];rd(M,(.17,-.16,.40),(.24,-.16,.40),.075,'ibrass',22);lt(M@Tr(0,.14,.23),[(0,0),(.15,0),(.155,.26),(.15,.27),(.12,.22),(0,.22)],'icopper',30);hp_(M@Tr(0,.14,.49)@Rx(0),(0,0,0),.15,.007,'ibrass','x',20,6,0,pi)
    tb(M,[(0,-.10,.55),(0,-.10,1.05),(0,-.06,1.15)],.048,'ibrass',10,4);ball(M,(0,-.06,1.22),.095,'ibrass',22);[(rd(M,(s*.036,.015,1.235),(s*.036,.045,1.24),.026,'igun',14),bulb(M,(s*.036,.045,1.24),.019)) for s in(-1,1)]
    for s in(-1,1):  # two arms, one with a broom, one with a brush
        e=(s*.42,.32,.86);h=(s*.40,.78,.42);tb(M,[(s*.04,-.08,1.04),(s*.26,-.02,1.08),e],.018,'ibrass',9,4);ball(M,e,.032,'igun',12);tb(M,[e,h],.016,'ibrass',9)
        if s<0:tb(M,[h,(s*.38,1.02,.06)],.016,'iwillow',8);bx(M@Tr(s*.38,1.03,.0),-.20,.20,-.045,.045,.035,.075,'imahog',.008);[bx(M@Tr(s*.38-.18+.04*k,1.03,0),-.013,.013,-.035,.035,0,.036,'isack',.0) for k in range(10)]
        else:rd(M,(h[0],h[1],h[2]),(h[0],h[1]+.05,.10),.02,'ibrass',12);lt(M@Tr(h[0],h[1]+.05,0),[(0,.11),(.13,.10),(.17,.05)],'imahog',26);lt(M@Tr(h[0],h[1]+.05,0),[(.165,.05),(.18,0),(0,0)],'isack',26)
    tb(M,[(0,-.36,.22),(-.2,-.75,.02),(-.9,-1.0,.012),(-1.3,-1.7,.012),(-2.2,-1.9,.012)],.010,'ired',7,8)
SB=At(-4.55,-1.5,0,-34);scrubber(SB);light((-3.6,-.2,2.6),16,(1,.80,.54),.2)
exec(compile(BT_,'wheelbuild.py','exec'))
SHOTS=dict(telescope=((-.15,14.35,1.95),(-9.0,18.2,1.75),84,.7),telescope_out=((3.0,31.,9.5),(-15.5,9.5,.2),62,.9),organ=((.75,-6.35,5.15),(3.1,-9.3,5.0),92,.7),tesla=((1.9,.4,1.75),(6.0,4.3,2.15),76,.6),radium=(p_(FC,1.85,.3,1.72),p_(FC,-1.2,-.2,.72),78,.75),brickmoon=((1.95,16.5,1.25),(37.,33.,7.0),50,.75),
 lightbath=(p_(BA,.75,.35,1.62),p_(LB,-.12,0,.92),64,.6),school=((-4.6,-6.45,5.05),(-4.9,-9.3,4.45),82,.75),boat=(p_(PO,1.15,2.3,1.85),p_(PO,-.45,.25,.35),76,.75),dog=(p_(SH,-.62,-.75,1.66),p_(SH,.1,2.4,1.60),58,.75),telegraphone=(p_(VT,.95,1.05,.80),p_(VT,.36,.16,.10),54,.4),scrubber=((-3.05,.95,1.50),(-4.42,-1.25,.58),60,.75),hall=((-1.6,-5.6,1.95),(1.0,4,2.35),94,.6))
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_start=.04;c.clip_end=5000;X=int(os.environ.get('SIZE',960));S.cycles.samples=int(os.environ.get('SPP',24));S.render.resolution_x,S.render.resolution_y=X,X*9//16;S.render.use_persistent_data=True
bpy.context.view_layer.update()
if os.environ.get('SHOTS')=='plan':  # from straight above, cut 5 m over the floor
    c.type='ORTHO';c.ortho_scale=66;c.clip_start=55.;c.clip_end=75;co.location=(-1.5,1.8,60);co.rotation_euler=(0,0,0);S.render.resolution_x,S.render.resolution_y=2400,1360;S.render.film_transparent=True;S.view_settings.exposure=1.0;so.rotation_euler=V_((-.5,.35,.8)).to_track_quat('Z','Y').to_euler();su.color=(1,.96,.9);W_.node_tree.nodes['Background'].inputs[1].default_value=1
    for l in list(W_.node_tree.links):
        if l.to_node.name=='Background':W_.node_tree.links.remove(l)
    W_.node_tree.nodes['Background'].inputs[0].default_value=(.6,.66,.75,1);W_.node_tree.nodes['Background'].inputs[1].default_value=.6
    for o in OBJ:
        q=[(o.matrix_world@Vector(b)) for b in o.bound_box]
        if o in ROOF or o.name.startswith('dome') or max(abs(v.x) for v in q)>34 or max(v.y for v in q)>22 or (max(v.y for v in q)<-10.4 and min(v.z for v in q)>1.9) or (min(v.y for v in q)<-13 and max(v.z for v in q)>2.6 and max(v.y for v in q)<-10):o.hide_render=True
    S.render.filepath='/tmp/bld/out/w_plan.png';S.render.image_settings.color_mode='RGBA';bpy.ops.render.render(write_still=True);raise SystemExit
for k in os.environ.get('SHOTS',','.join(SHOTS)).split(','):
    t0=time.time();e,t,f,x=SHOTS[k];co.location=e;c.angle=rad(f);co.rotation_euler=(V_(t)-V_(e)).to_track_quat('-Z','Y').to_euler();S.view_settings.exposure=x;S.render.filepath='/tmp/bld/out/w_%s.png'%k;bpy.ops.render.render(write_still=True);print('VIEW',k,round(time.time()-t0,1))
