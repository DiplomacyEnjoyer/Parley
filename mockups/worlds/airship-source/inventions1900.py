# What people of about 1900 had really built or drawn, aboard the 1900s airship. Rough pictures for the owner to choose from (30 Dec 2026); nothing is in the game.
# INV=1 VIEW=wireless,cat,... [SPP=24] [SIZE=960] python ship.py view       run by ship.py, after the ship itself. Sources: the page named in README.md
exec(open(os.path.join(HERE,'inv_kit.py')).read())
def clear_away(x0,x1,y0,y1,z0,z1):  # move out what stood in the way
    bpy.context.view_layer.update()
    for o in list(OBJ):
        b=[o.matrix_world@Vector(q) for q in o.bound_box]
        if all(x0<q.x<x1 and y0<q.y<y1 and z0<q.z<z1 for q in b):o.hide_render=True
part(None);clear_away(-4.85,-4.0,-6.48,-5.9,-.1,1.3);clear_away(-4.6,-3.1,-6.75,-6.5,1.2,2.3)
part('inventions')
# ---------------- 1 the wireless desk (Wellman's airship America, 1910: a spark set in the lifeboat under the hull)
def wireless(M):
    bx(M,-.85,.85,-.36,.30,.72,.76,'imahog',.012);[tb(M,[(x,y,0),(x,y,.72)],.022,'alu',8) for x in(-.78,.78) for y in(-.30,.24)];tb(M,[(-.78,-.3,.18),(.78,-.3,.18)],.014,'alu',6);bx(M,-.80,-.38,-.32,.22,.50,.72,'imahog');rd(M,(-.59,.22,.61),(-.59,.25,.61),.018,'ibrass',12)
    # the spark coil, the gap and its two balls
    bx(M,.18,.78,-.26,.06,.76,.82,'idark');rd(M,(.24,-.10,.93),(.72,-.10,.93),.095,'iblack',28);[rd(M,(x,-.10,.93),(x+.03,-.10,.93),.125,'imahog',28) for x in(.21,.72)]
    for x in(.30,.66):rd(M,(x,-.10,1.02),(x,-.10,1.16),.012,'ibrass',10);ball(M,(x,-.10,1.17),.028,'ibrass')
    [rd(M,(.48+s*.19,-.10,1.17),(.48+s*.035,-.10,1.17),.006,'ibrass',8) for s in(-1,1)];[ball(M,(.48+s*.035,-.10,1.17),.02,'ibrass') for s in(-1,1)];q=M@V_((.48,-.10,1.17));bolt(q+M.to_3x3()@V_((-.02,0,0)),q+M.to_3x3()@V_((.02,0,0)),3,.3,5,.010,0);light(q+M.to_3x3()@V_((0,.05,.05)),3,(.6,.75,1),.02)
    # tuning coil, Leyden jars
    bx(M,-.30,.10,-.27,-.09,.76,.79,'idark');rd(M,(-.26,-.18,.90),(.06,-.18,.90),.068,'imahog',24);coil(M@Tr(-.24,-.18,.90)@Ry(90),.071,0,.28,26,.0052,'icopper',18,4);[bx(M,x-.012,x+.012,-.26,-.10,.79,.98,'idark',.004) for x in(-.275,.075)];tb(M,[(-.27,-.18,1.0),(.07,-.18,1.0)],.007,'ibrass',6);bx(M,-.12,-.09,-.20,-.16,.965,1.02,'ibrass',.004)
    for i in range(3):p=M@Tr(-.74+.14*i,-.22,.76);lt(p,[(0,0),(.052,0),(.055,.01),(.055,.13)],'isteel',20);lt(p,[(.055,.13),(.055,.19),(.045,.205)],'iglass',20);lt(p,[(0,.205),(.046,.205),(.046,.225),(0,.225)],'imahog',16);rd(p,(0,0,.22),(0,0,.29),.005,'ibrass',8);ball(p,(0,0,.295),.015,'ibrass',12)
    tb(M,[(-.74,-.22,1.055),(-.6,-.22,1.075),(-.46,-.22,1.055)],.004,'ibrass',5)
    # the key, the headphones, a lamp, the message pad
    K=M@Tr(.10,.12,.76);bx(K,-.05,.05,-.09,.09,0,.015,'idark',.004);rd(K,(0,-.07,.045),(0,.07,.045),.006,'ibrass',8);[rd(K,(s*.028,-.01,.015),(s*.028,-.01,.055),.007,'ibrass',8) for s in(-1,1)];rd(K,(-.03,-.01,.045),(.03,-.01,.045),.005,'ibrass',8);lt(K@Tr(0,.075,.05),[(0,0),(.022,0),(.026,.012),(.018,.02),(0,.022)],'iblack',16)
    H=M@Tr(-.30,.10,.78);[rd(H,(s*.085,0,0),(s*.085+.0,0,.03),.036,'iblack',20) for s in(-1,1)];tb(H,[(-.085,0,.02),(-.09,.09,.03),(0,.15,.035),(.09,.09,.03),(.085,0,.02)],.007,'isteel',6,6);tb(H,[(.085,-.03,.01),(.15,-.10,-.01),(.30,-.16,-.01)],.004,'iblack',4,5)
    bx(M@Tr(-.08,.16,.76)@Rz(8),-.09,.09,-.12,.12,0,.008,'ipaper',.002);[tb(M@Tr(-.08,.16,.770)@Rz(8),[(-.07,y,0),(.05-.03*(i%2),y,0)],.0016,'iblack',3) for i,y in enumerate(np.linspace(.08,-.06,6))]
    [tb(M,p,.004,'icopper',4,5) for p in([(.30,-.10,1.19),(.20,-.24,1.30),(0,-.26,1.24),(-.10,-.18,1.03)],[(.66,-.10,1.19),(.80,-.22,1.5),(.80,-.28,2.3),(.80,-.28,2.9)])]
    L_q=M@Tr(-.92+.12,-.02,.76);lt(L_q,[(0,0),(.06,0),(.055,.015),(.012,.03),(.010,.33),(0,.33)],'ibrass',18);lt(L_q@Tr(.05,.05,.32)@Rx(-20),[(.10,0),(.075,.05),(.03,.075),(0,.08)],'igreen',22);tb(L_q,[(0,0,.32),(.02,.02,.42),(.05,.05,.40)],.008,'ibrass',6,4);bulb(L_q,(.05,.05,.335),.026);light(M@V_((-.72,.10,1.0)),7,(1,.78,.48),.05)
    S=M@Tr(0,.62,0);lt(S,[(0,.44),(.17,.44),(.18,.46),(.17,.49),(0,.49)],'ileath',24);lt(S,[(.022,.1),(.022,.44)],'alu',10);[tb(S,[(0,0,.16),(.20*cos(a),.20*sin(a),0)],.014,'alu',6) for a in(0.8,2.4,3.9,5.5)]
wireless(At(-4.02,-6.02,0,0))
# ---------------- 2 Kiddo, the stowaway cat of the America, 1910: put in a sack and hung under the gondola
def kiddo(M):
    lt(M,[(0,-.36),(.10,-.35),(.185,-.27),(.205,-.15),(.18,-.02),(.115,.08),(.125,.13),(.15,.165)],'isack',22);hp_(M,(0,0,.085),.122,.011,'irope');lt(M,[(.14,.155),(.09,.06)],'isack',20)
    [tb(M,[(s*.120,0,.09),(s*.17,0,.34),(0,0,.66)],.008,'irope',6,5) for s in(-1,1)];tb(M,[(0,0,.66),(0,0,1.7)],.009,'irope',6);hp_(M,(0,0,.68),.03,.007,'ibrass','y',16)
    H=M@Tr(0,.045,.245)@Rx(-6);ball(M,(0,.01,.13),.098,'icat',18,(1,.9,1));ball(H,(0,0,0),.098,'icat',24,(1.08,.92,.92));ball(H,(0,.075,-.028),.045,'iwhite',16,(1.15,.75,.72));ball(H,(0,.108,-.010),.011,'ipink',10,(1.2,.8,.8))
    for s in(-1,1):
        lt(H@Tr(s*.062,-.005,.058)@Ry(s*20)@Matrix.Diagonal((1,.45,1,1)),[(.042,0),(.030,.045),(0,.088)],'icat',12);lt(H@Tr(s*.062,.007,.060)@Ry(s*20)@Matrix.Diagonal((1,.4,1,1)),[(.026,0),(.018,.035),(0,.064)],'ipink',10)
        ball(H,(s*.040,.080,.020),.021,'ieye',16,(1,.55,1));ball(H,(s*.040,.0915,.020),.0125,'iblack',12,(.42,.3,1.15));[tb(H,[(s*.035,.098,-.028+.006*j),(s*.15,.09,-.040+.024*j)],.0014,'iwhite',3) for j in range(3)]
        tb(M,[(s*.085,.075,.08),(s*.095,.135,.150),(s*.092,.155,.105)],lambda t:.030-.003*t,'icat',10,5);ball(M,(s*.092,.158,.095),.034,'iwhite',14,(1,.8,1))
    [tb(H,[(x,.02+.055,.075-abs(x)*.3),(x*.9,.05-.05,.094-abs(x)*.3)],.006,'icat2',5) for x in(-.03,0,.03)];[tb(H,[(s*.09,.045,-.005-.02*j),(s*.102,.0,0-.02*j)],.005,'icat2',4) for s in(-1,1) for j in(0,1)]
kiddo(Tr(0,WC[1],1.18)@Rz(172))
# ---------------- 3 the pigeon photographers (Neubronner, Kronberg, applied for the patent in 1907): each with a small camera on its breast
def pigeon(M,cam=True,k=0):
    B=M@Tr(0,0,.135)@Rx(28);ball(B,(0,0,0),.070,'ipig',20,(.92,1.62,.95));tb(B,[(0,.075,.02),(0,.105,.075),(0,.108,.115)],lambda t:.054-.017*t,'ipig3',14,5);H=M@Tr(0,.052,.300);ball(H,(0,0,0),.041,'ipig2',16,(.92,1.1,1));lt(H@Tr(0,.040,-.004)@Rx(-102),[(.010,0),(.006,.014),(0,.026)],'igun',8);ball(H,(0,.042,.008),.009,'iwhite',8)
    [ball(H,(s*.0355,.014,.008),.008,'ired',8) for s in(-1,1)];[ball(B,(s*.054,-.035,.012),.062,'ipig',14,(.32,1.75,.80),Rx(-6)) for s in(-1,1)];[bx(B@Tr(s*.071,-.06-.035*j,.012)@Rx(-14),-.004,.004,-.012,.012,-.040,.040,'ipig2',.002) for s in(-1,1) for j in(0,1)]
    bx(B@Tr(0,-.155,.004)@Rx(-4),-.040,.040,-.075,.05,-.006,.006,'ipig2',.004);[tb(M,[(s*.026,.0,.085),(s*.028,.012,.012)],.006,'ired',6) for s in(-1,1)];[tb(M,[(s*.028,.012,.006),(s*.028+d,.050-abs(d)*.6,.004)],.0045,'ired',5) for s in(-1,1) for d in(-.018,0,.018)]
    if cam:
        C_=B@Tr(0,.095,-.052)@Rx(-28);bx(C_,-.034,.034,-.012,.032,-.030,.026,'imahog',.004);bx(C_,-.036,.036,-.004,.004,-.032,.028,'ibrass',.001);[rd(C_,(s*.016,.030,0),(s*.016,.052,-.004),.0115,'ibrass',14) for s in(-1,1)];[ball(C_,(s*.016,.050,-.004),.0085,'iblack',10,(1,.5,1)) for s in(-1,1)];[tb(B,[(s*.034,.09,-.035),(s*.071,.03,.02),(0,-.015,.072)],.0045,'ileath',5,5) for s in(-1,1)]
def loft(M):
    W_,H_,D_=.72,1.02,.42;bx(M,-W_,W_,-D_,-D_+.02,.62,.62+H_,'ash');bx(M,-W_-.02,W_+.02,-D_,.02,.60,.625,'ash');bx(M,-W_-.05,W_+.05,-D_-.02,.10,.62+H_,.65+H_,'ash');[bx(M,x-.012,x+.012,-D_,.0,.62,.62+H_,'ash') for x in(-W_,-.24,.24,W_)];bx(M,-W_,W_,-D_,.0,.62+H_/2-.012,.62+H_/2+.012,'ash')
    bx(M,-W_-.03,W_+.03,.0,.24,.585,.605,'iwillow',.006);bx(M,-W_-.03,W_+.03,.0,.17,.62+H_/2-.01,.62+H_/2+.006,'iwillow',.006);[tb(M,[(s*W_,.02,0),(s*W_,.02,.6)],.02,'alu',8) for s in(-1,1)];[tb(M,[(s*W_,-D_+.02,0),(s*W_,-D_+.02,.6)],.02,'alu',8) for s in(-1,1)]
    R_=M@Tr(0,-.15,.65+H_);put(slab([(-W_-.08,-.32),(W_+.08,-.32),(W_+.08,.30),(-W_-.08,.30)],.0,.02,'igreen',.004,1),R_@Rx(-10)@Tr(0,0,.05))
    for i in range(3):
        for j in range(2):
            x=-.48+.48*i;z=.625+.51*j
            if (i+j)%2:[tb(M,[(x-.2+.057*k,.012,z+.01),(x-.2+.057*k,.012,z+.47)],.0045,'ibrass',5) for k in range(8)]
            pigeon(M@Tr(x+.04*(-1)**i,-.16,z+.01)@Rz((-1)**(i+j)*(22+9*i)),(i+j)%2==0,i) if (i,j)!=(1,0) else None;bx(M,x-.07,x+.07,-.004,.008,z+.482,z+.502,'ibrass',.002)
    pigeon(M@Tr(.02,.12,.607)@Rz(-28));pigeon(M@Tr(-.55,.10,.62+H_/2+.008)@Rz(35))
    for i in range(4):  # the pictures they brought back, pegged on a string
        q=M@Tr(1.0+.27*i,-.05,1.45-.03*sin(pi*i/3))@Rz(4*i-6);bx(q,-.12,.12,-.002,.002,-.175,0,'iwhite',.001);PHOTO.append((q,i));rd(q,(0,.004,-.012),(0,.004,.022),.006,'iwillow',6)
    tb(M,[(W_,-.05,1.50),(1.4,-.05,1.44),(2.02,-.05,1.49)],.003,'irope',4,6);tb(M,[(2.02,-.05,0),(2.02,-.05,1.54)],.016,'alu',7)
PHOTO=[];loft(At(-2.55,-17.42,0,180))
def photo(n,f,box):  # a brown photograph made from the ship's own picture of the land
    from PIL import Image as I_
    I_.MAX_IMAGE_PIXELS=None;a=I_.open(f).crop(box).convert('L').resize((420,280));a=np.asarray(a)/255.;a=np.clip((a-a.min())/(np.percentile(a,99)-a.min()+1e-6),0,1)[...,None];Y_,X_=np.mgrid[-1:1:280j,-1:1:420j];a=(a*np.array([.93,.80,.58])+(1-a)*np.array([.13,.075,.04]))*(1-.35*np.clip(X_**2+Y_**2-.5,0,1))[...,None];p='/tmp/bld/ph_%s_%d.png'%(n,box[0]);I_.fromarray((a*255).astype(np.uint8)).save(p)
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p,check_existing=True);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.45;m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);MATS[n]=m;return n
def print_(M,x0,x1,z0,z1,m,y=.004):  # a picture standing in M's xz plane, seen from +y
    o=new('print',[M@V_(p) for p in((x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1))],[(0,1,2,3)]);u=o.data.uv_layers.new(name='UVMap');[setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))];return reg(o,m,smooth=False)
for q,i in PHOTO:print_(q,-.107,.107,-.162,-.014,photo('ph%d'%i,'/tmp/bld/sky_eu.jpg',(3300+560*i,1500+170*(i%2),3750+560*i,1800+170*(i%2))))
for k_,b_ in((0,(2900,900,4100,1700)),(1,(3700,1500,4700,2170)),(2,(4300,1300,5300,1970))):  # the empty frames on the walls get a photograph as well
    photo('phw',  '/tmp/bld/sky_eu.jpg',b_);_o=[o for o in OBJ if o.name.split('.')[0]=='chart' and o.data.materials[0]==MATS['chart%d'%k_]]
    for o in _o:
        o.data.materials[0]=MATS['phw'];u=o.data.uv_layers.new(name='UVMap');[setattr(u.data[i],'uv',q) for i,q in enumerate(((1,0),(0,0),(0,1),(1,1)))]
    bpy.data.images.remove(bpy.data.images['ph_phw.png']) if 0 else None
# ---------------- 4 the topophone (A. M. Mayer, patent 1880): two great ears that tell a sailor in fog where a sound comes from
def topophone(M,who='p2'):
    lt(M,[(0,0),(.26,0),(.24,.03),(.05,.06),(.028,.12),(.026,1.18),(0,1.18)],'ibrass',24);Q=M@Tr(0,0,1.60)
    tb(M,[(0,0,1.10),(0,-.30,1.16),(0,-.36,1.45),(0,-.30,1.86)],.022,'ibrass',10,6);tb(Q,[(-.62,-.05,.30),(-.3,-.20,.32),(0,-.28,.29),(.3,-.20,.32),(.62,-.05,.30)],.020,'ibrass',10,5)
    for s in(-1,1):
        horn(aim(Q@V_((s*.62,-.16,.16)),Q.to_3x3()@V_((s*.16,1,.10))),.62,.030,.34,'icopper',2.1,44,'ired');tb(Q,[(s*.62,-.16,.16),(s*.61,-.30,.13),(s*.46,-.34,.02),(s*.27,-.14,-.02),(s*.150,0,0)],.022,'ibrass',12,7);rd(Q,(s*.165,0,0),(s*.115,0,0),.045,'iblack',18);tb(Q,[(s*.62,-.05,.30),(s*.63,-.02,.21)],.014,'ibrass',8)
    P_=M@V_((0,0,0));k=len(OBJ);person(P_.x,P_.y,0,who,P_.z)
topophone(At(-2.35,-20.95,0,72))
# ---------------- 5 the mutoscope (Casler, 1894-95): turn the crank and a drum of photographs moves
def mutoscope(M):
    lt(M,[(0,0),(.24,0),(.24,.03),(.17,.07),(.10,.16),(.075,.32),(.085,.60),(.13,.74),(.16,.78),(0,.78)],'igreen',28);[hp_(M,(0,0,z),r,.010,'ibrass') for z,r in((.035,.24),(.16,.102),(.60,.088),(.77,.162))]
    for s in(-1,1):rd(M,(s*.105,0,1.08),(s*.135,0,1.08),.31,'igreen',48,.3);hp_(M,(s*.135,0,1.08),.27,.010,'ibrass','x',48);lt(aim(M@V_((s*.135,0,1.08)),M.to_3x3()@V_((s,0,0))),[(.09,0),(.08,.012),(.03,.02),(0,.022)],'ibrass',24);[tb(M,[(s*.138,.10*cos(a),1.08+.10*sin(a)),(s*.138,.17*cos(a-.3),1.08+.17*sin(a-.3)),(s*.138,.25*cos(a),1.08+.25*sin(a))],.006,'ibrass',5,5) for a in np.linspace(0,2*pi,9)[:-1]]
    put(arc(.285,.305,0,2*pi-.001,-.105,.105,'igreen',.0,n=48,cap=False),M@Tr(0,0,1.08)@Ry(90))
    # the hood one looks into, the lamp over the picture, the crank and the slot
    E=M@Tr(0,.17,1.32)@Rx(-48);lt(E@Matrix.Diagonal((1.25,.9,1,1)),[(.075,-.10),(.082,.02),(.105,.10),(.118,.115),(.100,.118),(.070,.03),(.060,-.02)],'ibrass',30);lt(E@Matrix.Diagonal((1.25,.9,1,1)),[(.072,.02),(0,.02)],'iblack',24)
    C_=M@Tr(.135,.12,.92);rd(C_,(0,0,0),(.10,0,0),.014,'isteel',10);tb(C_,[(.10,0,0),(.10,.12,-.05)],.012,'isteel',8);rd(C_,(.10,.12,-.05),(.20,.12,-.05),.022,'imahog',14)
    bx(M,-.05,.05,.285,.315,.98,1.09,'ibrass',.006);bx(M,-.020,.020,.314,.319,1.045,1.052,'iblack',0);S_=M@Tr(0,-.02,1.40);bx(S_,-.20,.20,-.012,.012,.02,.34,'imahog',.01);bx(S_,-.175,.175,.008,.016,.045,.315,'ipaper',0);text('THE LAST\nBATTLE',S_@Tr(0,.018,.18)@Rz(180)@Rx(90),.075,'ired');[rd(S_,(s*.12,0,-.08),(s*.12,0,.03),.012,'ibrass',8) for s in(-1,1)]
mutoscope(At(-3.32,-6.98,0,180))
# ---------------- 6 the theatrophone (Ader 1881, coin service from 1890): the opera, heard by telephone
def theatro(M):
    lt(M,[(0,0),(.22,0),(.21,.03),(.06,.08),(.035,.16),(.045,.40),(.035,.70),(.09,.84),(.0,.84)],'imahog',26);bx(M,-.24,.24,-.17,.17,.84,.87,'imahog',.012);bx(M,-.19,.19,-.13,.12,.87,1.20,'imahog',.014);bx(M,-.155,.155,.118,.126,.90,1.17,'ivoryk',.004);put(slab([(-.22,-.16),(.22,-.16),(.22,.15),(-.22,.15)],1.20,1.225,'idark',.008,1),M);lt(M@Tr(0,0,1.225)@Matrix.Diagonal((1,.7,1,1)),[(.17,0),(.15,.03),(.05,.07),(0,.075)],'imahog',26)
    text('THEATROPHONE',M@Tr(0,.129,1.135)@Rz(180)@Rx(90),.030,'ired');dial(M@Tr(0,.126,1.03)@Rx(-90)@Matrix.Scale(.9,4),.062);bx(M,-.03,.03,.124,.130,.915,.945,'ibrass',.002);bx(M,-.012,.012,.1295,.1315,.928,.932,'iblack',0)
    for s in(-1,1):
        tb(M,[(s*.19,.02,1.10),(s*.25,.05,1.10),(s*.262,.06,1.14)],.008,'ibrass',8,4)
    for s,p,d in((1,(.262,.07,1.06),(0,.35,1)),(-1,(-.262,.07,1.06),(0,.35,1))):
        R_=aim(M@V_(p),M.to_3x3()@V_(d));lt(R_,[(0,-.11),(.014,-.11),(.017,-.02),(.016,.0),(.040,.012),(.044,.03),(.040,.042),(0,.036)],'iblack',22);lt(R_,[(.0445,.014),(.0455,.022),(.0445,.03)],'ibrass',22);tb(M,[M.inverted()@(R_@V_((0,0,-.11))),(p[0]*.95,p[1]*.8,.72),(s*.16,.10,.62),(s*.10,.13,.88)],.0055,'ired',6,8)
theatro(At(-1.92,-11.4,ZG,-90));light((-.9,-11.4,ZG+2.0),12,(1,.80,.52),.2)
# ---------------- 7 the machine barber ("The New-Fangled Barber", French cards of the year 2000, printed 1899-1910)
def barber(M,eye):
    lt(M,[(0,.02),(.33,.02),(.33,.05),(.10,.09),(.06,.20),(.06,.38),(0,.38)],'isteel',30);bx(M,-.29,.29,-.26,.28,.36,.45,'ired',.04);bx(M@Tr(0,-.27,.45)@Rx(8),-.27,.27,-.06,.04,0,.64,'ired',.045);[tb(M,[(s*.31,-.28,.46),(s*.32,-.24,.72),(s*.32,.16,.72),(s*.31,.24,.50)],.022,'ibrass',10,5) for s in(-1,1)];[bx(M,s*.32-.035,s*.32+.035,-.16,.18,.725,.76,'ired',.015) for s in(-1,1)];tb(M,[(-.2,.26,.36),(-.2,.56,.10),(.2,.56,.10),(.2,.26,.36)],.018,'ibrass',8)
    man('suit',M@Tr(0,-.02,.02),eye,0);A=M@Tr(0,.03,1.02);lt(A,spl([(.09,.30),(.17,.25),(.31,.12),(.37,-.10),(.40,-.36)],4),'ilinen',48);N_=M@Tr(0,.03,1.27)
    for a,z in((-.9,-.045),(-.45,-.075),(0,-.09),(.45,-.075),(.9,-.045)):ball(N_,(.120*sin(a),.045+.115*cos(a),z+.085),.043,'iwhite',12)  # lather
    # the machine: a cast frame beside the chair, wheels and belts, five jointed arms
    T=M@Tr(.86,-.22,0);bx(T,-.24,.24,-.22,.22,0,.06,'igun',.015);[tb(T,[(s*.18,y,.05),(s*.10,y*.8,.55),(s*.12,y*.8,1.30)],.030,'igreen',10,5) for s in(-1,1) for y in(-.16,.16)];bx(T,-.20,.20,-.17,.17,1.28,1.72,'igreen',.03);bx(T,-.215,.215,-.185,.185,1.40,1.42,'ibrass',.004);dial(T@Tr(.05,.17,1.58)@Rx(-90),.085);[rd(T,(-.11+.07*i,.17,1.50),(-.11+.07*i,.215,1.50),.017,'ibrass',10) for i in range(2)]
    for z,r,x in((.50,.27,-.02),(1.02,.15,.04)):hp_(T,(x,.20,z),r,.016,'igun','y',36);[tb(T,[(x,.20,z),(x+r*cos(a),.20,z+r*sin(a))],.010,'igun',6) for a in np.linspace(0,2*pi,7)[:-1]];rd(T,(x,.12,z),(x,.25,z),.03,'ibrass',12)
    tb(T,[(-.29,.20,.52),(-.11,.20,1.04)],.007,'ileath',4);tb(T,[(.25,.20,.48),(.19,.20,1.00)],.007,'ileath',4);bx(T,-.02,.40,-.06,.06,.0,.0+.02,'igun',0);tb(T,[(.0,0,1.72),(0,0,1.95)],.05,'ibrass',14)
    Hd=(0,.05,1.42)
    def arm(p,k,q,kind):  # shoulder, elbow, hand (in the chair's space)
        tb(M,[p,k],.017,'ibrass',10);tb(M,[k,q],.013,'ibrass',10);[ball(M,c,r,'igun',14) for c,r in((p,.034),(k,.030),(q,.021))];d=(V_(Hd)-V_(q)).normalized();R_=aim(M@V_(q),M.to_3x3()@d)
        if kind=='razor':bx(R_@Tr(0,0,.02),-.012,.012,-.004,.004,0,.05,'ivoryk',.002);bx(R_@Tr(0,0,.07),-.055,.055,-.0015,.0015,-.012,.012,'isteel',0)
        if kind=='brush':lt(R_,[(0,0),(.014,0),(.018,.04),(.012,.06),(0,.06)],'imahog',14);lt(R_,[(.012,.06),(.034,.115),(.022,.135),(0,.14)],'iwhite',16)
        if kind=='comb':bx(R_@Tr(0,0,.04),-.075,.075,-.004,.004,-.012,.006,'ileath',.002);[bx(R_@Tr(-.070+.0108*i,0,.045),-.0018,.0018,-.002,.002,0,.035,'ileath',0) for i in range(14)]
        if kind=='shears':[tb(R_,[(s*.022,0,.0),(-s*.004,0,.05),(s*.012,0,.13)],.0055,'isteel',5) for s in(-1,1)];[hp_(R_,(s*.026,0,-.012),.018,.004,'isteel','y',14,5) for s in(-1,1)]
        if kind=='puff':lt(R_,[(.006,0),(.02,.03),(.05,.10),(.055,.11)],'ibrass',18)
    top=(.86,-.22,1.92);arm(top,(.62,.30,2.05),(.20,.24,1.47),'razor');arm(top,(.42,-.30,2.12),(.05,-.02,1.77),'shears');arm((.72,-.10,1.62),(.60,.42,1.42),(.16,.30,1.30),'brush');arm(top,(.02,-.62,2.02),(-.13,-.10,1.655),'comb');arm((.72,-.30,1.62),(.45,-.62,1.55),(.16,-.32,1.52),'puff')
_bc=At(-2.05,-24.15,ZG,-62);barber(_bc,(-.2,-22.4,ZG+1.6));light((-.8,-23.4,ZG+2.3),16,(1,.84,.62),.2)
# ---------------- 8 Lilienthal's glider of 1894, 6.7 m wide, hung under the gas bags
def glider(M):
    n=9
    for s in(-1,1):
        rt=(s*.32,0,0);tips=[]
        for i in range(n+1):
            a=rad(62-122*i/n);L=3.03*(1-.42*(i/n)**1.5) if i>0 else 2.55;x=s*(.32+L*cos(a)*1.0);y=.30+L*sin(a)*(.46 if a>0 else .62);z=.40*(L*cos(a)/3)**1.0;tips.append(V_((x,y,z+.10*sin(pi*i/n))))
        ribs=[[V_(rt).lerp(t,u)+V_((0,.12*(1-u),.24*sin(pi*u**.8))) for u in np.linspace(0,1,10)] for t in tips];W_=[p for r in ribs for p in r];F=[];SC=[]
        for i in range(n):
            for j in range(9):a,b=i*10+j,(i+1)*10+j;F.append((a,a+1,b+1,b))
        V=list(W_);o=reg(new('wing',V,F),'glcloth');put(o,M);[tb(M,r,lambda t:.020-.012*t,'iwillow',6) for r in ribs];tb(M,tips,.008,'iwillow',5,3)
        for i in(1,3,5,7):[tb(M,[(s*.20,.1,z),ribs[i][6]],.0028,'igun',3) for z in(.95,-.75)]
    for x in(-.26,.26):tb(M,[(x,1.0,-.10),(x,.5,-.03),(x,-.4,-.03),(x*.6,-1.7,.10),(0,-2.7,.28)],.018,'iwillow',7,5)
    tb(M,[(-.32,.42,-.03),(.32,.42,-.03)],.02,'iwillow',7);tb(M,[(-.32,-.35,-.03),(.32,-.35,-.03)],.02,'iwillow',7);hp_(M,(0,.05,-.02),.36,.018,'iwillow');[tb(M,[(s*.2,.1,-.75),(s*.2,.1,.95)],.016,'iwillow',7) for s in(-1,1)];tb(M,[(-.2,.1,.95),(.2,.1,.95)],.014,'iwillow',6)
    fan=[V_((0,-1.75,.12))]+[V_((.95*sin(a)*(1 if abs(a)<.9 else .85),-1.75-1.05*cos(a),.30)) for a in np.linspace(-1.15,1.15,11)];put(reg(new('tail',fan,[(0,i,i+1) for i in range(1,11)]),'glcloth',smooth=False),M);[tb(M,[fan[0],p],.007,'iwillow',4) for p in fan[1::2]]
    fin=[V_((0,-1.75,.13)),V_((0,-2.75,.30)),V_((0,-2.95,.75)),V_((0,-2.65,1.05)),V_((0,-2.15,.85))];put(reg(new('fin',fin,[(0,1,2,3,4)]),'glcloth',smooth=False),M);tb(M,fin+[fin[0]],.008,'iwillow',4)
    [tb(I4,[M@V_(p),V_(((M@V_(p)).x*.55,(M@V_(p)).y,HZ_-5.45))],.006,'irope',4) for p in((-.26,.6,0),(.26,.6,0),(0,-2.3,.24),(-1.9,.4,.44),(1.9,.4,.44))]
def thin(n,c):  # cloth the light shines through
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;d=N.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*c,1);t=N.new('ShaderNodeBsdfTranslucent');t.inputs[0].default_value=(*c,1);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.42;L.new(d.outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);L.new(x.outputs[0],N['Material Output'].inputs[0]);MATS[n]=m
thin('glcloth',(.93,.92,.88));glider(Tr(-.35,-13.9,ZG+2.95)@Rz(0)@Rx(16));light((-.4,-11.6,ZG+1.9),26,(1,.86,.64),.4)
# ---------------- 9 dinner two metres up (Santos-Dumont in Paris gave his guests high tables and chairs, to feel like flying)
def highdinner(M,h=1.95):
    put(slab(ring_o(.50,48),h-.03,h,'imahog',.01,2),M);lt(M,[(.62,h-.42),(.52,h-.02),(.505,h+.006),(0,h+.006)],'iwhite',40);[tb(M,[(.12*cos(a),.12*sin(a),h-.05),(.18*cos(a),.18*sin(a),h*.5),(.46*cos(a),.46*sin(a),0)],.022,'imahog',8,4) for a in(rad(45),rad(135),rad(225),rad(315))];[hp_(M,(0,0,z),r,.012,'ibrass') for z,r in((.62,.355),(1.25,.23))]
    for s in(-1,1):
        Q=M@Tr(s*.92,0,0)@Rz(s*90);sh=h-.29;[tb(Q,[(x*.8,y*.8,sh),(x*1.35,y*1.35,0)],.018,'imahog',8) for x in(-.2,.2) for y in(-.19,.19)];bx(Q,-.21,.21,-.20,.21,sh,sh+.035,'imahog',.01);bx(Q,-.19,.19,-.18,.19,sh+.035,sh+.075,'sea',.02);[tb(Q,[(x,-.19,sh),(x*1.02,-.27,sh+.62)],.016,'imahog',8) for x in(-.19,.19)];[tb(Q,[(-.19,y,z),(0,y-.03,z+.02),(.19,y,z)],.014,'imahog',7,4) for y,z in((-.235,sh+.36),(-.268,sh+.61))]
        for i in range(5):z=.30*(i+1);k=1.35-.55*z/sh;[tb(Q,[(-.2*k,q*.19*k,z),(.2*k,q*.19*k,z)],.013,'ibrass' if q>0 else 'imahog',7) for q in(-1,1)]
        if s:
            p=Q@V_((0,-.02,0));k=len(OBJ);person(p.x,p.y,0,'p3' if s>0 else 'p7',p.z+sh+.05-.48)
        P_=M@Tr(s*.30,0,h+.006);lt(P_,[(0,.004),(.07,.004),(.115,.016),(.118,.018),(.07,.010),(0,.010)],'china',26);ball(P_,(0,0,.030),.045,'icopper',14,(1.2,.9,.55));G=M@Tr(s*.20,.24,h+.006);lt(G,[(0,0),(.034,.002),(.005,.008),(.004,.09),(.030,.12),(.035,.18),(.031,.18),(.025,.13),(0,.12)],'iglass',18);lt(G,[(0,.150),(.030,.150),(.026,.13),(0,.122)],'wine',16)
    K=M@Tr(0,-.10,h+.006);lt(K,[(0,0),(.075,0),(.06,.015),(.014,.03),(.012,.20),(0,.20)],'ibrass',20);[tb(K,[(0,0,.19),(s*.05,0,.17),(s*.10,0,.20),(s*.10,0,.24)],.007,'ibrass',7,4) for s in(-1,1)]
    for x in(-.10,0,.10):lt(K@Tr(x,0,.24 if x else .20),[(.011,0),(.011,.10),(0,.10)],'ivoryk',10);ball(K,(x,0,(.36 if x else .32)),.011,'iglow',8,(1,1,1.8))
    B=M@Tr(-.05,.27,h+.006);lt(B,[(0,0),(.038,0),(.040,.17),(.014,.24),(.014,.30),(0,.30)],'greent',16)
highdinner(Tr(.28,-15.9,TOP)@Rz(18))
# ---------------- 10 the equilibrator (Wellman, 1906-1910): a long trailing tail of ballast that holds the ship at one height
def equilibrator():
    p=cv([(0,-20.6,-.3),(0,-21.5,-4),(.6,-25,-11),(1.5,-31,-18),(2.2,-41,-25),(2.0,-53,-30.5),(.8,-66,-34.5),(-.6,-79,-37)],8);n=58;c=[p[0]];L=[0]
    for a,b in zip(p,p[1:]):L.append(L[-1]+(b-a).length)
    at=lambda q:next((a.lerp(b,(q-l0)/(l1-l0)) for a,b,l0,l1 in zip(p,p[1:],L,L[1:]) if l0<=q<=l1),p[-1]);tb(I4,p,.07,'igun',8);e=L[-1]
    for i in range(3,n):
        a,b=at(e*(i+.08)/n),at(e*(i+.92)/n);d=b-a;m='ileath' if i%4 else 'ired';lt(aim(a,d),spl([(.07,0),(.42,d.length*.08),(.50,d.length*.24),(.50,d.length*.76),(.42,d.length*.92),(.07,d.length)],2),m,18);[lt(aim(a.lerp(b,t),d),[(.505,-.03),(.525,0),(.505,.03)],'ibrass',18) for t in(.3,.7)]
    W=Tr(0,-19.6,-.75);rd(W,(-.9,0,0),(.9,0,0),.42,'imahog',26);[rd(W,(s*.92,0,0),(s*1.0,0,0),.62,'igun',30) for s in(-1,1)];coil(W@Tr(-.85,0,0)@Ry(90),.46,0,1.7,20,.045,'irope',16,5)
equilibrator()
INVCAMS=dict(wireless=((-3.30,-4.45,1.62),(-4.08,-6.1,.98),62,.35),cat=((.42,-12.98,1.58),(-.04,-11.5,1.18),60,.75),pigeons=((-2.15,-19.15,1.55),(-2.95,-17.3,1.17),72,.75),topophone=((-3.78,-19.42,1.74),(-2.2,-21.0,1.50),84,.35),mutoscope=((-2.35,-8.55,1.62),(-3.42,-6.9,1.10),62,.7),theatro=((-1.02,-10.72,ZG+1.55),(-1.95,-11.5,ZG+.93),58,.1),
 barber=((-.35,-22.75,ZG+1.72),(-2.2,-24.45,ZG+1.22),70,.35),glider=((-1.75,-9.1,ZG+1.45),(.0,-14.0,ZG+2.75),88,.1),highdinner=((-.95,-19.6,TOP+1.7),(.35,-15.2,TOP+1.55),78,.0),equilibrator=((-34,-74,-24),(0,-34,-12),74,.05),
 lounge2=((1.9,-15.9,Z_ if 0 else 1.66),(-1.3,-9.0,1.05),88,.75))
