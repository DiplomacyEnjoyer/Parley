# "Elysium, but built in 1901": the rulers of the world live in orbit. Rough test pictures, each idea from inside and from outside. Nothing here is a finished model.
# TAKE=brick|garden|liner|shell|observatory|blinds|secession, or with x_ in front for the outside [SPP=24] [SIZE=1280] python periods.py view   (setup: see README)
import os
TK=os.environ.get('TAKE','brick');NIGHTS=('shell','observatory','blinds');_n=TK.replace('x_','') in NIGHTS;_tk=TK
os.environ['TAKE']='water' if _n else 'loggia'
_k=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'takes.py')).read();exec(compile(_k[:_k.index('def orbit()')],'takes.py','exec'));exec(_k[_k.index('def ps_(z)'):_k.index('def garden()')])
TK=_tk
for n,c,r in(('iron',(.045,.05,.055),.45),('white2',(.82,.80,.75),.5),('teak',(.36,.21,.11),.6),('leather',(.11,.018,.014),.38),('leatherg',(.018,.060,.040),.38),('goldl',(.83,.55,.16),.28),('blackl',(.012,.012,.014),.35),('china',(.88,.87,.84),.2),('wine',(.16,.005,.012),.15),('wicker',(.52,.36,.19),.8),('plaid',(.30,.05,.045),.95),('navy',(.03,.05,.12),.8),('steelb',(.13,.17,.20),.4),('blind',(.40,.42,.40),.5),('greent',(.05,.17,.12),.4),('canvas',(.78,.72,.60),.9)):mat(n,c,r)
MATS['goldl'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.85;mat('gas',(1,.74,.40),.5,9)
def spl(p,k=3):  # the kit's flowing curve, but heights may go below zero
    p=[p[0]]+list(p)+[p[-1]];o=[]
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for i in range(k):t=i/k;v=[.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in(0,1)];o.append((max(0,v[0]),v[1]))
    return o+[p[-1]]
def chairb(M,wood='ebony',seat='wicker'):  # a bentwood cafe chair, faces +y
    L_(M,fillet([(0,.43),(.20,.43),(.215,.45),(.20,.475),(0,.47)],.01),seat,20);put(tube([(.20*cos(t),.20*sin(t),.44) for t in np.linspace(0,2*pi,21)],.018,wood,6),M)
    for x,y in((-.15,.14),(.15,.14)):put(tube([(x,y,.44),(x*1.25,y*1.3,0)],.014,wood,6),M)
    put(tube([(-.21,-.24,0),(-.17,-.17,.44),(-.18,-.24,.78),(-.10,-.27,.92),(0,-.275,.95),(.10,-.27,.92),(.18,-.24,.78),(.17,-.17,.44),(.21,-.24,0)],.015,wood,7),M);put(tube([(-.10,-.19,.46),(-.10,-.24,.74),(0,-.26,.84),(.10,-.24,.74),(.10,-.19,.46)],.010,wood,6),M);put(tube([(.15*cos(t),.15*sin(t),.22) for t in np.linspace(0,2*pi,17)],.009,wood,5),M)
def dinner(top='smoked',base='ebony',legs='turned',seat='wicker',wood='ebony',lights=True):  # the war table, laid for seven
    ps_(.88);slab(sq(BW/2+.46,BD/2+.46,7,72),.76,.885,top,.04,3,hole=sq(BW/2-.008,BD/2-.008,30,72));slab(sq(BW/2+.06,BD/2+.06,30,40),.78,.83,base,0);slab(sq(BW/2+.012,BD/2+.012,30,72),.88,.889,'brass',0,hole=sq(BW/2-.004,BD/2-.004,30,72));board([(-BW/2,-BD/2,.880),(BW/2,-BD/2,.880),(BW/2,BD/2,.880),(-BW/2,BD/2,.880)])
    for s in(-1,1):
        for t in(-1,1):
            if legs=='turned':lathe(spl([(.05,0),(.09,.05),(.05,.12),(.075,.30),(.11,.46),(.06,.60),(.10,.70),(.10,.77)],3),base,(s*1.55,t*1.40,0),n=14)
            else:box(s*1.55-.09,s*1.55+.09,t*1.4-.09,t*1.4+.09,0,.77,base,.004,1)
    for x,y,a in((-1.0,-1.80,0),(1.0,-1.80,0),(-1.94,.35,-90),(1.94,-.55,90),(1.94,.75,90),(-.85,1.80,180),(.85,1.80,180)):
        M=At(x,y,.885,a);L_(M,[(0,.004),(.07,.004),(.115,.016),(.118,.018),(.07,.010),(0,.010)],'china',22);G=M@Tr(.17,.08,0);L_(G,[(0,.0),(.032,.002),(.004,.008),(.004,.07),(.03,.10),(.034,.15),(.030,.15),(.026,.11),(0,.105)],'china',12);L_(G,[(0,.128),(.031,.128),(.030,.108),(0,.106)],'wine',12)
        for q in(-.15,.145):B_(M@Tr(q,0,0),-.006,.006,-.09,.09,.001,.005,'steel',bev=0)
        if seat:chairb(At(x,y,0,a)@Tr(0,-.52,0),wood,seat)
def globe(x,y,z,r=.12,m='gas',top=None):
    lathe([(sin(t)*r,-cos(t)*r) for t in np.linspace(0,pi,11)],m,(x,y,z),n=16);lathe([(0,r*.9),(r*.45,r*.9),(r*.3,r*1.35),(0,r*1.4)],'brass',(x,y,z),n=12)
    if top:tube([(x,y,z+r),(x,y,top)],.012,'brass',6)
def palm(x,y,h=3.2,n=15,L=2.0,s=0,z=0):
    tube([(x,y,z),(x+.10,y+.05,z+h*.5),(x+.04,y,z+h)],lambda t:.13-.05*t,'bark',9)
    for o0 in(0,):leafy(x+.04,y,z+h-.2,n,L,.17,.30,40+s+int(x*7+y*3)%50,'leaf3' if s%2 else 'leaf')
def tub_(x,y,r=.45,h=.55,m='brass'):lathe(fillet([(0,0),(r*.8,0),(r,h),(r*.92,h),(r*.88,h*.85),(0,h*.85)],.03),m,(x,y,0),n=26)
def dome_(R,c,holes,m,na=200,ne=100,uvs=1.,lo=-90):  # a sphere seen from inside, with round openings; holes: azimuth, elevation, size in degrees
    V=[];F=[];U=[];D=[Vector((sin(rad(a))*cos(rad(e)),cos(rad(a))*cos(rad(e)),sin(rad(e)))) for a,e,_ in holes]
    for j in range(ne+1):
        for i in range(na+1):a=2*pi*i/na;e=-pi/2+pi*j/ne;V.append(c+R*Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e))));U.append((a*R*uvs,e*R*uvs))
    for j in range(ne):
        for i in range(na):
            q=[j*(na+1)+i,j*(na+1)+i+1,(j+1)*(na+1)+i+1,(j+1)*(na+1)+i];d=(sum((V[k] for k in q),Vector())/4-c).normalized()
            if math.degrees(math.asin(max(-1,min(1,d.z))))<lo or any(d.angle(D[k])<rad(holes[k][2]) for k in range(len(holes))):continue
            F.append(tuple(q))
    o=new('dome',V,F);u=o.data.uv_layers.new(name='u');u.data.foreach_set('uv',np.array([U[l.vertex_index] for l in o.data.loops],np.float32).ravel());return reg(o,m)
def hoop(R,c,az,el,sz,w,m,n=60):
    d=Vector((sin(rad(az))*cos(rad(el)),cos(rad(az))*cos(rad(el)),sin(rad(el))));u=d.cross(Vector((0,0,1)));u=u.normalized() if u.length>.05 else Vector((1,0,0));v=u.cross(d);return tube([c+R*(d*cos(rad(sz))+(u*cos(t)+v*sin(t))*sin(rad(sz))) for t in np.linspace(0,2*pi,n)],w,m,8)
def bricks(n,c0,c1,j,size,uv=True):
    glazed(n,c0,c1,j,size);m=MATS[n];N=m.node_tree.nodes;L=m.node_tree.links;N['Principled BSDF'].inputs['Roughness'].default_value=.85
    if uv:t=N.new('ShaderNodeTexCoord');k=next(q for q in N if q.type=='TEX_BRICK');k.inputs['Mortar Size'].default_value=.008;L.new(t.outputs['UV'],k.inputs['Vector'])
def ppl(*L):
    for x,y,m in L:person(x,y,0,m)
def bullet(M,s=1,band='brass',body='alu',lit=True):  # Verne's shell, nose along +z
    M=M@Matrix.Scale(s,4);L_(M,spl([(0,-3.2),(1.9,-3.2),(2.0,-3.0),(2.0,1.2),(1.85,2.4),(1.35,3.7),(.6,4.8),(.0,5.2)],4),body,32);[L_(M,[(2.0,z-.10),(2.07,z-.08),(2.07,z+.08),(2.0,z+.10)],m,32) for z,m in((-2.7,'brass'),(1.1,'brass'))];L_(M,[(2.0,-.45),(2.05,-.42),(2.05,.22),(2.0,.25)],band,32)
    for i in range(8):
        t=2*pi*i/8;Q=M@Matrix.Rotation(t,4,'Z')@Tr(2.0,0,-1.5)@Ry(90);L_(Q,[(.30,0),(.30,.08),(.42,.08),(.42,0)],'brass',18);L_(Q,[(.30,.03),(0,.03)],'win' if lit else 'ink',18)
mat('alu',(.55,.56,.56),.32);MATS['alu'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.8;mat('hull',(.040,.045,.052),.5);mat('hullr',(.16,.035,.028),.55)
def rivets(pts,m='brass',r=.05):  # one mesh for a whole row
    V=[];F=[]
    for p in pts:
        b=len(V);p=Vector(p);V+=[p+Vector(q)*r for q in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))];F+=[(b+i,b+j,b+k) for i in(0,1) for j in(2,3) for k in(4,5)]
    return reg(new('riv',V,F),m,smooth=False)
def wheel(M,R,w,n=96,green=True):  # the great iron wheel with its greenhouse rim; axis is z
    A=[2*pi*i/n for i in range(n)];put(lathe([(R-w*.95,-.1*w),(R-w*.8,-w*.75),(R,-w),(R+w*.8,-w*.75),(R+w*.95,-.1*w),(R+w*1.02,0),(R-w*1.02,0),(R-w*.95,-.1*w)],'hull',n=n),M);put(lathe([(R+w*.93,-w*.45),(R+w*.97,-w*.2)],'win',n=n),M);put(lathe([(R-w*.97,-w*.2),(R-w*.93,-w*.45)],'win',n=n),M);put(lathe([(R-w*.9,.02),(R+w*.9,.02)],'lawn',n=n),M)
    for a in A:put(tube([((R+w*cos(t))*cos(a),(R+w*cos(t))*sin(a),w*sin(t)) for t in np.linspace(0,pi,11)],w*.028,'white2',4),M)
    for t in np.linspace(0,pi,8):put(tube([((R+w*cos(t))*cos(a),(R+w*cos(t))*sin(a),w*sin(t)) for a in A+[0]],w*.024,'white2',4),M)
    if green:
        for i in range(int(n*2.2)):a=nz_.uniform(0,2*pi);q=R+nz_.uniform(-.55,.55)*w;h=w*nz_.uniform(.3,.62);o=lathe([(0,0),(.5,.25),(.55,.55),(.3,.85),(0,1)],['leaf','leaf3','cyp'][i%3],n=7);o.matrix_world=M@Tr(q*cos(a),q*sin(a),0)@Matrix.Scale(h,4)
    for i in range(8):
        a=2*pi*i/8;c,s_=cos(a),sin(a)
        for d,z in((-.35,-.3),(.35,-.3),(0,.25)):put(tube([(R*.10*c-d*w*s_,R*.10*s_+d*w*c,z*w),((R-w)*c-d*w*s_,(R-w)*s_+d*w*c,z*w)],w*.05,'iron',5),M)
        for k in range(16):t0,t1=(k/16*.88+.10)*R,((k+1)/16*.88+.10)*R;sg=(-1)**k*.35*w;put(tube([(t0*c-sg*s_,t0*s_+sg*c,-.3*w),(t1*c+sg*s_,t1*s_-sg*c,-.3*w)],w*.03,'iron',4),M)
    put(lathe(spl([(0,-3.4*w),(.5*w,-2.6*w),(1.5*w,-1.2*w),(1.8*w,0),(1.6*w,1.0*w),(1.0*w,1.9*w),(.0,2.3*w)],4),'greent',n=36),M);put(lathe([(1.83*w,-.25*w),(1.86*w,0),(1.8*w,.3*w)],'win',n=36),M);put(tube([(0,0,2.2*w),(0,0,3.8*w)],.07*w,'brass',6),M)
def brick():  # 1: Hale's Brick Moon, 1869: a cluster of round, vaulted brick rooms with round openings and palms
    global EYE,AT,FV,EL,XP,SUNV,SUNE,SUNC
    bricks('brk',(.50,.20,.11),(.33,.115,.065),(.50,.42,.33),(.34,.11));R=8.4;c=Vector((0,0,3.3));H=[(0,10,37),(82,3,23),(-82,3,23),(0,90,15),(47,58,10),(-47,58,10)];dome_(R,c,H,'brk',lo=-25)
    for a,e,s in H:hoop(R-.02,c,a,e,s,.24 if s>12 else .14,'trav')
    slab(ring_o(7.75),-.4,0,'trav',.03,2);slab(ring_o(4.2),0,.012,'brk',0);slab(ring_o(3.9),0,.018,'trav',0)
    for s in(-1,1):  # the neighbouring rooms
        cc=Vector((s*14.2,1.2,3.3));dome_(6.6,cc,[(-s*98,3,31),(s*20,8,30)],'brk',180,90,lo=-30);hoop(6.58,cc,s*20,8,30,.2,'trav');put(slab(ring_o(6.0),-.4,0,'trav',0),Tr(s*14.2,1.2,0));B_(I4,min(s*7.4,s*9.4),max(s*7.4,s*9.4),-1.8,3.0,-.4,0,'trav',bev=0);light((s*13.4,1,4.6),170,(1,.72,.42),.5);palm(s*13.3,2.6,2.2,13,1.6,1);tub_(s*13.3,2.6)
    cc=Vector((11,30,-3.5));dome_(8,cc,[(-150,5,24),(150,10,18),(180,-35,16),(-110,-10,16)],'brk',180,90);light(cc,500,(1,.7,.4),1.);[hoop(8,cc,a,e,q,.22,'trav',30) for a,e,q in((-150,5,24),(150,10,18),(180,-35,16),(-110,-10,16))]
    dinner();[(palm(x,y,h,15,1.9,i),tub_(x,y,.5,.6)) for i,(x,y,h) in enumerate(((-5.6,3.4,2.7),(5.7,3.5,3.1),(-5.6,-3.0,2.2)))]
    for x,y in((-2.3,-1.2),(2.3,-1.2),(0,1.9)):globe(x,y,3.7,.17,top=10);light((x,y,3.4),75,(1,.74,.44),.3)
    ppl((-2.55,1.4,'p1'),(2.9,2.4,'p6'),(.2,5.2,'p4'));EYE,AT,FV=(-1.0,-6.6,2.05),(.15,3,2.75),88;EL=-9;XP=.75;SUNV=(-.72,.40,.34);SUNE=5.5;SUNC=(1,.82,.62)
ring_o=lambda r,n=72:[(r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for i in range(n)]
def garden():  # 2: Tsiolkovsky's orbiting greenhouse, built like the great iron halls of the world's fairs
    global EYE,AT,FV,EL,XP,SUNV,SUNE,SUNC
    W,SP=8.2,3.6;glazed('enc',(.70,.68,.60),(.10,.20,.16),(.5,.47,.40),(.5,.5))
    N=MATS['enc'].node_tree;ck=N.nodes.new('ShaderNodeTexChecker');ck.inputs[1].default_value=(.66,.63,.55,1);ck.inputs[2].default_value=(.12,.22,.17,1);ck.inputs['Scale'].default_value=1.7;ge=N.nodes.new('ShaderNodeNewGeometry');ro=N.nodes.new('ShaderNodeMapping');ro.inputs['Rotation'].default_value=(0,0,pi/4);ro.inputs['Location'].default_value=(0,0,.31);N.links.new(ge.outputs['Position'],ro.inputs[0]);N.links.new(ro.outputs[0],ck.inputs[0]);N.links.new(ck.outputs[0],N.nodes['Principled BSDF'].inputs['Base Color'])
    B_(I4,-W-.4,W+.4,-13,11,-.4,0,'enc',bev=0);Y=np.arange(-13,11.1,2.4);arch=lambda r,k=28:[(-r,0)]+[(-r*cos(t),SP+r*sin(t)) for t in np.linspace(0,pi,k)]+[(r,0)]
    for y in Y:tube([Vector((x,y,z)) for x,z in arch(W)],.10,'white2',8);tube([Vector((x,y,z)) for x,z in arch(W-.75)[1:-1]],.045,'white2',6);[tube([(-(W-.05)*cos(t),y,SP+(W-.05)*sin(t)),(-(W-.75)*cos(t+.06),y,SP+(W-.75)*sin(t+.06))],.025,'white2',5) for t in np.linspace(.05,pi-.11,24)]
    for t in np.linspace(0,pi,19):tube([(-W*cos(t),-13,SP+W*sin(t)),(-W*cos(t),11,SP+W*sin(t))],.035,'white2',5)
    for z in(1.0,2.3,SP):[tube([(s*W,-13,z),(s*W,11,z)],.035,'white2',5) for s in(-1,1)]
    for t in np.linspace(pi/10,pi*9/10,9):tube([(-2.6*cos(t),11,SP+2.6*sin(t)),(-W*cos(t),11,SP+W*sin(t))],.05,'white2',6) # a fanlight, wide open to the Earth
    for r in(2.6,5.4):tube([(-r*cos(t),11,SP+r*sin(t)) for t in np.linspace(0,pi,30)],.055,'white2',7)
    tube([(-W,11,SP),(-3.0,11,SP)],.06,'white2',7);tube([(3.0,11,SP),(W,11,SP)],.06,'white2',7);tube([(-W,11,1.05),(W,11,1.05)],.05,'white2',7);[tube([(x,11,0),(x,11,1.05)],.018,'white2',5) for x in np.arange(-W,W+.1,.4)]
    wheel(Matrix.Translation((0,118,14))@Rx(13),116,6.0,120)
    for y in Y[1:]:[rivets([(s*(W-.11),y+d,z) for z in np.arange(.2,SP,.24) for d in(-.06,.06)]) for s in(-1,1)]
    for s in(-1,1):B_(I4,min(s*W,s*(W+.25)),max(s*W,s*(W+.25)),-13,11,-.4,.95,'hull',bev=0)
    for s in(-1,1):
        for y0,y1 in((-12,-1.6),(1.6,9.6)):B_(I4,min(s*4.6,s*7.8),max(s*4.6,s*7.8),y0,y1,0,.42,'white2',bev=.04);B_(I4,min(s*4.72,s*7.7),max(s*4.72,s*7.7),y0+.12,y1-.12,.40,.435,'soil',bev=0)
        for i,y in enumerate((-9.5,-6.4,-3.2,3.4,6.0,8.6)):palm(s*(6.3+.5*(i%2)),y,3.0+1.3*(i%3)*.7,14,2.1,i,.4)
        for i in range(34):y=nz_.uniform(-11.6,9.3);x=s*nz_.uniform(4.9,7.4);(abs(y)>1.9) and leafy(x,y,.4,9,nz_.uniform(.5,1.1),.10,.35,300+i,['leaf','leaf3','leaf2'][i%7%3])
    dinner('white2','white2',seat='wicker',wood='wicker');ppl((-2.5,-.7,'p3'),(1.3,4.4,'p1'),(2.0,4.5,'p5'));light((0,0,6),160,(1,.95,.85),1.5)
    EYE,AT,FV=(-.9,-7.2,2.0),(.1,4,3.15),88;EL=-4;XP=.35;SUNV=(-.55,-.10,.62);SUNE=4.6;SUNC=(1,.93,.80)
def liner():  # 3: the promenade deck of a great ocean liner
    global EYE,AT,FV,EL,XP,SUNV,SUNE,SUNC
    m=MATS['teak'];N=m.node_tree;w=N.nodes.new('ShaderNodeTexBrick');w.inputs['Color1'].default_value=(.46,.29,.16,1);w.inputs['Color2'].default_value=(.38,.23,.12,1);w.inputs['Mortar'].default_value=(.05,.035,.025,1);w.inputs['Brick Width'].default_value=5;w.inputs['Row Height'].default_value=.14;w.inputs['Mortar Size'].default_value=.007;w.inputs['Scale'].default_value=1;g=N.nodes.new('ShaderNodeNewGeometry');N.links.new(g.outputs['Position'],w.inputs['Vector']);N.links.new(w.outputs[0],N.nodes['Principled BSDF'].inputs['Base Color'])
    B_(I4,-26,26,-5,5.2,-.3,0,'teak',bev=0);B_(I4,-26,26,-5.3,-5,0,3.5,'white2',bev=0);B_(I4,-26,26,-5.3,2.6,3.45,3.6,'white2',bev=0)
    for x in np.arange(-25,26,1.6):B_(I4,x-.04,x+.04,-5,2.6,3.28,3.46,'white2',bev=0)
    for x in np.arange(-24,25,4.8):tube([(x,2.4,0),(x,2.4,3.4)],.055,'white2',10);tube([(x,2.4,2.7),(x,1.7,3.3)],.03,'white2',6)
    B_(I4,-26,26,-5.02,-4.96,.0,1.0,'smoked',bev=0);B_(I4,-26,26,-5.03,-4.93,1.0,1.06,'brass',bev=0)
    for x in np.arange(-24.5,25,2.4):M=Tr(x,-5,2.0)@Rx(-90);L_(M,[(.27,0),(.27,.06),(.35,.06),(.36,0)],'brass',28);L_(M,[(.27,.012),(0,.012)],'win',24)
    tube([(-26,5.0,1.08),(26,5.0,1.08)],.045,'teak' if 0 else 'smoked',8);[tube([(-26,5.0,z),(26,5.0,z)],.014,'white2',5) for z in(.25,.5,.75)];[tube([(x,5,0),(x,5,1.06)],.022,'white2',6) for x in np.arange(-26,26.1,1.2)]
    def deckchair(x,y,a,b):
        M=At(x,y,0,a);[put(tube([(s*.28,-.62,1.02),(s*.28,-.12,.36),(s*.28,.75,.30),(s*.28,1.05,.16)],.02,'smoked',6),M) for s in(-1,1)];[put(tube([(s*.28,-.35,0),(s*.28,.05,.62),(s*.28,.45,.60)],.018,'smoked',5),M) for s in(-1,1)];[put(tube([(s*.28,.75,.3),(s*.28,.62,0)],.018,'smoked',5),M) for s in(-1,1)]
        for i in range(9):t=i/8;B_(M@Tr(0,-.60+.48*t,1.0-.64*t),-.27,.27,-.02,.025,-.008,.008,'wicker',bev=0)
        put(slab([(-.26,-.1),(.26,-.1),(.27,.95),(-.27,.95)],.36,.41,b,.02,2),M@Rx(-3))
    for i,x in enumerate((-11.5,-10,-8.5,-7,-5.5,4.6,6.1,7.6,9.1,10.6,12.1)):deckchair(x,3.2,(-1)**i*2,['plaid','navy','plaid'][i%3])
    for x in np.arange(-24,25,4.8):  # the ribs of the hull, carried right over the promenade and down past the rail
        tube([Vector((x,y,z)) for y,z in spl([(2.4,3.6),(4.4,4.1),(6.0,3.2),(6.7,1.2),(6.4,-1.0),(5.2,-3.2)],5)],.12,'hull',8);rivets([Vector((x+d,y-.10,z-.05)) for y,z in spl([(2.4,3.6),(4.4,4.1),(6.0,3.2),(6.7,1.2),(6.4,-1.0)],7) for d in(-.08,.08)],r=.03)
    for y,z in((4.4,4.1),(6.7,1.2),(6.4,-1.0)):tube([(-26,y,z),(26,y,z)],.045,'hull',6)
    for x,k in((12,'p1'),(-10,'p3')):bullet(Tr(x,13,3.6)@Ry(82),.62,k);[tube([(x+d,6.1,3.4),(x+d,9,5.2),(x+d,13,5.0)],.09,'hull',7) for d in(-1.4,1.4)]
    dinner('smoked','ebony');[ (globe(x,-1.2,2.95,.11,top=3.45),light((x,-1.2,2.7),24,(1,.80,.55),.2)) for x in np.arange(-9.6,10,4.8)]
    ppl((-2.7,1.0,'p5'),(5.6,-1.5,'p2'),(2.6,4.4,'p7'),(3.4,4.45,'p4'));EYE,AT,FV=(-4.9,-3.9,1.95),(1.2,3.2,1.55),92;EL=-16;XP=.35;SUNV=(-.55,.62,.42);SUNE=4.8;SUNC=(1,.90,.74)
def shell():  # 4: Verne's projectile, 1865: a round tower of padded leather, a divan all the way round, gaslight, four lens windows
    global EYE,AT,FV,EL,XP
    R,n,k=5.6,360,64;wins=[(0,1.95,1.62),(78,1.95,.95),(-78,1.95,.95)];V=[];F=[]
    for j in range(k+1):
        for i in range(n):
            a=2*pi*i/n;z=.95+2.7*j/k;u=a*34/(2*pi);v=(z-.95)/.9;q=abs(sin(pi*(u+v)/1.0)*sin(pi*(u-v)/1.0))**.5;r=R-.10*q;V.append((*P(r,a),z))
    for j in range(k):
        for i in range(n):
            a=(i+.5)*360/n;z=.95+2.7*(j+.5)/k
            if any(math.hypot(rad((a-w+180)%360-180)*R,z-h)<r for w,h,r in wins):continue
            F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    reg(new('pad',V,F),'leather')
    for x,y,z,k in((-9,15,.5,'p1'),(10,17,1.5,'p3'),(1.5,30,-6.0,'p6')):bullet(Tr(x,y,z)@Rx(-62)@Ry(x*2.2),1.0,k)
    for w,h,r in wins:
        M=Matrix.Translation(Vector((*P(R-.02,rad(w)),h)))@Rz(-w)@Rx(90);L_(M,fillet([(r-.06,-.4),(r-.03,.42),(r+.14,.46),(r+.22,.36),(r+.22,-.1)],.03),'brass',56);[L_(M@Tr((r+.09)*cos(t),(r+.09)*sin(t),.45),[(.04,0),(.032,.03),(0,.035)],'brass',8) for t in np.linspace(0,2*pi,17)[:-1]]
        [put(tube([(-(r+.0),0,-.02),((r+.0),0,-.02)],.022,'brass',6),M@Rz(q)) for q in((0,90) if w else ())]
    slab(ring_o(R+.1),-.3,0,'ebony',0);slab(ring_o(3.9),0,.014,'plaid',0);slab(ring_o(3.65),0,.018,'navy',0)
    arc(R-.95,R,0,2*pi-.001,0,.26,'ebony',.02,n=90,cap=False);arc(R-1.0,R-.05,0,2*pi-.001,.26,.46,'leather',.07,n=90,cap=False,seg=3);arc(R-.30,R,0,2*pi-.001,.46,.98,'leather',.08,n=90,cap=False,seg=3)
    arc(R-.16,R+.05,0,2*pi-.001,3.62,3.80,'ebony',.02,n=90,cap=False);arc(R-.18,R-.14,0,2*pi-.001,3.69,3.73,'brass',0,n=90,cap=False)
    lathe(spl([(R,3.78),(R-.35,4.9),(R-1.7,6.1),(2.0,6.8),(.0,7.0)],6),'smoked',n=80);[tube([Vector((*P(r-.03,2*pi*i/16),z-.03)) for r,z in spl([(R,3.78),(R-.35,4.9),(R-1.7,6.1),(2.0,6.8),(.2,7.0)],3)],.05,'brass',6) for i in range(16)]
    tube([(0,0,6.9),(0,0,3.5)],.03,'brass',8);lathe(spl([(.03,0),(.16,.1),(.05,.3),(.03,.4)],4),'brass',(0,0,3.35),n=18)
    for i in range(6):a=2*pi*(i+.5)/6;x,y=P(1.05,a);tube([(0,0,3.55),(x*.5,y*.5,3.32),(x*.95,y*.95,3.38),(x,y,3.55)],.016,'brass',6);globe(x,y,3.68,.11)
    light((0,0,3.2),260,(1,.70,.40),.6)
    for a in(38,-38,130,-130):x,y=P(R-.25,rad(a));globe(x,y,2.55,.10);light((*P(R-.7,rad(a)),2.5),13,(1,.66,.35),.3)
    dinner('ebony','ebony',seat='leather');ppl((-2.6,1.3,'p2'),(2.7,1.8,'p4'));EYE,AT,FV=(-.55,-3.7,2.0),(.05,3,1.92),86;EL=-15;XP=1.15
def observatory():  # 5: a great telescope, pointed the wrong way
    global EYE,AT,FV,EL,XP
    R=9.2;V=[];F=[];na,ne=144,36;H0=2.6
    for j in range(ne+1):
        for i in range(na):e=pi/2*j/ne;a=2*pi*i/na;V.append((R*sin(a)*cos(e),R*cos(a)*cos(e),H0+R*sin(e)*.92))
    sl=3.0
    for j in range(ne):
        for i in range(na):
            q=(j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i);c=[sum(V[k][d] for k in q)/4 for d in(0,1,2)]
            if abs(c[0])<sl and c[1]>-.6:continue
            F.append(q)
    reg(new('dome',V,F),'greent')
    for i in range(24):
        a=2*pi*i/24
        if abs(R*sin(a))<sl and cos(a)>0:continue
        tube([Vector((R*.985*sin(a)*cos(e),R*.985*cos(a)*cos(e),H0+R*.985*sin(e)*.92)) for e in np.linspace(0,1.45,16)],.06,'iron',6)
    for e in(.42,.85):[tube([Vector((R*.98*sin(a)*cos(e),R*.98*cos(a)*cos(e),H0+R*.98*sin(e)*.92)) for a in np.linspace(math.asin(min(1,sl/(R*cos(e)))),2*pi-math.asin(min(1,sl/(R*cos(e)))),60)],.05,'iron',6)]
    for s in(-1,1):tube([Vector((s*sl,sqrt_(R*R*cos(e)**2-sl*sl) if R*cos(e)>sl else 0,H0+R*sin(e)*.92)) for e in np.linspace(0,1.22,24)],.13,'brass',8)
    a0=math.degrees(math.asin(sl/R));arc(R-.1,R+.3,rad(a0),rad(360-a0),0,H0+.05,'smoked',.0,n=90,cap=False);arc(R-.22,R+.05,rad(a0),rad(360-a0),H0-.15,H0+.12,'brass',.02,n=90,cap=False)
    for i in range(40):
        a=a0+4+(360-2*a0-8)*i/39;M=ND_(a,R-.12);B_(M,-.03,.03,-.03,.03,0,H0-.15,'ebony',bev=0)
    slab(ring_o(R+.3),-.4,0,'ebony',0);[arc(r-.03,r+.03,0,2*pi-.001,-.01,.006,'brass',0,n=80,cap=False) for r in(3.4,6.9)];tube([(-sl,R*.945,1.05),(sl,R*.945,1.05)],.04,'brass',8);[tube([(x,R*.945,0),(x,R*.945,1.05)],.02,'brass',6) for x in np.arange(-3,3.1,.6)]
    A,B=Vector((3.55,-3.1,1.55)),Vector((1.7,26,4.0));dv=(B-A).normalized();Tm=Matrix.Translation(A)@dv.to_track_quat('Z','Y').to_matrix().to_4x4();ln=(B-A).length
    L_(Tm,[(0,0),(.045,0),(.045,.25),(.10,.27),(.10,.62),(.22,.68),(.22,1.6),(.34,1.75),(.34,5.4),(.46,5.6),(.46,10),(.95,12),(.95,ln-.9),(1.15,ln-.7),(1.15,ln),(1.0,ln),(1.0,ln-.3)],'brass',40);[L_(Tm@Tr(0,0,z),[(r,-.05),(r+.05,-.04),(r+.05,.04),(r,.05)],'ebony',36) for z,r in((1.7,.33),(3.4,.34),(5.5,.46),(8.2,.46),(11,.46))]
    p=A+dv*4.6;lathe(fillet([(0,0),(.95,0),(.90,.25),(.42,.45),(.30,1.3),(.34,p.z-.55),(0,p.z-.5)],.05),'iron',(p.x,p.y,0),n=28);L_(Matrix.Translation(p)@Ry(90),[(0,-.62),(.24,-.62),(.24,.62),(0,.62)],'iron',24);L_(Matrix.Translation(p)@Ry(90)@Tr(0,0,-.95),[(.0,-.03),(.72,-.03),(.72,.03),(.62,.03),(.62,0),(0,0)],'brass',44)
    for i in range(4):B_(At(3.65,-3.75,0),-.38,.38,-.55+.0,-.55+.28*(4-i),.18*i,.18*(i+1),'smoked',bev=.01)
    dinner('ebony','iron',seat='leatherg') if 0 else None;k=len(bpy.data.objects);old=set(bpy.data.objects);dinner('ebony','iron',seat='leatherg')
    for o in bpy.data.objects:
        if o not in old:o.matrix_world=Tr(-1.7,.1,0)@o.matrix_world
    person(3.55,-3.75,0,'p4',.54);ppl((-4.5,.9,'p6'),(.9,2.6,'p2'))
    for a in(-60,-105,-150,60,105,150):x,y=P(R-.35,rad(a));globe(x,y,2.0,.11);light((*P(R-.8,rad(a)),2.0),60,(1,.70,.40),.25)
    globe(-1.7,.1,3.1,.16,top=9.5);light((-1.7,.1,2.8),90,(1,.72,.42),.3);EYE,AT,FV=(-.9,-7.3,2.25),(.35,3,2.75),88;EL=-6;XP=1.6
sqrt_=lambda x:math.sqrt(max(0,x));ND_=lambda a,r:Matrix.Translation(Vector((*P(r,rad(a)),0)))@Rz(-a)
def ball(c,R,seed,frac=.35):  # one of the many-sided steel balls, from outside
    na,els=16,[-82,-66,-46,-24,0,24,46,66,82];q=np.random.default_rng(seed);pt=lambda i,j:c+R*Vector((sin(2*pi*(i-.5)/na)*cos(rad(els[j])),cos(2*pi*(i-.5)/na)*cos(rad(els[j])),sin(rad(els[j]))))
    V=[];F={'blind':[],'win':[]}
    for i in range(na):
        for j in range(8):
            a,b,d,e=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1);t=q.random();t=1. if t>frac else q.choice([0,.3,.6]);tube([a,b],R*.012,'brass',5);tube([a,e],R*.014,'steelb',5);k=len(V);m0,m1=e.lerp(a,t),d.lerp(b,t);V+=[a,b,m1,m0,d,e]
            if t<1:F['win'].append((k,k+1,k+2,k+3))
            if t>0:F['blind'].append((k+3,k+2,k+4,k+5))
    for m,f in F.items():reg(new('ball',V,f),m,smooth=False)
    for s in(-1,1):o=lathe([(0,0),(R*.16,0),(R*.13,R*.05),(0,R*.06)],'brass',n=24);o.matrix_world=Matrix.Translation(c+Vector((0,0,s*R*.985)))@Matrix.Scale(s,4)
def blinds():  # 6: Wells, 1901: a many-sided steel ball with a roller blind on every side. Open one, and that is where you fall
    global EYE,AT,FV,EL,XP
    R,na=7.4,16;els=[-24,0,24,46,66,82];c=Vector((0,0,2.4));pt=lambda i,j:c+R*Vector((sin(2*pi*(i-.5)/na)*cos(rad(els[j])),cos(2*pi*(i-.5)/na)*cos(rad(els[j])),sin(rad(els[j]))))
    for i in range(na):
        for j in range(len(els)-1):
            a,b,d,e=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1);tube([a,b],.075,'brass',7);tube([a,e],.095,'steelb',8)
            f=min(i,na-i);open_=1. if f<=2 and j<=2 else (.62 if f==3 and j<=1 else (.35 if (i*5+j*3)%7==0 and j>0 else 0))
            L=max(2,round(20*(1-open_)))if open_<1 else 1;H=(e-a).length;inn=(c-(a+b+d+e)/4).normalized()
            for k in range(L):
                t0,t1=1-(k+1)/20,1-k/20;q0,q1=a.lerp(e,t0),b.lerp(d,t0);q2,q3=b.lerp(d,t1),a.lerp(e,t1);w=inn*.05;reg(new('sl',[q0+w,q1+w,q2-w*.2,q3-w*.2],[(0,1,2,3)]),'blind',smooth=False)
            m0,m1=a.lerp(e,.97)+inn*.14,b.lerp(d,.97)+inn*.14
            if j<4:tube([m0,m1],.085,'blind',8)
            if open_ and f<4:s_=a.lerp(b,.5).lerp(e.lerp(d,.5),.97)+inn*.2;tube([s_,s_-Vector((0,0,.75))],.006,'brass',4);L_(Matrix.Translation(s_-Vector((0,0,.80))),[(0,0),(.03,.01),(.02,.05),(0,.06)],'brass',8)
    for x,y,z,q in((-17,34,-5,6),(20,40,-2,7)):ball(Vector((x,y,z)),q,10+int(q))
    RF=R*cos(rad(19));slab(ring_o(RF),-.3,0,'smoked',0);slab(ring_o(3.7),0,.014,'navy',0);slab(ring_o(3.4),0,.018,'plaid',0)
    dinner('smoked','ebony',seat='leatherg')
    def arm(x,y,a,m):  # an old club armchair
        M=At(x,y,0,a);B_(M,-.42,.42,-.40,.42,.12,.42,m,bev=.07,seg=3);B_(M,-.44,.44,-.50,-.28,.12,1.02,m,bev=.10,seg=3);[B_(M,min(s*.36,s*.54),max(s*.36,s*.54),-.46,.40,.12,.66,m,bev=.085,seg=3) for s in(-1,1)];[L_(M@Tr(s*.4,t*.36,0),[(0,0),(.03,0),(.04,.13),(0,.13)],'ebony',8) for s in(-1,1) for t in(-1,1)]
    for x,y,a in((-4.6,2.7,-38),(-3.4,4.2,-16),(4.5,2.8,38),(3.3,4.3,18)):arm(x,y,a,'leather')
    for x,y in((-4.4,4.0),(4.3,4.2)):lathe(fillet([(0,0),(.18,0),(.03,.05),(.03,.5),(.26,.52),(.26,.55),(0,.55)],.01),'ebony',(x,y,0),n=20);globe(x,y,.74,.09);light((x,y,.95),24,(1,.72,.42),.15)
    for a in range(0,360,60):x,y=P(1.3,rad(a));globe(x,y,4.3,.11,top=None);tube([(0,0,4.75),(x,y,4.42)],.014,'brass',5)
    tube([(0,0,4.7),(0,0,9.6)],.03,'brass',7);light((0,0,4.0),330,(1,.74,.46),.7);ppl((-2.7,-.9,'p7'),(2.6,2.5,'p3'),(.3,4.9,'p4'));EYE,AT,FV=(.9,-5.7,2.0),(-.1,3,2.1),92;EL=-9;XP=1.05
def secession():  # 7: Vienna, about 1900: a white villa with gold leaf and small black squares
    global EYE,AT,FV,EL,XP,SUNV,SUNE,SUNC
    W,D0,D1,H=8.6,-8.6,5.0,5.0;B_(I4,-W-3,W+3,D0,D1+7,-.4,0,'pale',bev=0)
    B_(I4,-W-.5,-W,D0,D1,0,H,'white2',bev=0);B_(I4,W,W+.5,D0,D1,0,H,'white2',bev=0)
    for x0,x1 in((-W-.5,-W+.9),(-3.35,-2.55),(2.55,3.35),(W-.9,W+.5)):B_(I4,x0,x1,D1-.69,D1,0,H-1.0,'white2',bev=0)
    B_(I4,-W-.5,W+.5,D1-.7,D1,H-1.0,H+.9,'white2',bev=0);o=slab([(-W-.5,D0),(W+.5,D0),(W+.5,D1),(-W-.5,D1)],H,H+.35,'white2',0,hole=[(-2.7,-2.7),(2.7,-2.7),(2.7,2.7),(-2.7,2.7)])
    sq_=lambda M,s,m,t=.012:B_(M,-s/2,s/2,-s/2,s/2,0,t,m,bev=0);G=Tr(0,D1-.7,0)@Rx(90)
    for i in range(61):x=-W+.15+i*(2*W-.3)/60;[sq_(G@Tr(x,H-.22-.24*r,0),.12,'blackl' if (i+r)%2 else 'goldl') for r in range(2)]
    for x in(-8.15,-2.95,2.95,8.15):  # gold on the piers
        for r in range(13):[sq_(G@Tr(x+(k-1)*.17,3.55-.17*r,0),.10,'goldl') for k in range(3) if (r<5 or k==1) and not(r%4==3 and k!=1)]
    for s in(-1,1):
        M=Matrix.Translation((s*W,0,0))@Rz(-s*90)@Rx(90)
        for i in range(52):[sq_(M@Tr(-s*(D0+.2+i*.262),H-.22-.24*r,0),.12,'blackl' if (i+r)%2 else 'goldl') for r in range(2)]
        for y in(-6.2,-3.1,0,3.1):M2=M@Tr(-s*y,1.95,0);B_(M2,-.95,.95,-1.45,1.3,0,.03,'blackl',bev=0);B_(M2,-.90,.90,-1.40,1.25,.03,.045,'greent',bev=0);[sq_(M2@Tr((k-2)*.2,1.02,.045),.10,'goldl') for k in range(5)]
    for i in range(33):
        for r in range(2):
            for s in(-1,1):t=-4.0+i*.25;q=3.75+r*.25;B_(I4,t-.125,t+.125,s*q-.125,s*q+.125,0,.006,'blackl' if (i+r)%2 else 'white2',bev=0);B_(I4,s*q-.125,s*q+.125,t-.125,t+.125,0,.006,'blackl' if (i+r)%2 else 'white2',bev=0)
    V=[];F=[];r_=np.random.default_rng(4);Rl=2.75  # the dome: nothing but gilded leaves
    for i in range(2300):
        a=r_.uniform(0,2*pi);e=math.asin(r_.uniform(.02,1));d=Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)));p=Vector((0,0,H+.3))+d*Rl*r_.uniform(.96,1.04);u=d.cross(Vector((r_.normal(),r_.normal(),r_.normal()))).normalized();v=(d.cross(u)+d*r_.normal(0,.35)).normalized();l,w=.19,.058;b=len(V);V+=[p-u*l,p+v*w,p+u*l,p-v*w];F.append((b,b+1,b+2,b+3))
    reg(new('leaves',V,F),'goldl',smooth=False);[tube([Vector((sin(a)*cos(e)*Rl,cos(a)*cos(e)*Rl,H+.3+sin(e)*Rl)) for e in np.linspace(0,pi/2,10)],.03,'goldl',5) for a in np.linspace(0,2*pi,13)[:-1]]
    pr=[(-W-3,D0),(W+3,D0),(W+3,8),(W*.7,14),(2.2,19.5),(0,21),(-2.2,19.5),(-W*.7,14),(-W-3,8)];slab(pr,-3.5,-.02,'hull',0);slab([(x*1.02,y*1.01+.1) for x,y in pr],-.5,-.25,'goldl',0)  # the villa stands on the foredeck of an iron ship
    ed=[(W+2.7,D1),(W+2.7,7.9),(W*.68,13.6),(2.0,19),(0,20.4),(-2.0,19),(-W*.68,13.6),(-W-2.7,7.9),(-W-2.7,D1)];tube([Vector((x,y,1.05)) for x,y in ed],.05,'goldl',7);[tube([Vector((*a,0)).lerp(Vector((*b,0)),k/8),Vector((*a,1.05)).lerp(Vector((*b,1.05)),k/8)],.028,'hull',5) for a,b in zip(ed,ed[1:]) for k in range(8)]
    [rivets([Vector((*a,-.8-d)).lerp(Vector((*b,-.8-d)),k/30)*1.004 for a,b in zip(pr[2:],pr[3:]) for k in range(30) for d in(0,.9)],r=.07)]
    for s in(-1,1):tube([(s*4.8,12.2,0),(s*4.8,12.2,1.6),(s*4.8,12.9,2.1)],.42,'white2',14);B_(I4,s*3.2-.5,s*3.2+.5,14.6,15.6,0,.5,'hull',bev=.08)
    tube([(0,18.4,0),(0,18.4,6.5)],lambda t:.12-.07*t,'goldl',8)
    for s in(-1,1):  # terrace: clipped laurels and a square pool
        for y in(6.4,9.4):
            for x in(3.0,7.6):B_(I4,s*x-.36,s*x+.36,y-.36,y+.36,0,.72,'white2',bev=0);[sq_(Tr(s*x+(k-1)*.18,y-.36,.52)@Rx(90),.10,'goldl') for k in range(3)];tube([(s*x,y,.7),(s*x,y,1.75)],.04,'bark',6);o=lathe([(sin(t)*.62,-cos(t)*.62) for t in np.linspace(0,pi,11)],'leaf',(s*x,y,2.2),n=16)
    B_(I4,-1.7,1.7,6.2,10.8,-.02,.10,'white2',bev=0);B_(I4,-1.5,1.5,6.4,10.6,.0,.112,'pooll',bev=0)
    dinner('blackl','white2',legs='sq',seat=None)
    for x,y,a in((-1.0,-2.45,0),(1.0,-2.45,0),(-2.6,.35,-90),(2.6,-.55,90),(2.6,.75,90),(-.85,2.45,180),(.85,2.45,180)):
        M=At(x,y,0,a);B_(M,-.25,.25,-.25,.25,.36,.46,'blackl',bev=.01,seg=1);[B_(M,s*.23-.025,s*.23+.025,t*.23-.025,t*.23+.025,0,(1.02 if t<0 else .37),'white2',bev=0) for s in(-1,1) for t in(-1,1)];B_(M,-.25,.25,-.25,-.21,.96,1.04,'white2',bev=0);[B_(M,-.21+.105*k-.015,-.21+.105*k+.015,-.24,-.22,.46,.97,'white2',bev=0) for k in range(1,4)]
    ppl((-2.6,1.7,'p5'),(.1,5.6,'p4'),(5.6,1.8,'p1'));light((0,-3,3.8),120,(1,.90,.74),.9);light((0,0,6.2),60,(1,.82,.5),.8);EYE,AT,FV=(-1.1,-7.3,2.05),(.1,3,2.45),88;EL=-10;XP=.45;SUNV=(-.60,.45,.50);SUNE=4.8;SUNC=(1,.90,.74)
# ---------------------------------------------------------------- from outside
def cam(e,a,f,el,xp,sun=(-.70,-.42,.52),se=4.4,sc=(1,.93,.82)):
    global EYE,AT,FV,EL,XP,SUNV,SUNE,SUNC
    EYE,AT,FV,EL,XP,SUNV,SUNE,SUNC=e,a,f,el,xp,sun,se,sc
def stick(p,m,s=1.):o=lathe([(0,0),(.22,0),(.2,1.1),(.1,1.4),(.13,1.6),(0,1.75)],m,n=8);o.matrix_world=Matrix.Translation(p)@Matrix.Scale(s,4)
def x_brick():
    bricks('brk',(.62,.30,.19),(.42,.17,.10),(.66,.58,.48),(.62,.22));R=15;c=Vector();q=[(a,e,s) for e,s,n in((-30,13,6),(6,15,7),(38,12,5)) for a in[180+i*360/n+(e>0)*18 for i in range(n)]];dome_(R,c,q,'brk',240,120)
    for a,e,s in q:
        hoop(R,c,a,e,s,.38,'trav',36);d=Vector((sin(rad(a))*cos(rad(e)),cos(rad(a))*cos(rad(e)),sin(rad(e))));q_=R*sin(rad(s))*1.12;o=lathe([(sin(t)*q_,-cos(t)*q_*1.15) for t in np.linspace(0,pi/2,14)],'trav',n=36);p=c+d*R*cos(rad(s));o.matrix_world=Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4();o=p-d*q_*.45-Vector((0,0,q_*.62));light(p-d*q_*.3+Vector((0,0,q_*.4)),150,(1,.66,.34),.4)
        if e<20 and e>-20:put(lathe([(0,0),(q_*.62,0)],'teak',n=24),Matrix.Translation(o));stick(o+Vector((.5,0,0)),'p%d'%(1+int(a)%7),1.);stick(o+Vector((-.7,.3,0)),'p%d'%(1+int(a+3)%7),1.)
    for i in range(26):
        a,e=nz_.uniform(0,360),nz_.uniform(60,88);d=Vector((sin(rad(a))*cos(rad(e)),cos(rad(a))*cos(rad(e)),sin(rad(e))))
        p=c+d*R
        if i%3:k=len(OBJ);palm(0,0,2.6,9,1.7,i);[setattr(o,'matrix_world',Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@o.matrix_world) for o in OBJ[k:]]
        else:stick(p,'p%d'%(1+i%7),1.1)
    for i,(x,y) in enumerate(((-2.2,-4.2),(2.6,-3.6))):B_(Tr(x,y,14.0),-1.5,1.5,-1.1,1.1,0,2.0,'white2',bev=0);L_(Tr(x,y,16)@Matrix.Rotation(pi/4,4,'Z'),[(1.9,0),(0,1.1)],'hullr',4)
    cam((-21,-68,17),(6,0,1.6),50,-24,.55)
def x_garden():
    wheel(Rx(-6)@Ry(9),27,4.2,132);cam((-28,-80,32),(5,0,-1.5),50,-26,.45)
def x_liner():
    prof=spl([(0,-34),(.7,-31),(2.6,-24),(4.4,-14),(5.0,0),(4.9,12),(4.0,21),(2.4,26),(.0,27.5)],5);H=Ry(90)@Rz(0);L_(H,prof,'hull',48);L_(H,[(r*1.012,z) for r,z in prof[3:-3] if z<-22],'goldl',48)
    rr=lambda x:float(np.interp(x,[z for _,z in prof],[r for r,_ in prof]))
    for z0,m in((-2.6,'hullr'),):[tube([(x,-sqrt_(rr(x)**2-z0*z0)-.02,z0) for x in np.linspace(-20,20,30)],.12,'goldl',6)]
    for row,z in enumerate((-1.6,-.3)):
        for x in np.arange(-24,23,1.25):
            q=sqrt_(rr(x)**2-z*z);M=Tr(x,-q,z)@Rx(90+0);L_(M,[(.24,0),(.24,.10),(.34,.10),(.34,-.1)],'brass',12);L_(M,[(.24,.05),(0,.05)],'win',12)
    for x0,x1,z0,z1,hw,m in((-20,19,1.6,4.4,4.75,'white2'),(-15,15,4.4,6.6,3.6,'white2'),(-10,9,6.6,8.4,2.5,'white2')):
        B_(I4,x0,x1,-hw+.9,hw-.9,z0,z1,m,bev=.1);B_(I4,x0-.4,x1+.4,-hw-.1,hw+.1,z1-.22,z1,m,bev=.06);B_(I4,x0-.2,x1+.2,-hw,hw,z0-.2,z0,'teak',bev=0);[tube([(x,-hw,z0),(x,-hw,z1)],.06,'white2',5) for x in np.arange(x0,x1+.1,1.3)];tube([(x0,-hw,z0+.6),(x1,-hw,z0+.6)],.04,'goldl',5);B_(I4,x0+.8,x1-.8,-hw+.86,-hw+.89,z0+.7,z1-.7,'win',bev=0)
    for x in(-7,0,7):tube([(x,0,8),(x+1.7,0,14.5)],1.15,'goldl',22);tube([(x+1.45,0,13.4),(x+1.72,0,14.6)],1.19,'hull',22)
    L_(Tr(-13.5,0,6.5),[(2.3,0),(2.3,.8),(2.0,1.9),(1.2,2.7),(0,3.0)],'goldl',28)
    for s in(-1,1):tube([(-20,s*4,-3.4),(-10,s*7.2,-6.2),(16,s*7.2,-6.2),(22,s*3.2,-3)],.9,'hull',12);[tube([(x,s*3.6,-3),(x,s*7.2,-6.2)],.18,'hull',6) for x in np.arange(-9,16,4)]
    for a in range(0,360,45):t=rad(a);tube([(24,1.6*cos(t),1.6*sin(t)),(29.5,2.7*cos(t),2.7*sin(t))],.62,'brass',12);L_(Tr(29.55,2.75*cos(t),2.75*sin(t))@Ry(90),[(.5,0),(0,0)],'gas',12)
    cam((-36,-63,18.5),(0,0,2),58,-22,.45)
def x_shell():
    L_(I4,spl([(0,-15),(.9,-13),(1.5,-9),(2.7,-6),(3.2,-1),(3.2,3),(2.4,7),(1.6,9),(.9,12),(0,17)],4),'hull',40)
    for z in(-1.2,.6,2.4):
        for i in range(18):a=2*pi*i/18;M=Tr(3.2*cos(a),3.2*sin(a),z)@Rz(math.degrees(a))@Ry(90);L_(M,[(.26,0),(.26,.10),(.37,.10),(.37,-.05)],'brass',14);L_(M,[(.26,.05),(0,.05)],'win',14)
    L_(I4,[(3.2,-3.0),(7.2,-3.0),(7.4,-2.8),(7.2,-2.6),(3.2,-2.6)],'smoked',56);L_(I4,[(7.35,-2.0),(7.42,-1.94),(7.35,-1.88)],'brass',56);[tube([(7.35*cos(t),7.35*sin(t),-2.7),(7.35*cos(t),7.35*sin(t),-1.94)],.04,'brass',5) for t in np.linspace(0,2*pi,57)]
    L_(I4,[(2.6,6.2),(3.4,6.5),(3.4,6.8),(2.6,7.0)],'goldl',36)
    for i in range(7):  # one shell for each power, moored nose outwards
        a=360*i/7-90+10;M=Rz(a)@Tr(11.2,0,-1.6)@Ry(82);bullet(M,1.05,'p%d'%(i+1));tube([Rz(a)@Vector((3,0,-1.3)),Rz(a)@Vector((8.4,0,-1.55))],.72,'leather',12);[tube([Rz(a)@Vector((x,.78*cos(t),-1.4+.78*sin(t))) for t in np.linspace(0,2*pi,13)],.07,'brass',5) for x in np.arange(3.6,8.2,.6)]
    cam((-16,-50,15),(3,0,1.6),56,-23,1.15,se=2.0,sc=(.75,.82,1));light((-14,-22,14),2600,(1,.80,.6),3)
def x_observatory():
    d=Vector((.10,.93,-.10)).normalized();M=Rz(58)@Rx(-84)
    L_(M,[(0,-6),(2.6,-6),(2.6,9),(3.3,11),(3.3,24),(4.4,27),(4.4,46),(5.0,46.5),(5.0,49),(4.2,49),(4.1,40)],'goldl',56);L_(M,[(4.1,46),(0,46)],'blackw',40)
    for z,r in((-5.6,2.6),(0,2.6),(8.6,2.6),(12,3.3),(18,3.3),(23.5,3.3),(28,4.4),(34,4.4),(40,4.4),(45.5,4.4)):L_(M,[(r,-.35),(r+.35,-.3),(r+.35,.3),(r,.35)],'hull',56)
    for i in range(10):
        a=2*pi*i/10;[tube([M@Vector((5.6*cos(a+k*.0),5.6*sin(a),z)) for z in(2,26)],.10,'hull',5) for k in(0,)];[tube([M@Vector((5.6*cos(a),5.6*sin(a),z)),M@Vector((5.6*cos(a+.628),5.6*sin(a+.628),z+4))],.07,'hull',4) for z in range(2,26,4)]
    for z in range(2,27,4):put(tube([(5.6*cos(t),5.6*sin(t),z) for t in np.linspace(0,2*pi,31)],.09,'hull',5),M)
    D=Matrix.Translation(M@Vector((0,0,-9)));L_(D,fillet([(0,-5.5),(2.0,-5.2),(5.6,-3.0),(7.6,-1.2),(7.6,2.2),(7.9,2.3),(7.9,2.7),(7.4,2.7)],.2),'hull',60);L_(D,[(7.4*cos(e),2.7+7.2*sin(e)) for e in np.linspace(0,pi/2,16)],'greent',60);[tube([D@Vector((7.45*cos(e)*cos(a),7.45*cos(e)*sin(a),2.7+7.25*sin(e))) for e in np.linspace(0,1.5,12)],.09,'goldl',5) for a in np.linspace(0,2*pi,25)[:-1]]
    for z in(-.4,1.0):
        for i in range(40):a=2*pi*i/40;Q=D@Rz(math.degrees(a))@Tr(7.6,0,z)@Ry(90);L_(Q,[(.33,.05),(0,.05)],'win',12);L_(Q,[(.33,0),(.33,.12),(.45,.12),(.45,0)],'brass',12)
    L_(D,[(7.6,-1.3),(9.6,-1.3),(9.7,-1.1),(7.6,-1.0)],'smoked',60);L_(D,[(9.6,-.2),(9.68,-.12),(9.6,-.04)],'brass',60);[tube([D@Vector((9.6*cos(t),9.6*sin(t),-1.1)),D@Vector((9.6*cos(t),9.6*sin(t),-.1))],.05,'brass',4) for t in np.linspace(0,2*pi,61)]
    cam((-36,-74,22),(-10,4,-1),58,-22,1.2,se=2.2,sc=(.75,.82,1));light((-26,-24,20),7000,(1,.78,.55),4)
def x_blinds():
    ball(Vector((0,0,0)),9,3,.45);ball(Vector((-17,9,3.5)),5.4,5,.4);ball(Vector((17,7,-3)),6.2,8,.4)
    for a,b in(((-8,3,1.2),(-12.6,6.8,2.8)),((8,2.6,-1.2),(11.6,5,-2.2))):tube([a,b],1.05,'hull',14);[tube([Vector(a).lerp(Vector(b),t)+Vector((0,1.12*cos(q),1.12*sin(q))) for q in np.linspace(0,2*pi,13)],.08,'brass',5) for t in np.linspace(0,1,6)]
    cam((-15,-46,12),(3,2,-.2),56,-20,1.15,se=1.8,sc=(.75,.82,1));light((-14,-20,14),2200,(1,.82,.62),3)
def x_secession():
    k=64;o=lathe(spl([(0,-11),(4,-10.4),(9,-8),(13.4,-4),(15,0),(15,.6),(14.4,.62)],5),'hull',n=k);o.matrix_world=Matrix.Diagonal((1.75,.82,1,1));S2=Matrix.Diagonal((1.75,.82,1,1))
    for z,r in((-.5,15.03),(-4,13.5),(-8,9.1)):put(lathe([(r,-.16),(r+.14,-.1),(r+.14,.1),(r,.16)],'goldl' if z>-1 else 'hullr',(0,0,z),n=k),S2)
    for z,r in((-2.2,14.4),(-5.6,11.8)):
        for i in range(56):a=2*pi*i/56;p=S2@Vector((r*cos(a),r*sin(a),z));L_(Matrix.Translation(p)@Vector((cos(a)/1.75,sin(a)/.82,-.35)).to_track_quat('Z','Y').to_matrix().to_4x4(),[(.34,.10),(0,.10)],'win' if z>-3 else 'gas',10)
    for i in range(10):x=-13+26*i/9;tube([(x,-2.2,-9.3),(x,-2.2,-12.4-.5*(i%2))],.42,'hull',10);L_(Tr(x,-2.2,-12.45-.5*(i%2)),[(.36,0),(0,0)],'gas',10)
    put(lathe([(14.4,.5),(0,.5)],'lawn',n=k),S2);tube([S2@Vector((14.7*cos(t),14.7*sin(t),1.5)) for t in np.linspace(0,2*pi,97)],.07,'goldl',5);[tube([S2@Vector((14.7*cos(t),14.7*sin(t),.6)),S2@Vector((14.7*cos(t),14.7*sin(t),1.5))],.05,'white2',4) for t in np.linspace(0,2*pi,97)]
    slab(sq(17,5.2,3,60),.5,.62,'pale',0)
    def block(x,w,d,h,y=0):
        B_(Tr(x,y,.6),-w,w,-d,d,0,h,'white2',bev=0);B_(Tr(x,y,.6),-w-.25,w+.25,-d-.25,d+.25,h-.05,h+.3,'white2',bev=0);n=int(w/.8)
        for i in range(n):q=-w+w/n*(2*i+1);B_(Tr(x+q,y-d,.6),-.42,.42,-.05,.02,.5,h-1.1,'win',bev=0);[B_(Tr(x+q+(j-1)*.3,y-d,.6+h-.6),-.1,.1,-.06,.0,-.1,.1,'goldl',bev=0) for j in range(3)]
    block(0,5.2,3.6,5.6);block(-9.6,4,2.6,3.6);block(9.6,4,2.6,3.6);block(-16.6,2,1.8,5.6);block(16.6,2,1.8,5.6)
    V=[];F=[];r_=np.random.default_rng(4)
    for i in range(1900):
        a=r_.uniform(0,2*pi);e=math.asin(r_.uniform(-.1,1));dd=Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)));p=Vector((0,0,6.7))+dd*2.9*r_.uniform(.95,1.04);u=dd.cross(Vector((r_.normal(),r_.normal(),r_.normal()))).normalized();v=(dd.cross(u)+dd*r_.normal(0,.35)).normalized();b=len(V);V+=[p-u*.28,p+v*.09,p+u*.28,p-v*.09];F.append((b,b+1,b+2,b+3))
    reg(new('leaves',V,F),'goldl',smooth=False);lathe([(sin(t)*2.6,-cos(t)*2.6) for t in np.linspace(0,pi,14)],'brass',(0,0,6.7),n=28)
    for i in range(70):
        a=nz_.uniform(0,2*pi);q=nz_.uniform(.3,.93)*14.4;p=S2@Vector((q*cos(a),q*sin(a),.5))
        if abs(p.y)<5.4 and abs(p.x)<19.5:continue
        cypress(p.x,p.y,.5,nz_.uniform(2.6,4.4),.42,i,8) if i%2 else L_(Matrix.Translation(p),[(0,.6),(.9,1.0),(1.15,1.7),(.8,2.4),(0,2.8)],'leaf3',9)
    B_(I4,-6,6,-9.3,-6.9,.5,.66,'white2',bev=0);B_(I4,-5.7,5.7,-9.0,-7.2,.6,.70,'pooll',bev=0);[stick(Vector((x,-6.3,.6)),m,.9) for x,m in((-3,'p1'),(-2.2,'p4'),(3.6,'p2'),(8,'p6'))]
    cam((-27,-62,17),(4,0,-1.5),52,-22,.42)
{k:v for k,v in globals().items() if callable(v)}[TK]()
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();print(TK,'TRIANGLES',sum(len(p.vertices)-2 for o in OBJ for p in o.evaluated_get(dg).data.polygons))
exec(compile(_k[_k.index("SC='take';t_="):].replace('t_%s.png','p_%s.png'),'tail','exec'))
