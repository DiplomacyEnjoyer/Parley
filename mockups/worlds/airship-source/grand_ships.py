# The four ships of grand.py. Each builds one rough model and names its three places: main, bath, outside.
S1=lambda a,b,n:[a+(b-a)*i/(n-1) for i in range(n)]
def half_(r,z,y,n=25,c=0,a0=0,a1=pi):return [Vector((c+r*cos(t),y,z+r*sin(t))) for t in np.linspace(a0,a1,n)]
# ================================================================ 1: a glasshouse as long as a railway station
def nave():
    global SUN
    W,Y0,H0,GZ=9.,-50.,4.6,4.4;B0=-7.0  # half width, aft end, where the vault springs, gallery height; the apse is a half circle round (0,0)
    slot=lambda x,y:abs(x)<1.5 and -44<y<B0-.5
    chequer(-W,W,Y0,0,.75,'tilew','tileg',lambda x,y:not slot(x,y));chequer(-W,W,0,W,.75,'tilew','tileg',lambda x,y:x*x+y*y<(W-.1)**2)
    slab([(W*cos(t),W*sin(t)) for t in np.linspace(0,pi,33)]+[(-W,Y0),(-1.5,Y0),(-1.5,-44),(-1.5,-7.5),(1.5,-7.5),(1.5,-44),(1.5,Y0),(W,Y0)],-.40,-.02,'ironw',0)
    slab(ring_o(3.9),.004,.02,'tileb',0);slab(ring_o(3.6),.006,.026,'tilew',0);table_()
    for y in np.arange(0,Y0-.1,-4.):
        A=[Vector((W,y,0))]+half_(W,H0,y,21)+[Vector((-W,y,0))];D=[Vector((W-.42,y,0))]+half_(W-.42,H0,y,21)+[Vector((-W+.42,y,0))];girder(A,D,.055)
    for t in S1(0,pi,17):  # along the vault
        x,z=W*cos(t),H0+W*sin(t);tube([(x,0,z),(x,Y0,z)],.035 if 0<t<pi else .07,'ironw',5)
    for z in(.0,1.05,2.8):[tube([(s*W,0,z),(s*W,Y0,z)],.035,'ironw',5) for s in(-1,1)]
    for y in np.arange(-2.,Y0,-4.):tube([Vector((W,y,0))]+half_(W,H0,y,21)+[Vector((-W,y,0))],.03,'ironw',4)
    for a in np.linspace(0,pi,13):  # the apse
        tube([(W*cos(a),W*sin(a),z) for z in(0,H0)]+[(W*cos(e)*cos(a),W*cos(e)*sin(a),H0+W*sin(e)) for e in np.linspace(.12,pi/2,11)],.06,'ironw',6)
    for r,z in [(W,z) for z in(0,1.05,2.8,H0)]+[(W*cos(e),H0+W*sin(e)) for e in(.35,.7,1.05,1.3)]:tube([(r*cos(a),r*sin(a),z) for a in np.linspace(0,pi,33)],.05 if z==H0 else .035,'ironw',5)
    for s in(-1,1):  # galleries on thin columns, with green hanging over
        x0,x1=sorted((s*6.1,s*(W-.45)));B_(I4,x0,x1,Y0,-6,GZ-.16,GZ,'ironw',bev=0);balus([(s*6.1,Y0),(s*6.1,-6),(s*(W-.45),-6)],GZ)
        for y in np.arange(-6.3,Y0,-4.):
            column(s*6.2,y,0,GZ-.16);tube([(s*6.2,y,GZ-.9),(s*6.2,y+.9,GZ-.2)],.03,'ironw',4);tube([(s*6.2,y,GZ-.9),(s*6.2,y-.9,GZ-.2)],.03,'ironw',4)
            globe(s*6.2,y-2,3.3,.15,top=GZ-.15)
        for i,y in enumerate(np.arange(-8,Y0,-4.)):fern(s*6.3,y,GZ+.05,i+3 if s>0 else i,.8)
        for i in range(17):B_(I4,min(s*4.4,s*6.0),max(s*4.4,s*6.0),-6.3-.32*(17-i),-6.3-.32*(16-i),GZ*(i+1)/17-.10 if 0 else GZ*(17-i)/17-.08,GZ*(17-i)/17,'smoked',bev=0) if 0 else None
        balus([(s*1.6,-43.9),(s*1.6,B0-.6)],0)
        for i,y in enumerate((-9.5,-17,-25,-41)):garden(s*4.3,y,0,i+(5 if s>0 else 0),1.45)
        for y in(-13.2,-21,-29,-37):sofa(At(s*5.2,y,0,s*90),2.4,'rust' if int(-y)%2 else 'sea')
        garden(s*7.0,2.4,0,3 if s>0 else 8,1.1);garden(s*6.9,-3.3,0,2 if s>0 else 6,1.2)
    balus([(-1.6,B0-.6),(1.6,B0-.6)],0);balus([(-1.6,-43.9),(1.6,-43.9)],0)
    for y in(-16.,-30.):B_(I4,-1.6,1.6,y-.9,y+.9,-.05,.03,'smoked',bev=0);[balus([(-1.6,y+d),(1.6,y+d)],0) for d in(-.9,.9)]
    slab(ring_o(2.6),0,.55,'stone',.05,1,hole=[(p[0]*.86,p[1]*.86) for p in ring_o(2.6)]) if 0 else None
    for i,(y,s) in enumerate(((-.6,-1),(-.6,1),(-14,0),(-28,0),(-42,0))):  # great lamps
        tube([(0,y if s==0 else 1.5,H0+W-.4),(s*2.0,y if s==0 else 0,5.2)],.015,'brass',4);globe(s*2.0,y if s==0 else 0,5.0,.24)
    crowd((-2.7,1.2,0,'p5'),(2.9,.2,0,'p1'),(.6,-2.9,0,'p3'),(3.6,5.6,0,'p2'),(4.4,5.2,0,'p4'),(-2.6,-26.8,0,'p7'),(-2.5,-27.9,0,'p6'),(6.8,-12,GZ,'p2'),(-6.9,-24,GZ,'p5'))
    # the bath: its own glass pavilion on the starboard side
    bx,by=34.,-26.;M=Tr(bx,by,0);RX,RY=8.6,13.;ov=lambda a,b,z=None,n=64:[(bx+a*cos(t),by+b*sin(t)) for t in np.linspace(0,2*pi,n+1)[:-1]]
    pool=lambda x,y:((x-bx)/5.1)**2+((y-by-1.4)/8.6)**2<1
    chequer(bx-RX,bx+RX,by-RY,by+RY,.62,'tilew','tilet',lambda x,y:((x-bx)/(RX-.1))**2+((y-by)/(RY-.1))**2<1 and not pool(x,y),turn=0)
    po=lambda k:[(bx+5.1*k*cos(t),by+1.4+8.6*k*sin(t)) for t in np.linspace(0,2*pi,73)[:-1]]
    slab(po(1.06),-.02,.16,'tilew',.03,1,hole=po(.97));slab(po(1.0),-1.4,-.0,'tilet',0,hole=po(.985));slab(po(.985),-.20,-.12,'pool',0);slab(ov(RX,RY),-1.5,-1.4,'ironw',0);slab(ov(RX,RY),-1.5,0,'tilet',0,hole=ov(RX*.985,RY*.985))
    for i in range(24):
        a=2*pi*i/24;tube([(bx+RX*cos(a)*q,by+RY*sin(a)*q,z) for q,z in [(1,0),(1,2.6)]+[(cos(e),2.6+6.4*sin(e)) for e in np.linspace(.12,1.38,10)]],.055,'ironw',5)
    for q,z in [(1,.9),(1,2.6)]+[(cos(e),2.6+6.4*sin(e)) for e in(.4,.75,1.05,1.38)]:tube([(bx+RX*q*cos(a),by+RY*q*sin(a),z) for a in np.linspace(0,2*pi,49)],.05,'ironw',5)
    L_(Tr(bx,by,8.9),[(1.65,0),(1.65,1.0),(1.9,1.05),(1.0,2.2),(0,2.6)],'ironw',20) if 0 else None
    for i,a in enumerate((20,52,128,160,200,308,340)):garden(bx+(RX-1.25)*cos(rad(a)),by+(RY-1.3)*sin(rad(a)),0,i,1.35,'tileg')
    L_(Tr(bx,by-8.9,0),[(0,0),(1.5,0),(1.5,.5),(1.7,.6),(1.7,.75),(1.4,.75),(1.35,.6),(0,.6)],'tilew',28);L_(Tr(bx,by-8.9,.6),[(.18,0),(.12,1.1),(.75,1.4),(.8,1.5),(.1,1.4),(.08,2.2),(.4,2.4),(0,2.4)],'gilt',18)
    for s in(-1,1):
        o=[(bx+s*q*cos(rad(t)),by+1.4+p*sin(rad(t))) for q,p,r in((6.7,10.6,0),) for t in np.linspace(-26,26,13)];i_=[(bx+s*6.1*cos(rad(t)),by+1.4+9.9*sin(rad(t))) for t in np.linspace(26,-26,13)];pts=o+i_;slab(pts if s>0 else pts[::-1],0,.45,'tilew',.04,1)
    [cabin(bx+(RX-1.35)*cos(rad(a)),by+(RY-1.6)*sin(rad(a)),0,a,i) for i,a in enumerate((68,81,99,112,36,144))]
    [column(bx+5.9*cos(rad(a)),by+1.4+9.4*sin(rad(a)),0,3.9,'ironw',.07) for a in range(15,360,30) if a not in(225,255)];tube([(bx+5.9*cos(t),by+1.4+9.4*sin(t),3.95) for t in np.linspace(0,2*pi,49)],.06,'gilt',6);[globe(bx+5.9*cos(rad(a)),by+1.4+9.4*sin(rad(a)),4.2,.13) for a in range(15,360,30)]
    e=Vector((bx-6.4,by-7.4,1.7));man('bench',At(bx+6.3,by+3.2,.0,90),e,3);man('suit',At(bx+6.35,by+1.9,.0,90),e,-4);man('bath',At(bx+1.6,by+4.6,-.30,170),e);man('bath',At(bx-1.2,by+6.4,-.30,190),e,5);man('duck',At(bx+.2,by+3.,-.12,150));man('suit',At(bx-6.4,by+4.4,0,-90),e,4)
    sign_(Matrix.Translation((bx,by+RY-.6,3.6))@Rx(90) if 0 else Matrix(((1,0,0,bx),(0,0,-1,by+RY-1.6),(0,1,0,5.0),(0,0,0,1))),2.0)
    walk_g((W,-26),(bx-RX,-26))
    globe(bx,by,6.2,.25,top=8.9)
    # outside
    f=ship(19.,250.,-62.,34.5,26,bands=19,rr=.10)
    for y in np.arange(4,Y0-1,-8.):
        for s in(-1,1):tube([(s*W*.7,y,H0+W*.71),(s*13,y,34.5-sqrt_(max(1,f(y)**2-169)))],.09,'silverc',5)
        tube([(0,y,H0+W),(0,y,34.5-f(y))],.09,'silverc',5)
    for y in(-20,-32):tube([(bx,y,8.4),(15.6,y,34.5-sqrt_(f(y)**2-15.6**2))],.12,'silverc',5)
    for s in(-1,1):engine_(s*27,-88,22,(s*18,30));engine_(s*24,-120,20,(s*15,28))
    CAMS.update(main=((2.7,-31.5,2.7),(-.5,0,4.3),84,.3),bath=((bx-4.6,by-9.2,2.2),(bx+1.6,by+5,1.9),88,.25,(.62,.42,.5)),outside=((88,42,22),(6,-32,11),52,.05,(.72,.42,.42)));SUN=(-.72,.34,.40)
def walk_g(a,b,w=2.2):  # a gallery between two pavilions
    a,b=Vector((*a,0)),Vector((*b,0));d=(b-a).normalized();s=Vector((-d.y,d.x,0))*w/2;L=(b-a).length;slab([tuple((a-s)[:2]),tuple((b-s)[:2]),tuple((b+s)[:2]),tuple((a+s)[:2])] ,-.25,0,'smoked',0);[balus([tuple((a+q*s)[:2]),tuple((b+q*s)[:2])],0) for q in(-1,1)]
    for i in range(int(L/3)+1):p=a+d*min(L,i*3);tube([p-s,p-s+Vector((0,0,2.2)),p+Vector((0,0,3.2)),p+s+Vector((0,0,2.2)),p+s],.04,'ironw',5)
# ================================================================ 2: inside the hull, with a nose of glass
def hull_():
    global SUN
    R,L,YC,ZC=20.,250.,-70.,7.5;NOSE=2.;cutz=lambda c:c.y>NOSE or (c.z<ZC-3 and c.y>-34 and abs(c.x)>9) or(abs(c.x)>9 and -6<c.z<10 and (c.y>-34 or -77<c.y<-47))
    f=ship(R,L,YC,ZC,28,'amber','silverc',cutz,21,.10,n=56);fl=lambda y:sqrt_(max(.1,f(y)**2-(ZC+.2)**2))
    ys=np.linspace(26.5,-40,46);full=[(min(fl(y)-.3,16.5),y) for y in ys if fl(y)>2.2];o=[(x,y) for x,y in full]+[(-x,y) for x,y in full[::-1]]
    slab(o,-.35,-.02,'ash',0);chequer(-17,17,-40,27,1.0,'tilew','ash',lambda x,y:abs(x)<min(fl(y)-.6,16.2) and x*x+y*y<11.5**2)
    slab(ring_o(3.9),.004,.02,'sea',0);slab(ring_o(3.6),.006,.026,'canvas',0);table_()
    edge=[(x-.25,y) for x,y in full if y>-33];balus(edge+[(-x,y) for x,y in edge[::-1]],0,'silverc','ash',.6)
    for y in np.arange(20,-41,-7.5):  # the great ring girders, pointed like the arches of a church
        r=f(y)-.15;T=np.linspace(-.62*pi/1,0.62*pi,0) if 0 else np.linspace(-2.2,2.2,45);A=[Vector((r*sin(t),y,ZC+r*cos(t))) for t in T];D=[Vector(((r-.95)*sin(t),y,ZC+(r-.95)*cos(t))) for t in T];girder(A,D,.075,'ironw')
    for a in np.linspace(-1.9,1.9,17):tube([((f(y)-.1)*sin(a),y,ZC+(f(y)-.1)*cos(a)) for y in np.linspace(48,-40,30)],.045,'ironw',5)
    for y in(27,33,39,45,50):r=f(y);tube([(r*sin(t),y,ZC-r*cos(t)) for t in np.linspace(0,2*pi,49)],.09,'ironw',5)
    for x0,h0 in((0,24.),):pass
    for i,(x,y,z,s) in enumerate(((-8.,-20,18.5,5.6),(8.,-20,18.5,5.6),(0,-31,19.,6.4),(-8.5,-34,17.5,5.6),(8.5,-34,17.5,5.6),(0,-12,21.6,4.2))):  # golden gas balloons under the roof, in their nets
        put(_lathe([(s*sin(t)*(1-.02),-s*cos(t)*1.0) for t in np.linspace(0,pi,17)],'silk',n=36),Tr(x,y,z));[put(_tube([(s*1.005*sin(t)*cos(a),s*1.005*sin(t)*sin(a),-s*cos(t)) for t in np.linspace(.1,pi-.1,15)],.02,'canvas',3),Tr(x,y,z)) for a in np.linspace(0,2*pi,19)[:-1]]
    for s in(-1,1):  # two stairs sweep up to a bridge that crosses the hall, and terraces run aft
        N=26;c=[(s*(6.0+4.6*sin(q*pi/2)),-9.-6.5*q,5.18*q) for q in S1(0,1,N)]
        for (x,y,z),(x2,y2,z2) in zip(c,c[1:]):put(box(-1.1,1.1,-.20,.20,-.07,0,'ash',0),Tr(x,y,z2)@Rz(math.degrees(math.atan2(y2-y,x2-x))+90))
        for d in(-1.1,1.1):P_=[Vector((x+d,y,z)) for x,y,z in c];tube([p+Vector((0,0,1)) for p in P_],.05,'ash',6);tube([p-Vector((0,0,.12)) for p in P_],.07,'ironw',6);[tube([p,p+Vector((0,0,1))],.014,'ironw',4) for p in P_]
        x0,x1=sorted((s*8.6,s*15.8));B_(I4,x0,x1,-40,-15.6,5.05,5.2,'ash',bev=0);balus([(s*8.6,-19.4),(s*8.6,-40)],5.2);balus([(s*11.8,-15.6),(s*15.6,-15.6)],5.2);[column(s*8.8,y,0,5.05,'ironw',.12) for y in np.arange(-19,-40,-5.)]
        for i,(x,y) in enumerate(((7.6,-6.),(9.6,3.5),(8.6,9.5),(12.,-3))):garden(s*x,y,0,i+(4 if s>0 else 0),1.6)
        [armch(s*x,y,s*a,'wicker') for x,y,a in((7.0,11.8,30),(5.6,13.2,25),(11.8,1.2,70),(11.9,-.6,95))]
        for i,y in enumerate((-21,-26,-31)):fern(s*8.8,y,5.25,i,1.);globe(s*10,y,3.8,.18,top=5.0)
    B_(I4,-8.6,8.6,-19.4,-16.6,5.05,5.2,'ash',bev=0);[balus([(-8.6,y),(8.6,y)],5.2) for y in(-19.4,-16.6)];girder([Vector((x,-16.6,4.95)) for x in S1(-8.6,8.6,17)],[Vector((x,-16.6,4.35-.0*x)) for x in S1(-8.6,8.6,17)],.05)
    [ (tube([(x,y,26),(x,y,7.6)],.02,'brass',4),tube([(x+1.7*cos(a),y+1.7*sin(a),7.2) for a in np.linspace(0,2*pi,33)],.05,'brass',6),[globe(x+1.7*cos(a),y+1.7*sin(a),7.42,.13) for a in np.linspace(0,2*pi,11)[:-1]],[tube([(x+1.7*cos(a),y+1.7*sin(a),7.2),(x,y,8.6)],.012,'brass',4) for a in np.linspace(0,2*pi,6)[:-1]]) for x,y in((0,0),)]
    crowd((-2.7,1.2,0,'p5'),(2.9,.2,0,'p1'),(.7,-2.9,0,'p3'),(1.6,17.,0,'p2'),(2.5,16.6,0,'p4'),(6.3,-17.3,5.2,'p6'),(7.2,-17.6,5.2,'p7'),(-9.6,6.6,0,'p7'))
    # the bath, further aft: water falls from basin to basin between the ribs, under glowing silk
    by=-62.;fz=-2.
    def basin(x,y,z,rx,ry,h,m='copper'):
        g=lambda k:[(x+rx*k*cos(t),y+ry*k*sin(t)) for t in np.linspace(0,2*pi,57)[:-1]];slab(g(1),z-h,z+.12,m,.05,1,hole=g(1-.22/rx));slab(g(1-.2/rx),z-.06,z-.02,'pool',0)
        slab(g(1.02),z-h*.75,z-h*.7,'brass',0,hole=g(.99))
    slab([(x,y) for x,y in((-15,by-16),(15,by-16),(15,by+15),(-15,by+15))],fz-.2,fz,'ash',0);chequer(-15,15,by-16,by+15,.9,'tilew','tileb',lambda x,y:y>by-7,z=fz+.005)
    basin(0,by+2.5,fz+.75,7.2,5.6,.75);basin(-5.4,by-5.2,fz+2.1,4.3,3.2,2.1);basin(5.4,by-5.4,fz+2.9,4.0,3.0,2.9);basin(0,by-10.2,fz+4.9,4.4,3.2,4.9)
    for a,b,w,z0,z1 in(((-3.1,by-2.75),(-2.6,by-2.35),1.5,fz+2.12,fz+.75),((3.3,by-3.05),(2.9,by-2.6),1.4,fz+2.92,fz+.75),((-2.6,by-7.9),(-3.0,by-7.5),1.2,fz+4.92,fz+2.1),((2.6,by-7.9),(3.0,by-7.5),1.2,fz+4.92,fz+2.9)):
        a,b=Vector((*a,z0)),Vector((*b,z0));d=(b-a).normalized();q=Vector((-d.y,d.x,0))*w/2;V=[];n=8
        for i in range(n+1):t=i/n;p=a+d*(.12+.55*t)+Vector((0,0,(z1-z0)*t*t));V+=[p-q*(1-.1*t),p+q*(1-.1*t)]
        reg(new('fall',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)]),'fall')
    for y in(by+12,by+4,by-4,by-12):
        r=f(y)-.15;T=np.linspace(-2.2,2.2,45);girder([Vector((r*sin(t),y,ZC+r*cos(t))) for t in T],[Vector(((r-.95)*sin(t),y,ZC+(r-.95)*cos(t))) for t in T],.075,'ironw')
    reg(new('wall',[(-19,by-15,fz),(19,by-15,fz),(19,by-15,26),(-19,by-15,26)],[(0,1,2,3)]),'amber',smooth=False)
    [tube([(x,by-14.8,fz),(x,by-14.8,24)],.06,'gilt',5) for x in np.arange(-15,16,5)]
    for i,(x,y) in enumerate(((-10.5,by-1),(10.5,by-1),(-11.5,by+7),(11.5,by+7),(-10.2,by-9),(10.2,by-10))):garden(x,y,fz,i,1.6,'copper')
    for s in(-1,1):B_(I4,min(s*9.2,s*10.),max(s*9.2,s*10.),by+1,by+7,fz,fz+.45,'ash',bev=0)
    e=Vector((-1.2,by+13,fz+2.2));man('bench',At(9.6,by+4.4,fz,90),e,3);man('suit',At(9.6,by+3.1,fz,90),e,-4);man('bath',At(2.2,by+1.2,fz+.62,0),e);man('bath',At(-2.7,by+2.6,fz+.62,20),e,5);man('bath',At(-5.4,by-4.8,fz+1.98,10),e,3);man('bath',At(.6,by-9.4,fz+4.78,0),e);man('duck',At(.2,by+4.,fz+.74,150))
    sign_(Matrix(((-1,0,0,0),(0,0,1,by-14.6),(0,1,0,fz+8.6),(0,0,0,1))),3.4)
    for x,y,z in((-7,by+2,fz+6),(7,by+2,fz+6),(0,by-5,fz+10)):globe(x,y,z,.3,top=z+8);light((x,y,z-.4),160,(1,.74,.42),.5)
    for x,y,z,e_ in((-9,-22,9,260),(9,-22,9,260),(0,-30,10,300),(0,-6,16,200)):light((x,y,z),e_,(1,.76,.45),1.)
    for s in(-1,1):engine_(s*30,-100,3,(s*19,6));engine_(s*27,-138,3,(s*16,6))
    CAMS.update(main=((-7.6,-21.2,5.2+2.0),(1.5,4.,8.0),100,.45),bath=((8.6,by+13.2,fz+2.6),(-4.4,by-6,fz+3.6),92,.45),outside=((-74,66,-8),(0,-24,6),58,.05));SUN=(-.66,.42,.44)
    global FENCE;FENCE=(by,)
# ================================================================ 3: a park in the open air between two hulls
def garden_():
    global SUN
    GX=17.;Y1,Y0=13.,-62.
    path=lambda x,y:abs(x)<2.6 or abs(abs(x)-12.6)<1. or abs(y+22)<1.5 or x*x+y*y<8.6**2 or x*x+(y+22)**2<6.6**2
    out=[(GX,Y0),(GX,-3)]+[(GX*cos(t),-3+(Y1+3)*sin(t)) for t in np.linspace(.1,pi-.1,21)]+[(-GX,-3),(-GX,Y0)]
    slab(out,-1.1,-.04,'stone',.0);slab([(x*.995,y*.995) for x,y in out],-.05,-.012,'gravel',0)
    lawns=[]
    for s in(-1,1):
        for y0,y1 in((-19.5,-9.6),(-42.5,-30.)):
            p=[(s*3.2,y0),(s*11.,y0),(s*11.,y1),(s*3.2,y1)];p=p if s>0 else p[::-1];slab(p,-.02,.10,'grass',0);q=[(min(a for a,_ in p),y0),(max(a for a,_ in p),y1)]
            [hedge((q[0][0]+.3,y),(q[1][0]-.3,y),.05) for y in(y0+.3,y1-.3)];[hedge((x,y0+.3),(x,y1-.3),.05) for x in(q[0][0]+.3,q[1][0]-.3)]
            for i,(x,y) in enumerate(((5.,y0+2.4),(9.2,y0+2.4),(5.,y1-2.4),(9.2,y1-2.4))):
                if i%3==0:palm(s*x,y,5.2,20,2.7,i,.1)
                else:tree(s*x,y,.1,1.15,i+int(-y))
            for i in range(16):leafy(s*(3.9+.45*i),(y0+y1)/2+.3*(i%2),.1,6,.5,.07,.2,i,'leaf');L_(Tr(s*(3.9+.45*i),(y0+y1)/2,.62),[(0,-.10),(.13,0),(0,.12)],'rose' if i%3 else 'tilew',7)
    # the round temple over the table: thin gilded columns and a dome of striped canvas
    R=6.4
    for k,z in((8.4,.16),(7.9,.32),(7.4,.48)):pass
    chequer(-R-.6,R+.6,-R-.6,R+.6,.7,'tilew','tileg',lambda x,y:x*x+y*y<(R+.5)**2);slab(ring_o(3.7),.004,.02,'sea',0);slab(ring_o(3.4),.006,.026,'canvas',0);table_()
    for i in range(12):
        a=2*pi*(i+.5)/12;column(R*cos(a),R*sin(a),0,5.0,'ironw',.13);b=2*pi*(i+1.5)/12;A_=[Vector((R*cos(a+(b-a)*t),R*sin(a+(b-a)*t),4.1+.75*sin(pi*t))) for t in S1(0,1,9)];tube(A_,.05,'gilt',5)
    L_(I4,[(R-.25,4.98),(R+.35,4.98),(R+.5,5.35),(R+.2,5.45),(R-.2,5.4)],'ironw',48);n=48
    for k in range(2):
        V=[];F=[];pr=[(R*cos(e)+.1,5.4+4.0*sin(e)) for e in S1(0,1.5,12)]
        for i in range(n):
            if i//2%2!=k:continue
            for j in range(len(pr)-1):q=len(V);V+=[(pr[u][0]*cos(2*pi*w/n),pr[u][0]*sin(2*pi*w/n),pr[u][1]) for u,w in((j,i),(j,i+1),(j+1,i+1),(j+1,i))];F.append((q,q+1,q+2,q+3))
        reg(new('dome',V,F),('sail','sea')[k])
    L_(Tr(0,0,9.3),[(0,1.6),(.05,1.5),(.12,.9),(.3,.7),(.3,.4),(.1,.2),(.6,0)],'gilt',14);globe(0,0,4.2,.28,top=8.6);light((0,0,4),60,(1,.8,.55),.4)
    # fountain basin in the middle of the park; its water runs along both paths and falls over the bow
    L_(Tr(0,-22,0),[(4.0,0),(4.0,.5),(4.2,.55),(4.2,.7),(3.7,.7),(3.6,.4),(0,.4)],'stone',48);slab([(3.7*cos(t),-22+3.7*sin(t)) for t in np.linspace(0,2*pi,49)[:-1]],.50,.56,'pool',0);L_(Tr(0,-22,.4),[(.5,0),(.3,.4),(.25,1.3),(1.5,1.7),(1.55,1.8),(.2,1.75),(.16,2.6),(.8,2.9),(.8,2.97),(0,2.9)],'stone',28);[tube([(1.5*cos(a),-22+1.5*sin(a),2.15),(1.8*cos(a),-22+1.8*sin(a),1.7),(1.95*cos(a),-22+1.95*sin(a),.55)],.018,'fall',4) for a in np.linspace(0,2*pi,41)[:-1]]
    ed=[(x*.985,y*.985) for x,y in out];balus(ed[1:-1],0,'ironw','stone',.7);balus([ed[-1],ed[-2]],0,'ironw','stone',.7);balus([ed[0],ed[1]],0,'ironw','stone',.7)
    for s in(-1,1):  # colonnades with vines along both sides
        for y in np.arange(-12,Y0+3,-4.2):
            for x in(11.7,14.4):column(s*x,y,0,3.6,'ironw',.10)
            tube([(s*11.2,y,3.65),(s*14.9,y,3.65)],.06,'ironw',5)
        for x in(11.7,13.05,14.4):tube([(s*x,-11.4,3.72),(s*x,Y0+3,3.72)],.05,'ironw',5)
        for i in range(34):leafy(s*(11.9+(i*7%25)/10),-12.5-1.35*i,3.72,7,.9,.14,.1,i,'leaf' if i%3 else 'leaf2');L_(Tr(s*(11.8+(i*5%26)/10),-12-1.35*i,3.35),[(0,-.3),(.10,0),(0,.12)],'p6',6)
        for y in(-15,-25,-37):sofa(At(s*13.2,y,0,s*90),2.2,'rust')
        for i,(x,y) in enumerate(((9.6,-5.),(11.5,.5),(8.4,5.6))):garden(s*x,y,0,i,1.3,'terra')
    crowd((-2.7,1.2,0,'p5'),(2.9,.2,0,'p1'),(.7,-2.9,0,'p3'),(-1.6,-12.5,0,'p2'),(-.7,-12.8,0,'p4'),(6.2,8.3,0,'p6'),(12.8,-20,0,'p7'))
    # the bath: terraces of water at the stern, open to the sky; each pool runs over into the next and the last one into the air
    by=-84.
    def tank(x0,x1,y0,y1,z,h=1.):  # a pool whose far edge the water just covers
        slab([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z-h-.2,z-h,'tilet',0);[B_(I4,*q,z-h-.2,z+k,'stone',bev=0) for *q,k in((x0-.5,x0,y0,y1,.16),(x1,x1+.5,y0,y1,.16),(x0-.5,x1+.5,y1,y1+.5,.16),(x0-.5,x1+.5,y0-.35,y0,-.02))];slab([(x0,y0-.35),(x1,y0-.35),(x1,y1),(x0,y1)],z-.03,z,'pool',0)
        reg(new('over',[(x0,y0-.37,z),(x1,y0-.37,z),(x1,y0-.45,z-h-.3),(x0,y0-.45,z-h-.3)],[(0,1,2,3)]),'fall',smooth=False)
    ZB=0.;[slab(q,-.6,-.02,'stone',0) for q in([(-17,by-2),(-8.8,by-2),(-8.8,Y0),(-17,Y0)],[(8.8,by-2),(17,by-2),(17,Y0),(8.8,Y0)],[(-8.8,by+8.2),(8.8,by+8.2),(8.8,Y0),(-8.8,Y0)])];chequer(-17,17,by+8.5,Y0,.8,'tilew','tileb');[B_(I4,*q,-1.2,-.0,'stone',bev=0) for q in((-17,-9.,by-2,by+8.5),(9.,17,by-2,by+8.5))]
    tank(-8.5,8.5,by,by+8.,-.10);tank(-7.,7.,by-7.6,by-1.4,-1.5);tank(-5.4,5.4,by-14.,by-9.,-2.9)
    for s in(-1,1):
        for i,y in enumerate(np.arange(by+1.,Y0,4.6)):
            column(s*11.2,y,0,5.2,'stone',.24);column(s*15.4,y,0,5.2,'stone',.24)
            if i<3 and i%1==0:  # canvas curtains between the columns
                V=[(s*(15.4+.16*sin(k*1.3)),y+.4+3.8*k/16,z) for k in range(17) for z in(.05,5.0)];reg(new('curtain',V,[(2*k,2*k+2,2*k+3,2*k+1) for k in range(16)]),'canvas')
        B_(I4,min(s*10.6,s*16),max(s*10.6,s*16),by+.4,Y0,5.2,5.8,'stone',bev=0);B_(I4,min(s*13.7,s*14.6),max(s*13.7,s*14.6),by+1.8,by+8,0,.45,'tilew',bev=0)
        garden(s*9.9,by+9.6,0,3 if s>0 else 5,1.5);garden(s*10.1,by-.6,0,1 if s>0 else 7,1.5)
    [cabin(s*13.4,by+y,0,0,0,'rust') for s in(-1,1) for y in(11.5,14.4,17.3)];e=Vector((-2.,by+13.5,2.6));man('bench',At(14.2,by+6.6,0,90),e,3);man('suit',At(14.2,by+5.2,0,90),e,-4);man('bath',At(3.6,by+3.4,-.25,0),e);man('bath',At(1.9,by+4.2,-.25,15),e,5);man('bath',At(-3.4,by+2.,-.25,-10),e,4);man('duck',At(.6,by+5.,-.1,150));man('bath',At(-1.,by-4.2,-1.65,0),e);man('suit',At(-14.2,by+4.4,0,-90),e,3)
    sign_(Matrix(((0,0,-1,10.58),(-1,0,0,by+5.2),(0,1,0,5.5),(0,0,0,1))),1.0) if 0 else sign_(Matrix.Translation((11.2,by+3.3,3.4))@Matrix(((0,0,-1,0),(-1,0,0,0),(0,1,0,0),(0,0,0,1))),1.5)
    # the two hulls
    for s in(-1,1):
        f=ship(12.5,190.,-44.,18.,22,bands=17,rr=.09,x=s*31)
        for y in np.arange(6,-90,-9.):
            x_=31-sqrt_(max(1,f(y)**2-36));tube([(s*GX,y if y<0 else 0,-.6),(s*x_,y,12)],.10,'silverc',5);tube([(s*GX,y if y<0 else 0,-.6),(s*x_,y-6,24)],.05,'silverc',4)
        engine_(s*48,-70,14,(s*42,17));engine_(s*47,-100,14,(s*40,17))
    for y in(-30,-68):  # light arches join the hulls high above the park
        girder([Vector((21*cos(t),y,22+9*sin(t))) for t in np.linspace(0,pi,27)],[Vector((20*cos(t),y,21.2+8.6*sin(t))) for t in np.linspace(0,pi,27)],.09,'silverc')
    CAMS.update(main=((-7.4,-32.5,3.9),(2.4,0,3.9),84,.15),bath=((-4.6,by+15.5,4.4),(2.,by-8,-1.2),88,.0,(-.55,-.30,.55)),outside=((-24,92,19),(1,-20,6),58,-.05));SUN=(-.40,.46,.62)
# ================================================================ 4: a round hall like an opera house, the table on an island over the war
def drum():
    global SUN
    R,RI,RW=14.,5.0,8.4;H=15.;ZR=(5.,9.6)
    ro=lambda r,n=96:[(r*cos(2*pi*(i+.5)/n),r*sin(2*pi*(i+.5)/n)) for i in range(n)]
    slab(ro(R),-.45,-.02,'smoked',0,hole=ro(RW));chequer(-R,R,-R,R,.72,'tilew','tileg',lambda x,y:RW+.1<math.hypot(x,y)<R-.1,turn=45);slab(ro(RI),-.45,-.02,'smoked',0);chequer(-RI,RI,-RI,RI,.72,'tilew','tileg',lambda x,y:math.hypot(x,y)<RI-.1,turn=45)
    slab(ro(RI+.02),-.5,.03,'gilt',0,hole=ro(RI-.12));slab(ro(RW+.14),-.5,.03,'gilt',0,hole=ro(RW-.02));slab(ring_o(3.5),.006,.022,'rust',0);slab(ring_o(3.25),.008,.026,'canvas',0);table_()
    BR=(-90,30,150);seg=lambda r,a,b,n=26:[(r*cos(rad(t)),r*sin(rad(t))) for t in S1(a,b,n)]
    for a in BR:  # three bridges
        M=Rz(a);B_(M,RI-.1,RW+.1,-1.1,1.1,-.14,.02,'smoked',bev=0)
        for d in(-1.1,1.1):p,q=M@Vector((RI,d,0)),M@Vector((RW,d,0));balus([p,q],0,'gilt','smoked',.35)
        girder([M@Vector((x,0,-.14)) for x in S1(RI,RW,7)],[M@Vector((x,0,-.55)) for x in S1(RI,RW,7)],.05,'gilt');d1,d2=math.degrees(1.15/RI),math.degrees(1.15/RW);balus(seg(RI-.05,a+d1,a+120-d1),0,'gilt','smoked',.4);balus(seg(RW+.08,a+d2,a+120-d2),0,'gilt','smoked',.4)
    n=24
    for i in range(n):  # the tall glass arcade
        a=2*pi*i/n;b=2*pi*(i+1)/n;ca,sa=cos(a),sin(a);column(R*ca,R*sa,0,11.4,'ironw',.13)
        for z in(4.0,):pass
        tube([(R*cos(a+(b-a)*t),R*sin(a+(b-a)*t),11.2+1.6*sin(pi*t)**.8) for t in S1(0,1,9)],.07,'ironw',5);m_=(a+b)/2;tube([(R*cos(m_),R*sin(m_),0),(R*cos(m_),R*sin(m_),12.7)],.035,'ironw',4)
    for z in(.95,3.2,7.4):tube([(R*cos(t),R*sin(t),z) for t in np.linspace(0,2*pi,73)],.04,'ironw',5)
    L_(I4,[(R-.5,12.9),(R+.4,12.9),(R+.6,13.3),(R+.3,13.6),(R-.4,13.5)],'ironw',72)
    for k in range(2):  # the ceiling: painted silk gores drawn up to a crown
        V=[];F=[];N=72;pr=[((R-.2)*cos(e),13.4+5.2*sin(e)-.0) for e in S1(0,1.42,14)]
        for i in range(N):
            if (i//3)%2!=k:continue
            for j in range(len(pr)-1):q=len(V);V+=[(pr[u][0]*cos(2*pi*w/N),pr[u][0]*sin(2*pi*w/N),pr[u][1]) for u,w in((j,i),(j,i+1),(j+1,i+1),(j+1,i))];F.append((q,q+1,q+2,q+3))
        reg(new('gore',V,F),('amber','sail')[k])
    [tube([((R-.25)*cos(e)*cos(a),(R-.25)*cos(e)*sin(a),13.35+5.2*sin(e)) for e in S1(0,1.42,11)],.06,'gilt',5) for a in np.linspace(0,2*pi,25)[:-1]]
    for lv,z in enumerate(ZR):  # two rings of balcony, open towards the bow
        a0,a1=140,400;w0,w1=10.9 if lv==0 else 11.6,R-.3;o=seg(w1,a0,a1,53)+seg(w0,a1,a0,53);slab(o,z-.22,z,'ironw',0);balus(seg(w0+.05,a0,a1,53),z,'gilt','smoked',.42);[balus([seg(w0,q,q+1,2)[0],seg(w1,q,q+1,2)[0]],z,'gilt','smoked') for q in(a0,a1)]
        P0=[(w0*cos(rad(t)),w0*sin(rad(t))) for t in S1(a0,a1,53)];V=[(x*k,y*k,q) for x,y in P0 for k,q in((1.,z-.02),(.985,z-.35),(1.0,z-.6))];reg(new('drape',V,[(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(52) for j in(0,1)]),'tilew')
        [tube([(x*.98,y*.98,z-.18-.26*sin(pi*(t))) for t,(x,y) in zip(S1(0,1,3),P0[4*i:4*i+3])],.03,'gilt',4) for i in range(13)]
        for i in range(12):t=rad(a0+8+i*22);globe((w0-.12)*cos(t),(w0-.12)*sin(t),z-.85,.13);tube([((w0-.12)*cos(t),(w0-.12)*sin(t),z-.7),(w0*cos(t),w0*sin(t),z-.25)],.02,'gilt',4)
        for i in range(9):
          if not(lv==0 and i==3):t=rad(a0+18+i*28);fern((w0+.3)*cos(t),(w0+.3)*sin(t),z+.05,i+lv,.8)
    for i in range(14):a=rad(140+20*i);column(11.*cos(a),11.*sin(a),0,ZR[0]-.2,'gilt',.09)
    for i,a in enumerate((-62,-25,60,120,205,180)):garden(11.6*cos(rad(a)),11.6*sin(rad(a)),0,i,1.5,'tileg')
    for a in(0,75,105,180,-120,-65):M=Rz(a-90)@Tr(0,12.3,0);sofa(M@Rz(0),2.2,'rust')
    tube([(0,0,18.4),(0,0,8.6)],.03,'gilt',5)
    for r,z,k in((3.0,7.4,20),(2.0,8.1,14),(1.0,8.7,8)):  # the chandelier
        tube([(r*cos(t),r*sin(t),z) for t in np.linspace(0,2*pi,41)],.05,'gilt',6)
        for i in range(k):a=2*pi*i/k;globe(r*cos(a),r*sin(a),z+.2,.11);tube([(r*cos(a),r*sin(a),z),(0,0,z+2.2)],.012,'gilt',4)
    light((0,0,6.9),260,(1,.78,.5),1.4);[light((9*cos(a),9*sin(a),8),130,(1,.78,.5),.6) for a in(3.4,4.7,6.0)]
    crowd((-2.7,1.2,0,'p5'),(2.9,.2,0,'p1'),(.7,-2.9,0,'p3'),(-3.,10.,0,'p2'),(-2.1,10.3,0,'p4'),(11.9,-1.5,ZR[0],'p6'),(12.1,-.5,ZR[0],'p7'),(-12.2,-1.,ZR[1],'p1'))
    # the bath: a domed hammam hung on the starboard side; the dome is silk with stars cut out of it
    bx,by,BRR=30.,-18.,9.;T0=Tr(bx,by,0);oc=lambda r,n=8,q=.5:[(bx+r*cos(2*pi*(i+q)/n),by+r*sin(2*pi*(i+q)/n)) for i in range(n)]
    chequer(bx-BRR,bx+BRR,by-BRR,by+BRR,.55,'tilew','tilet',lambda x,y:math.hypot(x-bx,y-by)<BRR-.05 and max(abs(x-bx),abs(y-by),(abs(x-bx)+abs(y-by))*.7071)>4.35);slab(oc(BRR*1.04,40),-1.6,-1.5,'smoked',0)
    slab(oc(5.0),0,.30,'tilew',.04,1,hole=oc(4.5));slab(oc(4.5),-1.3,.02,'tilet',0,hole=oc(4.46));slab(oc(4.5),.05,.10,'pool',0);slab(oc(1.35),-.5,.55,'tilew',.05,1);L_(T0@Tr(0,0,.55),[(.5,0),(.2,.2),(.16,.8),(.8,1.1),(.85,1.2),(.1,1.1),(.08,1.5),(0,1.5)],'gilt',20);[tube([(bx+.8*cos(a),by+.8*sin(a),1.7),(bx+1.15*cos(a),by+1.15*sin(a),1.5),(bx+1.4*cos(a),by+1.4*sin(a),.1)],.03,'fall',4) for a in np.linspace(0,2*pi,13)[:-1]]
    big=lambda a:abs((a-52+180)%360-180)<24   # one great arch stands open to the war
    for i in range(8):
        a=45*i+7;A=rad(a);M=T0@Rz(a-90)@Tr(0,BRR,0)
    na=1080
    V=[];F=[]
    zz=S1(0,5.2,196)
    for j,z in enumerate(zz):
        for i in range(na):t=2*pi*i/na;V.append((bx+BRR*cos(t),by+BRR*sin(t),z))
    def hole_(deg,z):
        d=(deg-52+180)%360-180
        if abs(d)<27:return z>.55 and z<3.0+2.0*sqrt_(max(0,1-(d/27)**2))
        for c in(-20,100,172,244):
            d=(deg-c+180)%360-180
            if abs(d)<6:return 1.6<z<2.8+1.0*sqrt_(max(0,1-(d/6)**2))
        return False
    for j in range(len(zz)-1):
        for i in range(na):
            if not hole_((i+.5)*360/na,(zz[j]+zz[j+1])/2):F.append((j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i))
    tone=lambda q:(lambda j,i:'tilew' if j//6 in(9,24) else 'tilet' if ((i//15)*7919+(j//15)*104729+(i//15)*(j//15)*31)%5 else 'tileg')(q[0]//na,q[0]%na)
    for m in('tilew','tilet','tileg'):reg(new('drumwall',V,[q for q in F if tone(q)==m]),m);V2=[]
    [L_(T0,[(BRR-.02,z-.09),(BRR-.12,z-.07),(BRR-.12,z+.07),(BRR-.02,z+.09)],'gilt',64) for z in(5.2,)]
    tube([(bx+(BRR-.05)*cos(rad(52+27*cos(t))),by+(BRR-.05)*sin(rad(52+27*cos(t))),3.0+2.0*sin(t)) for t in np.linspace(0,pi,29)],.10,'gilt',7)
    # the dome, with a star-shaped opening wherever two lines cross
    V=[];F=[];nu,nv=480,150
    for j in range(nv+1):
        e=1.46*j/nv
        for i in range(nu):t=2*pi*i/nu;V.append((bx+BRR*cos(e)*cos(t),by+BRR*cos(e)*sin(t),5.2+6.2*sin(e)))
    def star(i,j):
        e=1.46*(j+.5)/nv
        for k,(row,cnt) in enumerate(((.28,16),(.58,16),(.86,12),(1.12,8))):
            u=((i+.5)/nu*cnt+.5*(k%2))%1-.5;x=u/cnt*2*pi*BRR*cos(e);y=(e-row)*7.4;x,y=abs(x),abs(y);s=.42-.03*k
            if min(max(x,y),(x+y)*.7071)<s*.72:return True
        return False
    for j in range(nv):
        for i in range(nu):
            if not star(i,j):F.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
    reg(new('stardome',V,F),'tileb')
    sd=-Vector((-.30,.42,.62)).normalized()
    for k,(row,cnt) in enumerate(((.28,16),(.58,16),(.86,12),(1.12,8))):
        for i in range(cnt):
            t=2*pi*(i+(.5 if k%2==0 else 0))/cnt;p=Vector((bx+BRR*cos(row)*cos(t),by+BRR*cos(row)*sin(t),5.2+6.2*sin(row)));q=p+sd*((p.z-.1)/-sd.z)
            if math.hypot(q.x-bx,q.y-by)<BRR-1:beam(p,sd,.30-.02*k,.1)
    [tube([(bx+(BRR-.04)*cos(e)*cos(a),by+(BRR-.04)*cos(e)*sin(a),5.2+6.17*sin(e)) for e in S1(0,1.46,13)],.05,'gilt',5) for a in np.linspace(0,2*pi,9)[:-1]+rad(11.25)]
    for i in range(8):a=2*pi*(i+.5)/8;column(bx+6.7*cos(a),by+6.7*sin(a),0,4.7,'gilt',.12);b=a+pi/4;tube([(bx+6.7*cos(a+(b-a)*t),by+6.7*sin(a+(b-a)*t),4.0+1.1*sin(pi*t)) for t in S1(0,1,11)],.08,'gilt',6);globe(bx+6.7*cos(a),by+6.7*sin(a),3.0,.001)
    be=lambda r,a,b:[(bx+r*cos(rad(t)),by+r*sin(rad(t))) for t in S1(a,b,17)];slab(be(BRR-.1,85,165)+be(BRR-.95,165,85),0,.46,'tilew',.03,1);slab(be(BRR-.1,-62,16)+be(BRR-.95,16,-62),0,.46,'tilew',.03,1)
    e=Vector((bx-5.2,by-5.5,1.9));bn=lambda k,a,z,l:man(k,Matrix.Translation((bx+(BRR-.52)*cos(rad(a)),by+(BRR-.52)*sin(rad(a)),z))@Rz(a+90),e,l);bn('bench',2,0,3);bn('suit',-7,0,-4);bn('suit',96,0,4);man('bath',At(bx+2.6,by+1.4,-.06,150),e);man('bath',At(bx+1.0,by+2.9,-.06,170),e,5);man('bath',At(bx-2.4,by+2.2,-.06,190),e,-3);man('duck',At(bx+1.4,by-1.9,.10,150))
    a=83;M=T0@Rz(a-90)@Tr(0,BRR-.25,3.25);sign_(M@Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))),1.35)
    for a in(100,190,280,10):light((bx+5*cos(rad(a)),by+5*sin(rad(a)),4.2),70,(1,.74,.42),.3)
    d=Vector((bx,by,0)).normalized();walk_g(tuple((d*R)[:2]),tuple((Vector((bx,by,0))-d*BRR)[:2]))
    # outside: the drum hangs from the hull like a chandelier, with smaller tiers beneath
    f=ship(19.,250.,-52.,39.,26,bands=19,rr=.10)
    for i in range(12):a=2*pi*(i+.5)/12;x,y=R*cos(a),R*sin(a);tube([(x,y,13.4),(x*1.15,y*1.6-4,39-sqrt_(max(1,f(y*1.6-4)**2-(x*1.15)**2)))],.10,'silverc',5)
    put(_lathe([(4.0,18.4),(4.2,20.),(4.2,22.)],'silverc',n=24),I4)
    for r0,r1,z0,z1 in((13.6,9.6,-.5,-2.6),(9.4,8.5,-2.6,-4.6)):  # the underside, open in the middle
        for a in np.linspace(0,2*pi,25)[:-1]:tube([(r0*cos(a),r0*sin(a),z0),((r0+r1)/2*cos(a)*1.02,(r0+r1)/2*sin(a)*1.02,z1+.5),(r1*cos(a),r1*sin(a),z1)],.06,'gilt',5)
        tube([(r1*cos(a),r1*sin(a),z1) for a in np.linspace(0,2*pi,49)],.10,'gilt',6)
    tube([(bx,by,11.4),(bx*.55,by,39-sqrt_(f(by)**2-(bx*.55)**2))],.12,'silverc',5)
    for i in range(6):a=2*pi*i/6;tube([(bx+BRR*cos(a),by+BRR*sin(a),5.4),(bx*.58+2*cos(a),by+6*sin(a),24)],.06,'silverc',4)
    for s in(-1,1):engine_(s*27,-86,28,(s*18,34));engine_(s*24,-118,28,(s*15,33))
    CAMS.update(main=((-4.7,-10.7,ZR[0]+1.75),(1.0,3.6,3.7),94,.3),bath=((bx-5.6,by-5.6,1.8),(bx+2.2,by+3.4,3.3),96,.85,(-.30,.42,.62)),outside=((72,50,20),(8,-14,9),54,.05,(.72,.42,.42)));SUN=(-.66,.40,.42)
