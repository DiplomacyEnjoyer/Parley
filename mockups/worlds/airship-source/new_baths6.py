# Twelve quick stabs at a creepy room, each an ordinary place of an ocean liner with one thing wrong (for the verdict of 2 Jan 2027, 19:58 UTC). One rough picture each. Run by new_rooms.py after new_baths5.py.
# Views: k1 theatre . k2 gentlemen's . k3 trophies . k4 barber . k5 chapel . k6 tubs . k7 dinner . k8 nursery . k9 ballroom . k10 cellar . k11 cold store . k12 deck chairs
for n_,c_,r_ in(('velv',(.30,.012,.018),.8),('velv2',(.16,.008,.012),.85),('cloth6',(.86,.84,.78),.8),('nurs',(.62,.70,.66),.8),('nurs2',(.86,.80,.66),.7),('frost',(.62,.72,.78),.55),('beef',(.34,.045,.035),.45),('fat',(.75,.62,.50),.5),('plaid',(.10,.16,.11),.95),('plaid2',(.26,.05,.05),.95),('foam',(.95,.95,.93),.6),('cream6',(.70,.62,.47),.6),('black6',(.022,.022,.026),.6),('ivory6',(.78,.74,.64),.4)):mat(n_,c_,r_)
mat('green6',(.055,.16,.13),.18);mat('dkgreen6',(.05,.075,.07),.25);mat('rose6',(.42,.20,.16),.35)
emis('sky6',(.30,.52,.90),.9);emis('stain1',(.10,.22,.75),1.6);emis('stain2',(.75,.10,.06),1.6);emis('stain3',(.85,.50,.08),1.6);emis('cold6',(.75,.88,1.),8);emis('fire6',(1,.25,.04),4)
from mathutils.bvhtree import BVHTree as _B6
def room6(a,l,H,w,ceil='dark5',fl='dark5',dado=None,y0=-.06):
    [B_(I4,min(s*a,s*(a+.06)),max(s*a,s*(a+.06)),y0,l,0,H,w,bev=0) for s in(-1,1)];B_(I4,-a,a,l,l+.06,0,H,w,bev=0);B_(I4,-a,a,y0-.06,y0,0,H,w,bev=0);B_(I4,-a-.1,a+.1,y0-.1,l+.1,H,H+.06,ceil,bev=0);B_(I4,-a,a,y0,l,-.06,0,fl,bev=0)
    if dado:[B_(I4,min(s*a,s*(a-.03)),max(s*a,s*(a-.03)),y0,l,0,1.05,dado,bev=0) for s in(-1,1)];B_(I4,-a,a,l-.03,l,0,1.05,dado,bev=0);[tube([(s*(a-.03),y0,1.06),(s*(a-.03),l-.03,1.06)],.022,'gilt',6) for s in(-1,1)];tube([(-a,l-.03,1.06),(a,l-.03,1.06)],.022,'gilt',6)
def face6(M,look,lim=1.3,s=1.,m='men'):return part4('bench','head',aim4(M,look,lim),m,s)
def sit6(k,M,look,jacket=(.022,.022,.026),lim=1.3,shirt=True,skin=False):  # seated in evening dress: the old men's own bodies, dyed, with a shirt front and a bow tie
    o=part4(k,'body',M,'men');me=o.data;n=len(me.vertices);c=np.ones((n,4),np.float32);co=np.array([v.co for v in me.vertices]);c[:,:3]=jacket
    hd=(abs(co[:,0])<.24)&(co[:,1]>.30)&(co[:,2]>.55)&(co[:,2]<.72) if k=='bench' else np.zeros(n,bool);c[hd,:3]=(.72,.45,.33);me.color_attributes['c'].data.foreach_set('color',c.ravel());nz=MEN[k]['neck']
    if shirt:
        t_=_B6.FromPolygons([v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);V=[];F=[];Z=np.linspace(nz[2]-.05,nz[2]-.36,8)
        for j,z in enumerate(Z):
            w=.085*(1-j/7.)+.006
            for x in(-w,-w/2,0,w/2,w):h=t_.ray_cast(Vector((x,1,z)),Vector((0,-1,0)))[0];V.append(M@Vector((x,(h.y if h else .12)+.010,z)))
        for j in range(7):F+=[(j*5+i,j*5+i+1,j*5+i+6,j*5+i+5) for i in range(4)]
        reg(new('pl',V,F),'foam')
        for s in(-1,1):put(reg(new('bow',[(0,.0,.0),(s*.075,.01,.04),(s*.075,.01,-.04)],[(0,1,2)]),'bk',smooth=False),M@Tr(0,.15,nz[2]-.055))
    face6(M@Tr(*nz),look,lim);return o
def chair6(M,m='velv',h=1.05):B_(M,-.27,.27,-.24,.27,.36,.47,m,bev=.03);B_(M,-.27,.27,-.33,-.22,.40,h,m,bev=.03);[put(tube([(x,y,0),(x,y,.38)],.02,'mahog2',6),M) for x in(-.23,.23) for y in(-.25,.22)]
def candle6(x,y,z,e=1.2,h=.22):L_(Tr(x,y,z),[(.05,0),(.05,.01),(.012,.03),(.012,.06),(.02,.07),(0,.07)],'brass2',14);L_(Tr(x,y,z+.07),[(.012,0),(.012,h),(0,h)],'ivory6',10);L_(Tr(x,y,z+.08+h),[(0,0),(.011,.015),(0,.05)],'flame',8);e and glow((x,y,z+h+.2),e,AMB,.03)
ST=lambda x,y,to,look,j=(.022,.022,.026),**k:suited(x,y,to,look,j,**k)
# 1. the theatre: one comes in on the stage, and the house is full
def k1():
    a,l=3.7,7.4;room6(a,l,4.6,'velv2');eye=(0,.3,1.66)
    for r in range(5):
        z=.02+.34*r;y=2.55+.95*r;B_(I4,-a,a,y-.45,y+.55,0,z,'velv2',bev=0)
        for i in range(7):x=(i-3)*.94+(.0 if r%2 else .0);M=Tr(x,y,z)@Rz(180);chair6(M,'velv',1.0);sit6(('bench','suit')[(i*3+r)%2],M@Tr(0,.0,.0),eye)
    B_(I4,-a,a,-.06,1.35,0,.02,'mahog2',bev=0)
    for x in np.linspace(-3.2,3.2,9):L_(Tr(x,1.30,.02),[(.09,0),(.09,.10),(.03,.14),(0,.14)],'brass2',16);glow((x,1.5,.25),8,(1,.72,.42),.05)
    for s in(-1,1):hung(Tr(s*3.2,1.42,0)@Rz(0),1.1,.02,4.6,'velv',.09,4);[glow((s*3.0,y,3.9),16,(1,.66,.40),.15) for y in(2.6,4.6,6.6)]
    return ((0,.25,1.72),(0,5.0,1.45),88,1.2)
# 2. the gentlemen's: a row of backs, and every head is turned round
def k2():
    a,l=3.3,4.3;room6(a,l,3.0,'green6','cream6','mblack2');eye=(0,.4,1.66)
    for i in range(6):
        x=(i-2.5)*1.02;B_(I4,x-.47,x-.41,l-.62,l,.25,1.65,'mwhite' if 'mwhite' in MATS else 'foam',bev=.01) if i else None
        L_(Tr(x,l-.16,.55)@Matrix.Diagonal((1,.8,1,1)),[(.0,0),(.16,.03),(.21,.20),(.20,.62),(.16,.72),(0,.74)],'enamw',28);tube([(x,l-.05,1.3),(x,l-.05,2.15)],.018,'brass2',7);L_(Tr(x,l-.07,1.95),[(0,0),(.05,.03),(.05,.10),(0,.13)],'brass2',16);ST(x,l-.78,(x,l+3),eye,pad=False,lim=2.75)
    tube([(-a,l-.05,2.15),(a,l-.05,2.15)],.028,'brass2',8);[L_(Tr(x,2.2,2.55),[(0,-.02),(.10,0),(.13,.08),(.06,.17),(0,.18)],'bulb5',20) for x in(-1.6,1.6)];[glow((x,2.0,2.45),46,(1,.88,.70),.3) for x in(-1.6,1.6)]
    return ((.25,.35,1.64),(-.05,4.0,1.25),88,1.1)
# 3. the trophy room
def k3():
    a,l=3.3,4.9;room6(a,l,3.5,'mahog','dark5','dark5');eye=(.1,.5,1.66)
    for z in(1.55,2.45):
        for i in range(5):
            x=(i-2)*1.22
            if i==2 and z<2:continue
            X=Tr(x,l-.02,z)@Rz(180);reg(new('sh',[X@Vector((p*.27,.03,q*.34)) for p,q in((-.8,1),(0,1.12),(.8,1),(1,.55),(.85,-.25),(0,-1),(-.85,-.25),(-1,.55))],[tuple(range(8))[::-1]]),'mahog2',smooth=False);tube([tuple(X@Vector((p*.27,.03,q*.34))) for p,q in((-.8,1),(0,1.12),(.8,1),(1,.55),(.85,-.25),(0,-1),(-.85,-.25),(-1,.55),(-.8,1))],.016,'gilt',6)
            B_(X,-.10,.10,.03,.045,-.50,-.43,'brass2',bev=0)
            if i==2:continue   # one is still empty, with its name plate on
            L_(X@Tr(0,.03,-.07)@Rx(-62),[(.12,0),(.10,.06),(.085,.16),(0,.17)],'skin6',20);face6(X@Tr(0,.24,-.06),eye,1.2,1.5)
    B_(I4,-.75,.75,l-.35,l,0,1.35,'mblack2',bev=.02);B_(I4,-.48,.48,l-.37,l-.30,.05,.85,'black6',bev=0);B_(I4,-.9,.9,l-.45,l,1.35,1.43,'mahog2',bev=.01);B_(I4,-.36,.36,l-.38,l-.36,.10,.34,'fire6',bev=0);glow((0,l-.75,.35),22,(1,.38,.10),.2)
    for s in(-1,1):armch(Tr(s*1.5,l-1.15,0)@Rz(180+s*35),'leathb');glow((s*2.0,2.7,3.1),44,(1,.74,.46),.12);glow((s*1.0,3.3,2.9),10,(1,.78,.5),.1)
    return ((.1,.35,1.66),(0,4.6,1.72),84,1.2)
# 4. the barber's: four chairs, one is free
def k4():
    a,l=3.4,4.6;room6(a,l,3.0,'ivory6','cream6','mgrey');eye=(.1,.5,1.66);B_(I4,-a+.2,a-.2,l-.04,l-.02,1.15,2.5,'mirr',bev=0);tube([(-a+.2,l-.05,1.15),(a-.2,l-.05,1.15),(a-.2,l-.05,2.5),(-a+.2,l-.05,2.5),(-a+.2,l-.05,1.15)],.03,'gilt',6);B_(I4,-a+.2,a-.2,l-.35,l,.95,1.0,'mblack2',bev=0)
    for i,x in enumerate((-2.35,-.8,.8,2.35)):
        M=Tr(x,3.05,0)@Rz(180+x*9);L_(M,[(.28,0),(.28,.04),(.07,.08),(.07,.40),(.2,.46),(0,.46)],'brass2',28);B_(M,-.30,.30,-.25,.32,.46,.60,'velv',bev=.04);B_(M@Tr(0,-.24,.55)@Rx(12),-.28,.28,-.07,.05,0,.72,'velv',bev=.04);B_(M@Tr(0,-.40,1.28)@Rx(12),-.13,.13,-.05,.05,0,.18,'velv',bev=.04);[B_(M,min(s*.28,s*.37),max(s*.28,s*.37),-.22,.28,.78,.84,'mahog2',bev=.02) for s in(-1,1) if i==2];B_(M,-.2,.2,.38,.62,.14,.18,'brass2',bev=.01)
        if i==2:continue
        L_(M@Tr(0,.02,0)@Matrix.Diagonal((1,.95,1,1)),[(.52,.34),(.50,.55),(.44,.85),(.31,1.14),(.14,1.25),(.10,1.28),(0,1.28)],'cloth6',40);X=aim4(M@Tr(0,.02,1.27),eye,1.3);part4('bench','head',X,'men')
        g=np.random.default_rng(i)
        for q in range(26):t=g.uniform(-1.25,1.25);ball(X,(.135*sin(t),.07+.115*cos(t),.035+g.uniform(0,.055)-.0*abs(t)),.030,'foam',8)
    ST(1.55,3.75,(.2,0),eye,(.82,.81,.77));B_(Tr(1.18,3.42,1.13)@Rz(20),-.10,.10,-.004,.004,0,.035,'bar_',bev=0)
    [glow((x,2.0,2.7),40,(1,.90,.74),.2) for x in(-1.8,1.8)]
    return ((.35,.30,1.64),(.0,3.4,1.12),88,.9)
# 5. the chapel: they sit as one should, only their heads are the wrong way round
def k5():
    a,l=3.0,8.0;room6(a,l,4.2,'cream6','mahog','dark5');eye=(0,.2,1.66)
    for r in range(4):
        y=2.1+1.15*r
        for s in(-1,1):
            B_(I4,min(s*.62,s*2.75),max(s*.62,s*2.75),y-.24,y+.22,.40,.46,'mahog2',bev=.01);B_(I4,min(s*.62,s*2.75),max(s*.62,s*2.75),y-.33,y-.27,0,.92,'mahog2',bev=.01)
            for i in range(3):sit6('bench',Tr(s*(1.0+.68*i),y,0),eye,lim=3.0,shirt=False)
    for s in(-1,1):
        for y in(1.9,3.7,5.5):
            for k in range(5):B_(I4,min(s*(a-.01),s*(a-.03)),max(s*(a-.01),s*(a-.03)),y-.32,y+.32,1.5+.38*k,1.5+.38*k+.36,'stain%d'%(1+(k+int(y))%3),bev=0)
            glow((s*(a-.4),y,2.5),7,(.6,.62,1.),.3)
    B_(I4,-1.1,1.1,l-1.2,l-.6,0,1.0,'cloth6',bev=.01);bigmap(Tr(0,l-.08,1.35),2.5);[candle6(x,l-.9,1.0,5,.34) for x in(-.9,-.6,.6,.9)];glow((0,l-1.5,3.4),26,(1,.78,.5),.2);glow((0,2.0,3.8),20,(1,.80,.56),.3)
    return ((0,.15,1.78),(0,5.4,1.35),78,1.1)
# 6. the tubs: seven copper baths in the dark, one of them free
def k6():
    R=3.3;cy=1.2;a,l=3.9,5.6;room6(a,l,3.1,'green6','dark5','dkgreen6');eye=(0,.5,1.66)
    for i in range(7):
        t=rad(4+172*i/6.);x,y=2.35*cos(t),1.45+2.25*sin(t);M=Tr(x,y,0)@Rz(math.degrees(t)+90);S_9=Matrix.Diagonal((.80,1.28,1,1));L_(M@S_9,[(.30,.10),(.40,.16),(.48,.40),(.52,.66),(.56,.70),(.55,.73),(.50,.71),(.46,.40),(.3,.2)],'copper',44);L_(M@S_9,[(0,.575),(.49,.58)],'poolc',44);[L_(M@Tr(u*.24,v*.40,0),[(.04,0),(.05,.05),(.03,.12)],'brass2',10) for u in(-1,1) for v in(-1,1)]
        if i!=4:part4('bath','body',M@Tr(0,-.22,.52));part4('bench','head',aim4(M@Tr(0,-.19,.94),eye))
    L_(Tr(0,2.5,2.45),[(.30,0),(.10,.17),(.03,.22),(0,.22)],'soot',28);tube([(0,2.5,2.66),(0,2.5,3.1)],.01,'soot',5);L_(Tr(0,2.5,2.42),[(0,-.02),(.06,0),(.06,.06),(0,.1)],'flame',14);[glow((x,.6,2.7),9,(1,.72,.42),.2) for x in(-1.5,1.5)];glow((0,2.5,2.34),90,(1,.72,.40),.07);steam(-a,a,.05,l,.02,2.6,.06)
    return ((.15,.25,1.72),(-.05,3.9,.85),98,1.1)
# 7. dinner for twelve, and your place is laid
def k7():
    a,l=2.7,7.8;room6(a,l,3.2,'velv2','dark5','dark5','mahog');eye=(0,.6,1.66);B_(I4,-.62,.62,1.5,7.0,.70,.75,'cloth6',bev=0);[B_(I4,min(s*.60,s*.63),max(s*.60,s*.63),1.48,7.0,.40,.75,'cloth6',bev=0) for s in(-1,1)];B_(I4,-.62,.62,1.47,1.5,.40,.75,'cloth6',bev=0)
    P_=[(s*.40,2.1+.92*i) for s in(-1,1) for i in range(6)]
    for x,y in P_+[(0,1.78)]:L_(Tr(x,y,.752),[(.0,.008),(.09,.008),(.13,.02),(.132,.017),(.09,0)],'enamw',30)
    for s in(-1,1):
        for i in range(6):M=Tr(s*1.02,2.1+.92*i,0)@Rz(90*s);chair6(M,'velv',1.1);sit6('bench',M,eye,lim=1.5)
    for y in(2.5,4.0,5.5):[candle6(x,y,.75,3.5,.28) for x in(-.09,.09)]
    [glow((0,y,2.9),14,(1,.75,.48),.3) for y in(.8,3.2,5.6)];bigmap(Tr(0,l-.05,1.45),1.5)
    return ((0,.35,1.62),(0,4.6,1.0),80,1.1)
# 8. the nursery
def k8():
    a,l=3.2,4.7;room6(a,l,2.9,'nurs','nurs2','mahog2','nurs2');eye=(.1,.5,1.66)
    for i,(x,y) in enumerate(((-2.15,2.95),(-.75,3.75),(.75,3.75),(2.15,2.95))):
        M=Tr(x,y,0)@Rz(180+x*13);B_(M,-.52,.52,-.36,.36,.34,.46,'cloth6',bev=.03)
        for z in(.30,1.0):put(tube([(-.56,-.40,z),(.56,-.40,z),(.56,.40,z),(-.56,.40,z),(-.56,-.40,z)],.024,'enamw',7),M)
        for u in np.linspace(-.56,.56,12):[put(tube([(u,v,.30),(u,v,1.0)],.010,'enamw',5),M) for v in(-.40,.40)]
        for v in np.linspace(-.40,.40,8):[put(tube([(u,v,.30),(u,v,1.0)],.010,'enamw',5),M) for u in(-.56,.56)]
        [put(tube([(u,v,0),(u,v,1.10)],.026,'enamw',7),M) for u in(-.56,.56) for v in(-.40,.40)]
        o=part4('bath','body',M@Tr(0,-.05,.62),'men');c=np.ones((len(o.data.vertices),4),np.float32);c[:,:3]=(.80,.79,.74);o.data.color_attributes['c'].data.foreach_set('color',c.ravel());face6(M@Tr(0,-.02,1.04),eye);tube([(x,y,2.9),(x,y,2.2)],.005,'soot',4)
        for k in range(4):q=pi/2*k+.5;p=(x+.28*cos(q),y+.28*sin(q),1.98);tube([(x,y,2.2),(p[0],p[1],2.12),p],.005,'brass2',4);L_(Tr(*p)@Ry(90)@Matrix.Scale(.9,4),[(0,-.11),(.035,-.05),(.04,.0),(.03,.06),(0,.11)],('velv','cream6')[k%2],12)
    for x,y,m in((-.9,1.7,'velv'),(-.72,1.75,'nurs'),(-.82,1.72,'gilt')):B_(Tr(x,y,0 if m!='gilt' else .16)@Rz(x*90),-.08,.08,-.08,.08,0,.16,m,bev=.01)
    ball(I4,(.95,1.75,.16),.16,'velv',20);[glow((x,1.8,2.6),20,(1,.86,.66),.2) for x in(-1.6,1.6)]
    return ((.1,.15,1.62),(0,3.3,1.02),86,1.1)
# 9. the ballroom: they dance with each other, without music, and look over each other's shoulder
def k9():
    a,l=4.2,8.0;room6(a,l,4.0,'cream6','cream6','mahog2','mahog');eye=(0,.3,1.66)
    for x,y,t in((-1.75,2.9,35),(1.6,3.0,-50),(.25,4.9,20),(-2.4,5.6,10),(2.5,5.5,120)):
        d=Vector((cos(rad(t)),sin(rad(t)),0))*.27;ST(x-d.x,y-d.y,(x+d.x,y+d.y),eye,lim=2.0);ST(x+d.x,y+d.y,(x-d.x,y-d.y),eye,lim=2.0)
    for s in(-1,1):
        for y in(1.4,3.4,5.4,7.4):L_(Tr(s*(a-.25),y,0),[(.20,0),(.20,.12),(.14,.16),(.13,3.6),(.20,3.75),(.22,4.0)],'enamw',24)
        for y in(2.4,4.4,6.4):B_(I4,min(s*(a-.02),s*a),max(s*(a-.02),s*a),y-.6,y+.6,1.2,3.3,'mirr',bev=0)
    L_(Tr(0,4.4,2.95),[(.0,0),(.10,.05),(.5,.25),(.55,.3),(.1,.55),(.02,1.05)],'gilt',30)
    for k in range(12):t=2*pi*k/12;L_(Tr(.55*cos(t),4.4+.55*sin(t),3.27),[(0,0),(.022,.02),(0,.1)],'flame',8)
    glow((0,4.4,3.0),120,(1,.80,.54),.5);glow((0,1.0,3.2),45,(1,.82,.6),.4)
    return ((0,.15,1.72),(0,4.6,1.62),90,1.1)
# 10. the wine cellar: nobody but him
def k10():
    a,l=1.75,10.5;room6(a,l,2.5,'dark5','dark5','dark5');eye=(0,.4,1.66)
    for s in(-1,1):
        for i in range(8):
            for z in(.42,1.22):y=.9+1.0*i;X=Tr(s*(a-.62),y,z)@Ry(90*s);L_(X,[(0,0),(.30,0),(.34,.06),(.39,.35),(.34,.62)],'mahog2',26);[L_(X,[(r+.006,q),(r+.006,q+.04)],'soot',26) for r,q in((.315,.03),(.36,.16))]
        B_(I4,min(s*(a-.7),s*a),max(s*(a-.7),s*a),.3,8.6,.0,.05,'mahog',bev=0)
    for y in np.linspace(.6,9.6,7):tube([(a*cos(t),y,1.55+.93*sin(t)) for t in np.linspace(0,pi,17)],.06,'mahog',8)
    M=Tr(0,9.1,0)@Rz(180);chair6(M,'mahog2',1.0);sit6('bench',M,eye);tube([(0,8.6,2.5),(0,8.6,2.28)],.008,'soot',4);L_(Tr(0,8.6,2.18),[(0,0),(.035,.02),(.03,.07),(0,.10)],'flame',12);glow((0,8.6,2.1),44,(1,.76,.46),.04);glow((0,.5,2.2),2.5,(1,.7,.4),.1);glow((0,4.2,2.2),2.5,(1,.7,.4),.1)
    return ((0,.15,1.60),(0,8,1.20),58,1.5)
# 11. the cold store
def k11():
    a,l=3.0,6.6;room6(a,l,3.0,'frost','frost','frost');eye=(0,.3,1.66)
    for x in(-2.0,0,2.0):tube([(x,.1,2.75),(x,l-.1,2.75)],.03,'bar_',8)
    g=np.random.default_rng(4)
    for x in(-2.0,0,2.0):
        for i in range(5):
            y=2.0+.95*i+(.45 if x==0 else 0)
            if x==0 and i==4:continue
            if (i+int(x/2))%2==0:ST(x,y,(0,-1),eye,(.035,.04,.05))
            else:
                M=Tr(x,y,.62)@Rz(g.uniform(0,360))@Matrix.Diagonal((1,.55,1,1));L_(M,[(0,0),(.12,.03),(.22,.20),(.27,.50),(.24,.85),(.17,1.15),(.20,1.45),(.13,1.70),(.05,1.90),(0,1.92)],'beef',22);[put(tube([(.255*cos(t)*k,.255*sin(t)*k,.25+.16*j) for t in np.linspace(-.9,.9,9)],.016,'fat',5),M) for j,k in enumerate((.86,.97,1.0,.98,.93,.85))];tube([(x,y,2.50),(x,y,2.75)],.012,'bar_',6)
    for y in(1.5,4.0):L_(Tr(0,y,2.88),[(0,0),(.10,.02),(.10,.08),(0,.1)],'cold6',16);glow((0,y,2.7),22,(.72,.86,1.),.1)
    steam(-a,a,.05,l,.02,1.0,.10);return ((.95,.25,1.68),(-.25,4.5,1.25),84,1.1)
# 12. deck chairs: the covered promenade
def k12():
    a,l=1.75,11.0;room6(a,l,2.7,'cream6','cream6','mahog2');eye=(.5,.3,1.66)
    for i in range(9):y=1.0+1.12*i;B_(I4,a-.03,a-.01,y-.48,y+.48,.95,2.25,'sky6',bev=0);tube([(a-.04,y-.48,.95),(a-.04,y+.48,.95),(a-.04,y+.48,2.25),(a-.04,y-.48,2.25),(a-.04,y-.48,.95)],.025,'gilt',6);i%2==0 and glow((a-.4,y,1.7),4,(.85,.93,1.),.4)
    for i in range(8):
        y=1.75+1.08*i;M=Tr(-a+.50,y,0)@Rz(-90);S_=[(-.34,1.05),(.12,.42),(.75,.46),(1.25,.30)]
        for s in(-1,1):put(tube([(s*.29,*p) for p in S_],.02,'mahog2',6),M);put(tube([(s*.29,.12,.42),(s*.29,-.25,0)],.02,'mahog2',6),M);put(tube([(s*.29,.6,.45),(s*.29,.85,0)],.02,'mahog2',6),M)
        C9=[(0,*q) for q in spl([p for p in((-.30,1.06),(-.10,.84),(.14,.58),(.45,.62),(.80,.60),(1.18,.42),(1.24,.30))],5)];V=[]
        for j,p in enumerate(C9):
            u=j/(len(C9)-1)
            for k in range(13):v=-1+k/6.;w=.30+.02*sin(u*9);b_=.16*(1-.5*u);V.append(M@Vector((w*v,p[1]+(.05*(1-v*v)),p[2]+b_*(1-abs(v)**2.4)-.10*abs(v)**3)))
        o=reg(new('bl',V,[(j*13+k,(j+1)*13+k,(j+1)*13+k+1,j*13+k+1) for j in range(len(C9)-1) for k in range(12)]),('plaid','plaid2')[i%2]);B_(M@Tr(0,-.36,1.12)@Rx(-35),-.22,.22,-.05,.05,-.02,.34,'cloth6',bev=.04);face6(M@Tr(0,-.13,1.13),eye,1.6,1.05,'men')
    return ((.55,.10,1.62),(-.75,4.2,1.02),82,1.9)
mat('skin6',(.74,.46,.34),.55)
def suited(x,y,to,look,jacket=(.03,.03,.035),z=0,hs=1.22,pad=False,lim=1.1,_s=suited):
    global aim4;k_=aim4
    try:aim4=lambda X,l,q=None:k_(X,l,lim);return _s(x,y,to,look,jacket,z,hs,pad)
    finally:aim4=k_
for i9 in range(1,13):
    if WANT('k%d'%i9):
        with place('k%d'%i9,Tr(0,-4.2,2.2)@Rz(90)) as P_:P_.cam('k%d'%i9,*globals()['k%d'%i9]())
