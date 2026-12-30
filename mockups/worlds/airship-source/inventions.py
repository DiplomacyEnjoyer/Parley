# Leonardo finally got a budget: his own odd inventions on his ship. Cheap test pictures for the owner to choose from (30 Dec 2026); nothing here is a finished model.
# INV=1 FORM=row|tail|cork VIEW=out_row,organ,hall,lounge,deck,bath python leonardo.py view      run by leonardo.py, after the ship itself. What is a real design and what is ours, with sources: https://claude.ai/artifact/NMka5cU5ZAqZSCzMh5kzX5
mat('glass_',(.80,.88,.86),.08);mat('ivory',(.80,.74,.60),.5);mat('bronze',(.42,.26,.12),.35);mat('hide',(.36,.20,.10),.75);mat('waxy',(.78,.60,.30),.45);mat('white_',(.86,.84,.78),.6);mat('sky15',(.03,.07,.24),.6);mat('wetw',(.05,.30,.36),.1)
MATS['bronze'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.8
mat('steel15',(.42,.43,.44),.32);MATS['steel15'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.75
V_=Vector
def ball(p,r,m,n=12,sx=1,sy=1,sz=1,M=I4):return put(L_(I4,[(r*sin(t),-r*cos(t)) for t in S1(0,pi,n//2+2)],m,n),M@Tr(*p)@Matrix.Diagonal((sx,sy,sz,1)))
def ln(M,pts,r,m='walnut',n=5):return tube([M@V_(p) for p in pts],r,m,n)
def wheel(M,r,m='oakm',w=.03,k=6,peg=0):  # a spoked wheel in the plane of M's x and y
    put(ring3(r,w,m),M);[ln(M,[(0,0,0),(r*cos(a),r*sin(a),0)],w*.7,m,4) for a in np.linspace(0,2*pi,k+1)[:-1]];put(L_(I4,[(0,-w*1.6),(w*2.4,-w*1.6),(w*2.4,w*1.6),(0,w*1.6)],'gilt',12),M)
    [ln(M,[(r*cos(a),r*sin(a),0),(r*cos(a),r*sin(a),w*4)],w*.55,'walnut',4) for a in np.linspace(0,2*pi,peg+1)[:-1]]
def organista(M):  # Codex Atlanticus f. 93r, about 1488: an endless bow runs over wheels and rubs the strings that the keys lift to it. The pegged drum that plays it is borrowed from his drum cart, f. 837r. Front is +y.
    [L_(M@Tr(x,y,0),spl([(.055,0),(.035,.06),(.06,.16),(.03,.30),(.055,.50),(.06,.62)],2),'walnut',12) for x in(-.9,0,.9) for y in(-.42,.28)];B_(M,-1.0,1.0,-.45,-.39,.10,.16,'walnut',bev=0)
    B_(M,-1.05,1.05,-.55,.36,.62,.90,'walnut',bev=.01);[B_(M,-1.07,1.07,-.57,.38,z,z+.03,'gilt',bev=0) for z in(.62,.88)];B_(M,-.72,.72,.36,.60,.70,.74,'walnut',bev=0)
    for i in range(23):  # the keys, some of them pressed by nobody
        x=-.68+.0615*i;p=.018 if i in(4,8,11,16) else 0;B_(M,x-.027,x+.027,.36,.585,.745-p,.768-p,'ivory',bev=0);i%7 in(1,2,4,5,6) and B_(M,x+.012,x+.048,.36,.48,.768-p,.788-p,'walnut',bev=0)
    for i in range(23):x=-.68+.0615*i;ln(M,[(x,.30,.96),(x*.9,-.50,.96)],.004,'gilt',3);L_(M@Tr(x*.9,-.50,.90),[(.010,0),(.010,.10),(0,.10)],'iron',6)
    B_(M,-.75,.75,.27,.30,.90,.955,'oakm',bev=0);B_(M,-.72,.72,-.46,-.43,.90,.955,'oakm',bev=0)
    for x in(-.86,.86):put(L_(I4,[(0,-.07),(.09,-.07),(.09,.07),(0,.07)],'oakm',18),M@Tr(x,-.02,.985)@Rx(90));ln(M,[(x,-.14,.985),(x,.10,.985)],.014,'iron',6)
    for z in(1.078,.892+.0):B_(M,-.86,.86,-.06,.02,z-.004,z+.004,'white_',bev=0)  # the endless bow
    put(L_(I4,[(0,-.70),(.115,-.70),(.115,.70),(0,.70)],'oakm',26),M@Tr(0,-.27,1.20)@Ry(90));[put(L_(I4,[(.12,t-.012),(.125,t-.012),(.125,t+.012),(.12,t+.012)],'gilt',26),M@Tr(0,-.27,1.20)@Ry(90)) for t in(-.69,0,.69)]
    for i in range(110):a=i*2.39996;x=-.66+.0123*i*.97;ln(M,[(x,-.27+.11*cos(a),1.20+.11*sin(a)),(x,-.27+.142*cos(a),1.20+.142*sin(a))],.006,'gilt',4)
    [ln(M,[(-.68+.0615*i,-.14,1.17),(-.68+.0615*i,.20,1.02),(-.68+.0615*i,.33,.93)],.005,'walnut',3) for i in range(23)]
    for s in(-1,1):B_(M,s*.985-.075,s*.985+.075,-.40,.34,.90,1.36,'walnut',bev=.012);B_(M,s*.985-.09,s*.985+.09,-.42,.36,1.36,1.39,'gilt',bev=0)
    # its back: a painted half round with gold knots
    pts=[(-1.05,.90)]+[(1.05*-cos(t),1.38+.62*sin(t)) for t in S1(0,pi,25)]+[(1.05,.90)];k=len(pts);reg(new('back',[M@V_((x,-.56,z)) for x,z in pts]+[M@V_((x,-.60,z)) for x,z in pts],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]),'sky15',smooth=False)
    ln(M,[(x,-.555,z) for x,z in pts],.03,'gilt',6);ln(M,[((.62+.10*cos(9*t))*cos(t),-.545,1.42+(.40+.09*cos(9*t))*sin(t)) for t in S1(0,pi,90)],.012,'gilt',4);ln(M,[((.62-.10*cos(9*t))*cos(t),-.545,1.42+(.40-.09*cos(9*t))*sin(t)) for t in S1(0,pi,90)],.012,'gilt',4)
    [ln(M,[(.13*cos(a),-.545,1.58+.13*sin(a)),(.24*cos(a),-.545,1.58+.24*sin(a))],.010,'gilt',4) for a in np.linspace(0,2*pi,17)[:-1]];put(L_(I4,[(0,0),(.10,0),(.10,.02),(0,.03)],'gilt',18),M@Tr(0,-.555,1.58)@Rx(-90))
    # what one touches: right a crank for one's own volume, left a lever for the next piece, below it a knob to stop
    C=M@Tr(.985,.345,1.14)@Rx(-90);put(L_(I4,[(0,0),(.13,0),(.13,.015),(0,.02)],'gilt',24),C);[ln(M,[(.985+.15*cos(a),.352,1.14+.15*sin(a)),(.985+(.16+.012*i)*cos(a),.352,1.14+(.16+.012*i)*sin(a))],.006,'ivory',4) for i,a in enumerate(S1(rad(215),rad(-35),9))]
    q=(.985+.12*cos(.9),.40,1.14+.12*sin(.9));ln(M,[(.985,.35,1.14),(.985,.40,1.14),q],.016,'iron',8);ln(M,[q,(q[0],.52,q[2])],.028,'oakm',10)
    B_(M,-1.00,-.97,.335,.352,1.06,1.32,'gilt',bev=0);ln(M,[(-.985,.30,1.10),(-.985,.50,1.26)],.013,'iron',8);ball((-.985,.52,1.275),.042,'oakm',14,M=M);ln(M,[(-.985,.34,1.00),(-.985,.42,1.00)],.012,'iron',6);ball((-.985,.43,1.00),.032,'rust',12,M=M)
def water_clock(M):  # Royal Collection 912716, about 1508-10: 24 equal pipes, each wider than the last, fill one after another; a figure strikes the bell. Here they count the turn's time.
    L_(M,[(0,0),(.82,0),(.82,.10),(.76,.14),(.76,.40),(.80,.44),(0,.44)],'walnut',36);put(ring3(.80,.022,'gilt',.12,41),M);put(ring3(.80,.022,'gilt',.44,41),M);a=0;w=[.0215*sqrt_(i+1) for i in range(24)];T=sum(w)
    for i,r in enumerate(w):
        a+=w[i]/T*pi;R=.64;p=(R*sin(a),R*cos(a),.44);a+=w[i]/T*pi;f=1. if i<14 else .45 if i==14 else 0
        [put(ring3(r,.006,'gilt',z,13),M@Tr(*p)) for z in(.02,.66,1.30)];[ln(M,[(p[0]+r*cos(t),p[1]+r*sin(t),.44),(p[0]+r*cos(t),p[1]+r*sin(t),1.74)],.0035,'ivory',3) for t in np.linspace(0,2*pi,7)[:-1]]
        f and L_(M@Tr(*p),[(0,.01),(r*.88,.01),(r*.88,1.28*f),(0,1.28*f)],'wetw',12)
    L_(M,[(.10,.44),(.05,.55),(.05,1.72),(.34,1.78),(.34,1.82),(0,1.82)],'oakm',18);L_(M@Tr(.20,0,2.02),spl([(.20,0),(.17,.05),(.12,.20),(.09,.28),(0,.31)],3),'bronze',22);ln(M,[(.20,0,2.32),(.20,0,2.44),(-.02,0,2.44),(-.02,0,1.80)],.016,'iron',6)
    N=M@Tr(-.17,0,1.82);ln(N,[(-.04,0,0),(-.03,0,.22)],.035,'bronze',7);ln(N,[(.04,0,0),(.03,0,.22)],.035,'bronze',7);L_(N@Tr(0,0,.20),[(0,0),(.10,0),(.075,.10),(.09,.22),(.03,.26),(0,.26)],'bronze',12);ball((0,0,.53),.06,'bronze',M=N);ln(N,[(.07,0,.42),(.16,0,.52),(.24,0,.40)],.022,'bronze',6);ball((.25,0,.37),.035,'iron',M=N)
def knight(M):  # sketches in the Codex Atlanticus, about 1495, put together by later scholars: armour moved by cords and wheels. Front is +y.
    for s in(-1,1):
        L_(M@Tr(s*.13,0,.06),spl([(.075,0),(.055,.10),(.085,.32),(.065,.44),(.09,.52),(.105,.74),(.11,.86)],2),'steel15',14);B_(M,s*.13-.055,s*.13+.055,-.10,.20,0,.07,'steel15',bev=.02);ball((s*.13,.05,.50),.075,'gilt',10,M=M)
        ball((s*.29,0,1.42),.115,'steel15',12,M=M);ln(M,[(s*.31,0,1.38),(s*.36,.02,1.12)],.055,'steel15',9);ball((s*.36,.03,1.10),.06,'gilt',10,M=M)
    ln(M,[(-.36,.03,1.10),(-.34,.24,1.0)],.048,'steel15',9);ball((-.34,.27,.99),.055,'steel15',M=M);ln(M,[(-.34,.28,.05),(-.34,.28,2.25)],.016,'walnut',6);L_(M@Tr(-.34,.28,2.25),[(.03,0),(.045,.04),(0,.26)],'steel15',8)
    ln(M,[(.36,.03,1.10),(.34,.16,1.36),(.22,.18,1.62)],.045,'steel15',9);ball((.18,.17,1.67),.05,'steel15',M=M)  # he lifts his visor to those who come in
    L_(M@Matrix.Diagonal((1,.72,1,1)),spl([(.17,.86),(.24,.80),(.18,1.02),(.25,1.25),(.24,1.42),(.10,1.52),(.07,1.56)],3),'steel15',20);[ln(M,[(x,.185-.3*abs(x)**1.5,.98),(x,.19-.3*abs(x)**1.5,1.40)],.006,'gilt',4) for x in(-.1,0,.1)]
    L_(M@Tr(0,0,1.55),spl([(.085,0),(.125,.06),(.13,.16),(.10,.26),(0,.30)],3),'steel15',18);B_(M,-.10,.10,.09,.125,1.665,1.69,'walnut',bev=0);put(arc(.11,.15,rad(35),rad(145),1.72,1.80,'gilt',.005,n=12),M);leafy(*(M@V_((0,-.03,1.84))),10,.34,.05,.25,5,'rust')
def lion(M,open_=1):  # no drawing survives, but Lomazzo (1584) and Vasari tell of it: in 1515 it walked up to the King of France and opened its breast, full of lilies. Front is +y.
    ln(M,[(0,-.62,.66),(0,-.30,.72),(0,.10,.72),(0,.34,.78)],lambda t:.20+.05*sin(pi*t),'cartw',14);ball((0,.36,.80),.25,'cartw',16,M=M);ball((0,-.62,.64),.215,'cartw',14,M=M)
    for s in(-1,1):
        for y,d in((.34,.10 if s>0 else -.06),(-.60,-.08 if s>0 else .10)):
            ln(M,[(s*.15,y,.66),(s*.17,y+d*.4,.36),(s*.16,y+d,.10)],lambda t:.085-.030*t,'cartw',9);B_(M,s*.16-.07,s*.16+.07,y+d-.07,y+d+.13,0,.10,'oakm',bev=.03);put(L_(I4,[(0,-.02),(.05,-.02),(.05,.02),(0,.02)],'gilt',12),M@Tr(s*.24,y,.64)@Ry(90))
    H=M@Tr(0,.50,1.10);ball((0,0,0),.17,'cartw',16,M=H);B_(H,-.085,.085,.10,.27,-.11,.03,'cartw',bev=.03);B_(H,-.035,.035,.25,.285,-.01,.035,'walnut',bev=.01);B_(H,-.07,.07,.10,.25,-.155,-.125,'walnut',bev=.01);[ball((s*.075,.145,.055),.028,'gilt',10,M=H) for s in(-1,1)];[ball((s*.13,-.02,.15),.05,'cartw',10,M=H) for s in(-1,1)]
    for j,(r,k,y) in enumerate(((.18,15,.05),(.21,17,-.04),(.22,17,-.13))):[ln(H,[(r*.7*cos(a),y,r*.7*sin(a)),(r*1.35*cos(a+.15),y-.05,r*1.35*sin(a+.15)),(r*1.75*cos(a+.05),y-.13,r*1.75*sin(a+.05))],lambda t:.034*(1-t*.75),'walnut' if j%2 else 'hide',5) for a in np.linspace(0,2*pi,k+1)[:-1]]
    ln(M,[(0,-.80,.70),(0,-1.02,.62),(0,-1.14,.80),(0,-1.10,1.02)],.025,'cartw',7);ball((0,-1.09,1.07),.06,'hide',M=M)
    if open_:
        for s in(-1,1):B_(M@Tr(s*.15,.60,.80)@Rz(s*-62),-.01 if s>0 else -.15,.15 if s>0 else .01,-.012,.012,-.17,.16,'cartw',bev=0)
        B_(M,-.14,.14,.57,.605,.63,.96,'sky15',bev=0);
        for i,(x,z) in enumerate(((-.09,.92),(.0,1.0),(.09,.93),(-.05,.80),(.06,.80),(0,.88))):
            e=V_((x*1.7,.86+.03*(i%2),z+.02));ln(M,[(x*.4,.60,.68),(x,.74,z-.10),e],.008,'greent',4)
            for a in np.linspace(0,2*pi,7)[:-1]:ln(M,[e,e+V_((.05*cos(a),.04,.05*sin(a))),e+V_((.085*cos(a),.03,.085*sin(a)))],lambda t:.016*(1-.7*t),'white_',5)
            ball(e+V_((0,.045,0)),.012,'gilt',6,M=M)
def drum_cart(M):  # Codex Atlanticus f. 837r: a cart whose wheels turn pegged drums, which lift and let go ten sticks. Front is +y.
    for s in(-1,1):wheel(M@Tr(s*.50,0,.42)@Ry(90),.42,'oakm',.032,10);L_(M@Tr(s*.33,.42,.52),[(0,0),(.07,0),(.07,.42),(0,.42)],'oakm',14);[ln(M,[(s*(.33+.075*cos(i*2.4)),.42+.075*sin(i*2.4),.56+.03*i),(s*(.33+.10*cos(i*2.4)),.42+.10*sin(i*2.4),.56+.03*i)],.008,'gilt',4) for i in range(12)];[ln(M,[(s*.36,.34,.60+.08*i),(s*.34,.06,.72+.06*i),(s*.27,-.02,.78+.05*i)],.010,'ivory',5) for i in range(5)]
    ln(M,[(-.55,0,.42),(.55,0,.42)],.028,'walnut',6);[B_(M,s*.42-.03,s*.42+.03,-.55,.85,.44,.50,'walnut',bev=0) for s in(-1,1)];B_(M,-.42,.42,.62,.68,.44,.50,'walnut',bev=0);D_=M@Tr(0,-.26,.86);put(L_(I4,[(.36,-.24),(.36,.24)],'rust',30),D_@Ry(90));[put(L_(I4,[(0,z),(.36,z)],'ivory',30),D_@Ry(90)) for z in(-.235,.235)];[put(ring3(.37,.022,'gilt',z,31),D_@Ry(90)) for z in(-.24,.24)]
    [ln(D_,[(-.24,.37*cos(a),.37*sin(a)),(.24,.37*cos(a+.2),.37*sin(a+.2)),(-.24,.37*cos(a+.4),.37*sin(a+.4))],.007,'rope',3) for a in np.arange(0,2*pi,.4)];[ln(M,[(s*.42,.80,.47),(s*.30,1.25,.12)],.024,'walnut',5) for s in(-1,1)]
def spring_cart(M):  # Codex Atlanticus f. 812r, 1478-85: wound springs drive it a few metres. Ours carries the wine. Front is +y.
    B_(M,-.32,.32,-.40,.30,.26,.30,'oakm',bev=0);[B_(M,s*.30-.03,s*.30+.03,-.42,.34,.20,.28,'walnut',bev=0) for s in(-1,1)];[wheel(M@Tr(s*.38,-.18,.20)@Ry(90),.20,'oakm',.02,6,14) for s in(-1,1)];wheel(M@Tr(0,.46,.11)@Ry(90),.11,'oakm',.016,4);ln(M,[(0,.30,.26),(0,.46,.24),(0,.46,.11)],.018,'walnut',5)
    for s in(-1,1):wheel(M@Tr(s*.15,-.06,.33),.135,'oakm',.014,6,18);ln(M,[(s*.31,.26,.36),(s*.20,.20,.38),(0,.24,.38)],.014,'iron',5)
    [ln(M,[(x,y,.30),(x,y,.62)],.012,'gilt',5) for x in(-.26,.26) for y in(-.34,.22)];B_(M,-.30,.30,-.38,.26,.62,.64,'walnut',bev=0);put(ring3(.0,.0001,'gilt'),M)
    L_(M@Tr(0,-.10,.64),spl([(.07,0),(.10,.08),(.09,.18),(.03,.24),(.035,.34),(0,.34)],3),'copper',16);[L_(M@Tr(x,y,.64),[(.03,0),(.006,.01),(.006,.07),(.035,.10),(.032,.15)],'gilt',12) for x,y in((-.2,.12),(.2,.12),(-.2,-.28),(.2,-.28),(0,.17))]
def balance_wheel(M):  # Codex Atlanticus ff. 473r, 557v, 921v, 1487-90: rolling balls were to keep it turning for ever; he proved it cannot. In M's x,z plane, front +y.
    for s in(-1,1):ln(M,[(-.55,s*.16,0),(0,s*.16,1.02),(.55,s*.16,0)],.035,'walnut',6);ln(M,[(-.65,s*.16,.03),(.65,s*.16,.03)],.035,'walnut',5)
    ln(M,[(0,-.22,1.02),(0,.22,1.02)],.03,'iron',8);W=M@Tr(0,0,1.02)@Rx(90)
    [put(ring3(.80,.035,'oakm',z,49),W) for z in(-.07,.07)];[put(ring3(.14,.03,'gilt',z,17),W) for z in(-.07,.07)]
    for i in range(12):
        a=2*pi*i/12;c=[W@V_(((.14+.66*t)*cos(a+.75*sin(pi*t/2)*1.),(.14+.66*t)*sin(a+.75*sin(pi*t/2)),0)) for t in S1(0,1,8)];tube(c,.012,'walnut',4);t=.92 if cos(a+.7)>0 else .30;b=((.14+.66*t)*cos(a+.75*sin(pi*t/2)+.10),(.14+.66*t)*sin(a+.75*sin(pi*t/2)+.10),0);ball(b,.052,'bronze',10,M=W)
def paradise(z=5.35,cols=('p1','p2','p3','p4','p5','p6','p7')):  # the Feast of Paradise, Milan, 13 January 1490: half a gilded egg full of stars, with the planets turning in it. Ours: one planet for each power.
    M=Tr(0,0,z);tube([(0,0,z+1.45),(0,0,z-.12)],.03,'gilt',7);E=[(1.05*sin(t),1.02-1.02*cos(t)*0+.75*(cos(t))-.75) for t in S1(0,pi/2,9)];L_(M@Tr(0,0,.35),[(r,h) for r,h in E][::-1],'gilt',36);L_(M@Tr(0,0,.34),[(r*.975,h-.012) for r,h in E],'sky15',36)
    rr_=np.random.default_rng(4)
    for i in range(46):t=rr_.uniform(.25,1.5);a=rr_.uniform(0,2*pi);ball((1.0*sin(t)*cos(a),1.0*sin(t)*sin(a),.35+.75*cos(t)+.235),.014,'gas',6,M=M)
    ball((0,0,.02),.17,'gas',16,M=M);light(M@V_((0,0,-.02)),26,(1,.80,.45),.2);[ln(M,[(.17*cos(a),.17*sin(a),.02),(.28*cos(a),.28*sin(a),.02)],.012,'gilt',4) for a in np.linspace(0,2*pi,13)[:-1]]
    for i in range(7):
        r=.72+.27*i;a=i*2.4+.5;y=.16-.035*i;put(ring3(r,.010,'gilt',y,73),M);ln(M,[(0,0,.40),(r*.55*cos(a),r*.55*sin(a),.34),(r*cos(a),r*sin(a),y)],.013,'gilt',5);p=(r*cos(a),r*sin(a),y-.04);ball(p,.085+.012*(i%3),cols[i],16,M=M);put(ring3(.14,.007,'gilt',0,21),M@Tr(*p)@Rx(25))
    [ln(M,[(2.34*cos(a),2.34*sin(a),-.05),(1.05*cos(a),1.05*sin(a),.36)],.006,'gilt',3) for a in np.linspace(0,2*pi,9)[:-1]]
def instruments(M):  # a wind gauge (Codex Atlanticus f. 675r) and a pendulum under glass that shows the tilt (f. 1058r)
    L_(M,spl([(.22,0),(.20,.05),(.07,.12),(.06,.80),(.16,.92),(.30,.94),(.30,.97),(0,.97)],2),'walnut',22);A=M@Tr(-.13,0,.97);ln(A,[(-.02,0,0),(-.02,0,.42)],.012,'gilt',5);ln(A,[(-.02+.34*sin(t),0,.42-.34*cos(t)) for t in S1(0,1.4,14)],.010,'gilt',5);[ln(A,[(-.02+.34*sin(t),0,.42-.34*cos(t)),(-.02+.37*sin(t),0,.42-.37*cos(t))],.005,'ivory',3) for t in S1(0,1.4,8)];B_(A@Tr(-.02,0,.42)@Ry(-38),-.004,.004,-.05,.05,-.33,0,'copper',bev=0)
    G=M@Tr(.16,0,.97);[ln(G,[(.10*cos(a),.10*sin(a),0),(.10*cos(a),.10*sin(a),.14),(.05*cos(a),.05*sin(a),.21),(0,0,.23)],.003,'ivory',3) for a in np.linspace(0,2*pi,9)[:-1]];ln(G,[(0,0,.22),(.008,0,.06)],.003,'iron',3);ball((.008,0,.05),.022,'gilt',M=G);put(ring3(.105,.010,'gilt',.005,21),G)
def flyer(M,s=2.3):  # Manuscript B f. 74v, 1488-90: a man lies in it and beats the wings with his feet. It hangs under the awning and beats slowly.
    for k in(-1,1):batwing(M@Tr(k*.16,0,0)@Ry(-k*10),s,k,False)
    [ln(M,[(x,-1.05,-.10),(x,.75,-.10)],.022,'walnut',5) for x in(-.18,.18)];[ln(M,[(-.18,y,-.10),(.18,y,-.10)],.018,'walnut',5) for y in(-1.0,-.4,.2,.7)];[ln(M,[(-.18,y,-.10),(0,y,.16),(.18,y,-.10)],.018,'oakm',5) for y in(-.5,.5)];ln(M,[(0,-.5,.16),(0,.5,.16)],.018,'oakm',5);[ln(M,[(x,.5,.0),(x*.6,-.95,-.14)],.006,'rope',3) for x in(-.14,.14)];batwing(M@Tr(0,-1.0,-.05)@Rz(180),.55,1,False);batwing(M@Tr(0,-1.0,-.05)@Rz(180),.55,-1,False)
def wax_beast(M,k=0):  # Vasari: he made thin hollow beasts of wax and blew into them, and they flew. Ours are full of warm air.
    ball((0,0,0),.20,'waxy',14,.85,1.45,.95,M=M);ball((0,.33,.10),.11,'waxy',12,M=M);[ln(M,[(s*.09,y,-.12),(s*.11,y+.02,-.27)],lambda t:.045-.02*t,'waxy',7) for s in(-1,1) for y in(-.16,.16)];ln(M,[(0,-.27,.02),(0,-.38,.10),(0,-.40,.20)],.015,'waxy',5)
    if k==0:[ln(M,[(s*.05,.34,.19),(s*.12,.33,.27),(s*.10,.36,.33)],.014,'ivory',5) for s in(-1,1)]
    if k==1:[ln(M,[(s*.05,.31,.18),(s*.07,.27,.34)],lambda t:.030*(1-.5*t),'waxy',6) for s in(-1,1)]
    if k==2:[batwing(M@Tr(s*.12,.05,.08),.42,s,False) for s in(-1,1)]
def smoke_jack(y):  # Codex Atlanticus f. 21r, about 1480: the hot air of the fire turns a fan in the chimney and the fan turns the spit. Ours turns the screws as well.
    M=Tr(0,y,0);[put(ring3(.62,.035,'gilt',z,33),M) for z in(3.42,4.62)];[ln(M,[(.35*cos(a),.35*sin(a),3.25),(.62*cos(a),.62*sin(a),3.42),(.62*cos(a),.62*sin(a),4.62)],.022,'iron',5) for a in np.linspace(0,2*pi,9)[:-1]]
    for i in range(8):a=2*pi*i/8;R_=M@Tr(0,0,3.85)@Rz(math.degrees(a))@Rx(32);B_(R_,.05,.56,-.13,.13,-.008,.008,'copper',bev=0)
    ln(M,[(0,0,3.3),(0,0,5.0)],.035,'iron',7);wheel(M@Tr(0,0,4.72),.52,'oakm',.035,8,26)
    for s in(-1,1):cage(M@Tr(s*.50,0,4.86)@Ry(90)@Tr(0,0,-.10 if s>0 else -.10),.12,.26);ln(M,[(s*.50,0,4.86),(s*3.4,0,4.86)],.045,'walnut',6);wheel(M@Tr(s*3.4,0,4.86)@Ry(90),.42,'oakm',.032,6,22);ln(M,[(s*3.6,0,0),(s*3.6,0,5.05)],.07,'walnut',6)
    ln(M,[(0,1.42,.78),(0,1.42,.78)],.01,'iron',4);ln(M,[(-.95,1.55,.80),(.95,1.55,.80)],.018,'iron',6);[ln(M,[(s*.85,1.55,0),(s*.85,1.55,.84)],.022,'iron',5) for s in(-1,1)];wheel(M@Tr(.95,1.55,.80)@Ry(90),.16,'iron',.014,5);ln(M,[(.95,1.55,.96),(.55,.2,3.95)],.007,'rope',3)
    [ball((x,1.55,.80),.115,'rust',12,1.35,1,.9,M=M) for x in(-.42,.0,.42)];[ln(M,[(x+.1,1.55+s*.07,.80),(x+.23,1.55+s*.10,.86)],.020,'rust',5) for x in(-.42,0,.42) for s in(-1,1)]
def diver(M):  # Codex Arundel f. 24v: a suit of leather with cane pipes to a float. One of the old men has put it on for the tub.
    ln(M,[(0,0,-.35),(0,0,.12),(0,0,.30)],lambda t:.24-.07*t,'hide',14);[ln(M,[(s*.20,0,.22),(s*.42,.12,.10),(s*.46,.28,.12)],.07,'hide',8) for s in(-1,1)];ball((0,0,.50),.205,'hide',18,1,1.02,1.1,M=M);[put(L_(I4,[(0,.03),(.052,.03),(.052,0),(.070,0),(.070,.045),(.052,.05)],'gilt',16),M@Tr(s*.080,.175,.54)@Rz(-s*16)@Rx(-90)) for s in(-1,1)];put(ring3(.17,.022,'rope',.31,21),M)
    F_=(-.55,.62,.03);[ln(M,[(s*.04,.19,.42),(s*.06-.05,.36,.45),(-.30+s*.05,.55,.40),(-.52+s*.05,.62,.22),(-.55+s*.04,.62,.10)],.022,'cartw',7) for s in(-1,1)];L_(M@Tr(*F_),[(0,-.03),(.17,-.03),(.19,.02),(.17,.07),(0,.07)],'oakm',18);L_(M@Tr(*F_),[(.10,.07),(.10,.16),(.02,.22),(0,.22)],'gilt',14)
# ---------------------------------------------------------------- where they stand (x to starboard, y to the bow)
part('hall')
organista(At(3.95,-5.35,0,0));light((3.95,-3.9,2.5),14,(1,.80,.52),.2);water_clock(At(-3.35,-5.3,0));knight(At(2.0,-6.75,0,0));knight(At(-2.0,-6.75,0,0));paradise();drum_cart(At(5.35,-1.5,0,60));instruments(At(0,6.7,0,180))
part('lounge')
lion(At(-2.75,-8.35,0,-42));spring_cart(At(-2.05,-14.35,0,125));balance_wheel(At(3.35,-16.6,0,14));flyer(Tr(0,-14.6,3.45),1.75)
for i,(x,y,z) in enumerate(((-1.9,-11.4,2.40),(2.0,-12.0,2.62),(1.2,-9.6,2.70))):wax_beast(Tr(x,y,z)@Rz(40-60*i),i);tube([(x,y,z-.2),(x+.05,y,z-.7),(x-.02,y+.03,z-1.1)],.004,'rope',3)
part('deck');smoke_jack(FY)
part('bath');diver(Tr(.95,BY-1.15,.88)@Rz(-25))
part('hull')
def push(X,y,z,R,H,flip=1,hang=True,n=44):  # one of his screws laid on its side, on a strut from the hull's ribs
    k0=len(OBJ);M=Tr(X,y,z)@Rx(90);screw(M@Matrix.Diagonal((flip,1,1,1)),R,H,turns=1.6,n=n);PROPS.append((M,OBJ[k0:]));s=1 if X>0 else -1
    if hang:
        r=hr(y);[tube([(s*r*cos(a),y+d,HZ1+r*sin(a)),(X,y+e,z)],w,'walnut',6) for a,d,e,w in((-.15,.0,.6,.10),(-.75,.0,.6,.10),(-.45,3.4,.8,.07),(-.15,-H-.4,-H,.07),(-.75,-H-.4,-H,.07))];wheel(Tr(X,y+.5,z)@Rx(90),.75,'oakm',.05,8,24)
def ribbon(y0,y1,w,turns,hand,starts=2,ph=0.):  # his screw wound round the hull itself
    n=72
    for q in range(starts):
        V=[];E=[]
        for i in range(n+1):
            t=i/n;a=ph+hand*2*pi*turns*t+2*pi*q/starts;y=y0+(y1-y0)*t;r=hr(y);e=w*min(1,sin(pi*min(1,max(0,t)))**.55+.05)
            for j in range(5):f=(r*.99+e*j/4);V.append((f*sin(a),y+.10*e*sin(pi*j/4),HZ1-f*cos(a)))
            E.append(V[-1])
        reg(new('screwband',V,[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for i in range(n) for j in range(4)]),'linen');tube(E,.07,'rope',5)
        for i in range(0,n+1,3):tube([V[i*5],V[i*5+4]],.055,'walnut',4)
    for y in(y0,y1):r=hr(y)*1.03+.12;tube([(r*sin(t),y,HZ1-r*cos(t)) for t in np.linspace(0,2*pi,49)],.22,'walnut',6);tube([(r*1.02*sin(t),y,HZ1-r*1.02*cos(t)) for t in np.linspace(0,2*pi,49)],.10,'gilt',5)
    k=int(hr(y0)*5);r=hr(y0)*1.03+.3;[tube([(r*sin(t),y0,HZ1-r*cos(t)),(r*1.035*sin(t),y0,HZ1-r*1.035*cos(t))],.08,'oakm',4) for t in np.linspace(0,2*pi,k+1)[:-1]]
if FORM=='row':
    for s in(-1,1):
        for i,(y,z,R) in enumerate(((6.,12.6,4.2),(-19.,12.4,4.8),(-45.,13.2,5.2))):push(s*(hr(y)*.93+R*1.05),y,z,R,R*1.75,s)
if FORM=='tail':
    y=HY_-.5*HL_+1.2;k0=len(OBJ);M=Tr(0,y,HZ1)@Rx(90);screw(M,9.2,12.5,turns=1.5,n=72);PROPS.append((M,OBJ[k0:]));wheel(Tr(0,y-1.4,HZ1)@Rx(90),2.1,'oakm',.11,10,30)
    for s in(-1,1):k0=len(OBJ);M=Tr(s*8.8,18.,13.2);screw(M,2.7,2.9,n=36);PROPS.append((M,OBJ[k0:]));r=hr(18.);[tube([(s*r*cos(a),18+d,HZ1+r*sin(a)),(s*8.8,18,z)],.08,'walnut',6) for a,d,z in((-.75,1.6,12.5),(-.75,-1.6,12.5),(-1.15,0,12.5),(-.25,0,16.3))]
if FORM=='cork':ribbon(27.5,9.,2.9,1.25,1);ribbon(-44.,-73.,3.6,1.6,-1)
# the covered cart as a camera obscura (his notes on the dark chamber, about 1508-09): the lookout on top throws the real war below onto the round table
part('cart');im_=bpy.data.images.load(os.path.join(HERE,'..','airship_italy.jpg'));m_=bpy.data.materials.new('thrown');m_.use_nodes=True;MATS['thrown']=m_;b_=m_.node_tree.nodes['Principled BSDF'];t_=m_.node_tree.nodes.new('ShaderNodeTexImage');t_.image=im_;m_.node_tree.links.new(t_.outputs[0],b_.inputs['Emission Color']);b_.inputs['Emission Strength'].default_value=1.5;b_.inputs['Base Color'].default_value=(.02,.02,.02,1)
o_=new('thrown',[(CT.x+.72*cos(a),CT.y+.72*sin(a),.790) for a in np.linspace(0,2*pi,49)[:-1]],[tuple(range(48))]);u_=o_.data.uv_layers.new(name='UVMap');[setattr(u_.data[l.index],'uv',(.44+.30*(o_.data.vertices[l.vertex_index].co.x-CT.x)/.72,.52+.375*(o_.data.vertices[l.vertex_index].co.y-CT.y)/.72)) for l in o_.data.loops];o_.data.materials.append(m_);put(ring3(.75,.022,'gilt',0,41),Tr(CT.x,CT.y,.785))
L_(Tr(CT.x,CT.y,2.30),[(0,0),(.12,.02),(.15,.10),(.15,.42),(.10,.46)],'gilt',20);light((CT.x,CT.y,1.02),9,(.75,.88,1.),.5)
