# Plan 1, "balcony in the middle": today's airship, its glass globe, stair, balcony, walkway and lift kept, with a saloon, a bar, a bath and the sidecar behind it on one deck. Concept pictures only.
#   FLEX=opera|booth|bow: where one talks in full view of the map table
#   HULL=zep|santos|france VIEW=cut,table,under,saloon,walk,loft,box,near SPP=8 SIZE=900 python3 plan_one.py view -> /tmp/bld/out/one_<view>.png      (cut: alone; the ship sawn open along its length, seen from port)
import os
FLEX=os.environ.get('FLEX','opera');os.environ.setdefault('PRE','one');_d=os.path.dirname(os.path.abspath(__file__));O_=open(os.path.join(_d,'old_hull.py')).read()
def cutout(s,a,b,new):i=s.index(a);j=s.index(b,i+1);return s[:i]+new+s[j:]
H='# ================================================================ '
def plan(s):
    s=cutout(s,H+'the lounge, with the floor open',H+'inside the hull',ROOMS);s=cutout(s,H+'the ballast bath',H+'the roof of the ship',LOFT);s=cutout(s,"part('top')","part(None)",TERR)
    s=rp(s,'def free(p):return ','def free(p):return not(p.z>19 and (abs(p.x)/3.08)**2.3+(abs(p.y-TYC)/5.04)**2.3<1) and ')
    i=s.index(H+'inside the hull');j=s.index(H+'the hidden loft',i);q=s[i:j]
    for a,b in(('-13.65','-14.2'),('-14.25','-14.8'),('-14.6,-12.7','-15.15,-13.25'),('(1.2,-12.7,ZG)','(1.2,-13.25,ZG)'),('(1.2,-14.6,ZG)','(1.2,-15.15,ZG)')):assert a in q,a;q=q.replace(a,b)
    q=q.replace('1.95','1.55').replace('(1.25,-14.8,z),(2.65,','(.85,-14.8,z),(2.25,')
    s=s[:i]+q.replace('(1.55,-14.2,TOP)','(1.55,-14.2,TD+2.2)').replace('-14.8,TOP)','-14.8,TD)').replace('np.arange(ZG+.3,TOP,.6)','np.arange(ZG+.3,TD,.6)')+s[j:]
    s=rp(s,"if c.z<5.0 and abs(c.x)<2.8 and -21.6<c.y<YB:","if c.z<5.0 and abs(c.x)<2.95 and -26.0<c.y<YB:")
    s=rp(s,"if -28.2<c.y<-21.6 and c.z<6.5 and -3.05<c.x<5.9:dead.append(f)","if c.z>17 and abs(c.x)<4.45 and abs(c.y-TYC)<6.2:dead.append(f);Y9.extend(v.co.y for v in f.verts)")
    s=rp(s,"    for x,y,a in((-1.0,-1.80,0),","    for x,y,a in()and((-1.0,-1.80,0),")                      # no seats at the war table
    s=rp(s,"slab(sq(3.15,2.95,5,64),.004,.018,'sea',0);slab(sq(2.95,2.75,5,64),.004,.022,'canvas',0)\n","\n");s=rp(s,"armch(5.55,1.5,80)\n","\n")
    a=s.index("Q_=At(1.25,5.55,-.6,-8)");b=s.index("# the stair up to the gallery",a);s=s[:a]+s[b:]                         # no telegraph and no bell
    a=s.index("for i in range(N):y=SY0-SRUN*i/N");b=s.index("# ---------------- the gallery above",a);s=s[:a]+STAIR+s[b:]
    s=rp(s,"rail([(SX+.02,-4.0,ZG)]+[(x,y+(-.06),ZG) for x,y in gp[1:-1]]+[(W-.1,-4.0,ZG)],1.0,step=1.0)","[rail([(k*(W-1.44),-4.0,ZG)]+[(k*x,y-.06,ZG) for x,y in[(x_,gfr(x_)) for x_ in np.linspace(4.6,BXW+.02 if FLEX=='opera' else .0,8)]],1.0,step=1.0) for k in(-1,1)]")
    a=s.index("lattice((-W,-4.15,ZG-.16)");b=s.index("# back wall of the gallery",a);s=s[:a]+s[b:]
    a=s.index("sofa(At(4.7,-5.95,ZG,0)");b=s.index("part('hull')  # the cloth that joins",a);s=s[:a]+"light((0,-5.0,5.4),24,(1,.86,.66),.4)\n"+s[b:]
    s=rp(s,"rail([(s*(W-.1),y,0) for y in((YB+.1,-3.9) if s<0 else (YB+.1,.4))],1.0)","rail([(s*(W-.1),y,0) for y in(YB+.1,-3.9)],1.0)")
    s=rp(s,"W,YB,YF=6.5,-6.5,6.6;","W,YB,YF=6.5,-6.5,6.6;FLEX=%r;BXW=1.9;gfr=lambda x:-3.95+1.15*sqrt_(max(0,1-(x/4.6)**2));TD=20.55;TYC,TYL,TXW=-11.6,4.5,2.75;Y9=[];terr=lambda x,y:(abs(x)/TXW)**4+(abs(y-TYC)/TYL)**4;"%FLEX)
    s=rp(s,"-3.95+.55*sin(t))","-3.95+1.15*sin(t))")
    s=rp(s,"rail([(-2.3,YB-.1,ZG),(-2.3,-21.4,ZG)],1.0,step=1.3)","rail([(-2.3,YB-.1,ZG),(-2.3,-21.6,ZG)],1.0,step=1.3)")
    return s
STAIR=r'''
for sd in(-1,1):   # one stair on either side, from the map room to the balcony
    for i in range(N):y=SY0-SRUN*i/N;z=ZG*(i+1)/N-(.012 if i==N-1 else 0);B_(I4,min(sd*(W-.12),sd*(-SX)),max(sd*(W-.12),sd*(-SX)),y-.33,y,z-.045,z,'ash',bev=0)
    for s in(sd*(W-.10),-sd*(SX+.02)):tube([(s,SY0+.05,.02),(s,SY0-SRUN+.15,ZG-.08)],.035,'alu',6)
    rail([(-sd*(SX+.02),SY0,.12),(-sd*(SX+.02),SY0-SRUN+.2,ZG)],1.0,step=.9,cords=2)
'''
ROOMS=r'''
# ================================================================ the saloon and the rooms behind it
part('lower')
RD=lambda f:open(os.path.join(HERE,f)).read()
def cut_(t,a,b):i=t.index(a);return t[i:t.index(b,i+1)]
_M0=RD('liner_mood.py');_LI=RD('liner_light.py');exec(cut_(_M0,'def recolor(','mat(\'mahog\''));exec(cut_(_M0,'def bigmap(','def plants_map'));exec(cut_(_M0,'def picture(','CX=8.12'));exec(cut_(_LI,'_txt=','recolor(\'alu\''))
mat('mahog',(.17,.066,.026),.30);mat('mahog2',(.26,.105,.040),.26);mat('card',(.88,.82,.68),.6);mat('navy',(.022,.045,.13),.5);mat('dimglow',(1,.62,.28),.5,5.);mat('silkp',(.80,.70,.50),.5);metal('gilt',(.80,.52,.18),.30);metal('brass2',(.72,.46,.17),.24);recolor('wicker',(.50,.31,.13),.7);mat('silkl',(.86,.80,.66),.7)
picture('floor_','/tmp/bld/of_beige.png',.30)
def tiles(o):  # the light checkers, 16 m of them to one picture
    u=o.data.uv_layers.new(name='u')
    for l in o.data.loops:p=o.matrix_world@o.data.vertices[l.vertex_index].co;u.data[l.index].uv=(p.x/16+.5,p.y/16+.5)
    o.data.materials.clear();o.data.materials.append(MATS['floor_']);[setattr(f,'material_index',0) for f in o.data.polygons]
D=Vector((1,0,0));SB2=-23.8;SW,S1,S2,SE=5.6,-18.4,-25.2,-31.0
main_=rot([(-W,YB),(-W,.4)]+_side+_fore+[(-x,y) for x,y in _side[::-1]]+[(W,.4),(W,YB)]);tiles(slab(main_,.001,.008,'ash',0))
OUTL=[(-SW,y) for y in np.linspace(YB,S2-1.2,18)]+[(-SW*cos(t),S2-1.2-(S2-1.2-SE)*sin(t)) for t in np.linspace(0,pi,25)[1:-1]]+[(SW,y) for y in np.linspace(S2-1.2,YB,18)]
czl=lambda x:float(np.interp(abs(x),[0,2.4,3.4,4.6,5.6],[2.93,2.93,3.45,4.05,4.35]))   # the ceiling follows the belly of the hull: low in the middle, high at the windows
WY,WRR=-13.0,1.3;ring=lambda y,r,n=60:[(r*cos(2*pi*(i+.5)/n),y+r*sin(2*pi*(i+.5)/n)) for i in range(n)]
rect=lambda x,y0,y1,n=60:[(x*max(-1,min(1,1.42*cos(t))),(y0+y1)/2+(y1-y0)/2*max(-1,min(1,1.42*sin(t)))) for t in [2*pi*(i+.5)/n for i in range(n)]]
SY,SR=-28.1,1.72;half_=[p for p in OUTL if p[1]<=S2+.01];stern=[half_[0]]+half_+[half_[-1]];ang=lambda p:math.atan2(p[1]-SY,p[0]);_sl=[]
k_=60;st_=[]
for i in range(k_):  # the stern's floor: an outline with as many points as the hatch of the sidecar has
    t=2*pi*(i+.5)/k_;d=Vector((cos(t),sin(t)));best=99;Q_=half_+[half_[0]]
    for a,b in zip(Q_,Q_[1:]):
        ax,ay=a[0],a[1]-SY;bx_,by_=b[0]-a[0],b[1]-a[1];den=d.x*by_-d.y*bx_
        if abs(den)>1e-9:
            m=(ax*by_-ay*bx_)/den;n_=(ax*d.y-ay*d.x)/den
            if m>0 and -1e-6<=n_<=1+1e-6:best=min(best,m)
    st_.append((d.x*best,SY+d.y*best))
for P_,hl in((rect(SW,S1,YB),ring(WY,WRR)),(st_,ring(SY,SR))):slab(P_,-.14,0,'ash',0,hole=hl);tiles(slab(P_,.001,.008,'ash',0,hole=hl))
q=[(-SW,S2),(SW,S2),(SW,S1),(-SW,S1)];slab(q,-.14,0,'ash',0);tiles(slab(q,.001,.008,'ash',0))
def well_(y,r):
    L_(Tr(0,y,0),[(r,-.16),(r+.02,.38),(r+.05,.44),(r+.15,.44),(r+.18,.38),(r+.18,0)],'wicker',44);put(tube([((r+.09)*cos(a),(r+.09)*sin(a),.86) for a in np.linspace(0,2*pi,49)],.03,'mahog2',6),Tr(0,y,0));[tube([((r+.09)*cos(a),y+(r+.09)*sin(a),.44),((r+.09)*cos(a),y+(r+.09)*sin(a),.86)],.012,'gilt',4) for a in np.linspace(0,2*pi,15)[:-1]]
well_(WY,WRR)
# the glass: ribs that lean out like those of the globe, up to the cloth under the belly
PRF=spl([(a,b+8) for a,b in((0,-.12),(.30,.5),(.52,1.5),(.50,2.7),(.28,3.6),(0,4.35))],3);PRF=[(a,b-8) for a,b in PRF];n_=len(OUTL);NRM=[]
for i,p in enumerate(OUTL):a,b=OUTL[max(0,i-1)],OUTL[min(n_-1,i+1)];v=Vector((-(b[1]-a[1]),b[0]-a[0])).normalized();v=v if v.dot(Vector((p[0],p[1]+18)) if abs(p[0])<SW-.01 else Vector((p[0],0)))>0 else -v;NRM.append(v)
atw=lambda i,d,z:Vector((OUTL[i][0]+NRM[i].x*d,OUTL[i][1]+NRM[i].y*d,z));topz=lambda i:czl(OUTL[i][0])
for i in range(n_):tube([atw(i,d,z) for d,z in PRF if z<topz(i)-.02]+[atw(i,float(np.interp(topz(i),[b for a,b in PRF],[a for a,b in PRF])),topz(i))],.03,'alu',6)
for z in(.5,1.5,2.7,3.6):
    run=[]
    for i in range(n_+1):
        if i<n_ and z<topz(i):run.append(atw(i,float(np.interp(z,[b for a,b in PRF],[a for a,b in PRF])),z));continue
        len(run)>1 and tube(run,.026,'alu',5);run=[]
for z0,z1,m in((-.14,.10,'mahog2'),):tube([atw(i,.04,0) for i in range(n_)],.07,m,6)
rail([tuple(atw(i,-.10,0)) for i in range(1,n_-1)],1.0,m='mahog2',post='gilt',step=1.3)
V=[]
for i in range(n_):
    p=atw(i,.02,topz(i)-.03);b=Vector((p.x*.86,p.y if abs(OUTL[i][0])>SW-.01 else SY+1+(p.y-SY-1)*.84,0));b.z=HZ_-sqrt_(max(1,hr(b.y)**2-b.x**2))+.15;V+=[tuple(p),tuple(p.lerp(b,.5)+Vector((NRM[i].x*.05,NRM[i].y*.05,.06))),tuple(b)]
reg(new('fair',V,[(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(n_-1) for j in(0,1)]),'cream3')
part('lceil')
XS=[-1,-.9,-.78,-.62,-.44,-.22,0,.22,.44,.62,.78,.9,1];YS=list(np.linspace(YB,S2-1.2,40))+[S2-1.2-(S2-1.2-SE)*sin(t) for t in np.linspace(0,pi/2*.97,10)[1:]];hw=lambda y:SW if y>=S2-1.2 else SW*sqrt_(max(0,1-((S2-1.2-y)/(S2-1.2-SE))**2))
reg(new('ceiling2',[(x*hw(y),y,czl(x*hw(y))-.05*abs(sin(pi*(y-YB)/1.69))) for y in YS for x in XS],[(j*13+i,j*13+i+1,j*13+14+i,j*13+13+i) for j in range(len(YS)-1) for i in range(12)]),'silkl')
for y in np.arange(YB-1.69,S2-.5,-1.69):
    a=[Vector((x,y,czl(x)-.03)) for x in np.linspace(-SW,SW,19)];b=[p-Vector((0,0,.17)) for p in a[1:-1]];tube(a,.022,'alu',5);tube(b,.018,'alu',5);[tube([p,q],.010,'alu',4) for p,q in zip(a,b)];[tube([p,q],.010,'alu',4) for p,q in zip(b,a[2:])]
part('lower')
# dining on both sides: a long table along the glass, chairs towards the view
for s in(-1,1):
    x0,y0,y1=4.35,-17.5,-8.9;B_(I4,min(s*x0,s*(x0+.72)),max(s*x0,s*(x0+.72)),y0,y1,.74,.785,'mahog2',bev=.02);[tube([(s*(x0+.36),y,0),(s*(x0+.36),y,.74)],.03,'gilt',6) for y in np.linspace(y0+.5,y1-.5,4)]
    for i in range(7):
        y=y0+(y1-y0)*(i+.5)/7;chairb(At(s*(x0-.42),y,0,90 if s<0 else -90),'wicker','wicker');L_(Tr(s*(x0+.22),y,.785),[(.12,0),(.13,.012),(0,.012)],'china',16)
        if i%2:L_(Tr(s*(x0+.48),y-.6,.785),[(.05,0),(.014,.02),(.014,.20),(0,.20)],'brass2',8);L_(Tr(s*(x0+.48),y-.6,.97),[(.13,0),(.07,.13)],'dimglow',12)
for x in(-2.9,2.9):
    for y in(-9.3,-15.4):globe(x,y,2.55,.10,top=3.15);light((x,y,2.35),12,(1,.80,.55),.2)
# ---------------- under the balcony: three light arches one walks through, ribs as in a wing, veneer pierced to save weight, silk between
PX=(-6.05,-2.15,2.15,6.05);HT=ZG-.16
def arch_(x0,x1,y,fan=True):
    c=(x0+x1)/2;w=(x1-x0)/2;zs=1.95;r=HT-.10-zs;ar=[Vector((c-w*cos(t),y,zs+r*sin(t))) for t in np.linspace(0,pi,25)];tube(ar,.034,'mahog2',6);ab=[Vector((c-(w-.11)*cos(t),y,zs+(r-.10)*sin(t))) for t in np.linspace(0,pi,25)];tube(ab,.018,'gilt',5);[tube([a,b],.010,'gilt',4) for a,b in zip(ar[::2],ab[1::2])]
    for sg in(-1,1):   # the corners: a fan of thin rods with pierced discs, smaller towards the crown
        P0=Vector((c+sg*w,y,HT-.02))
        for t in np.linspace(.10,pi/2-.34,7):e=Vector((c+sg*w*cos(t),y,zs+r*sin(t)));tube([P0,e],.011,'alu',5)
        for q,rr in((.17,.10),(.40,.072),(.58,.05)):ce=Vector((c+sg*(w-.16-q*1.5),y,HT-.16-.0*q));put(tube([(rr*cos(a),0,rr*sin(a)) for a in np.linspace(0,2*pi,17)],.012,'gilt',5),Tr(*ce))
    V=[tuple(p) for p in ar]+[(p.x,y,HT) for p in ar];reg(new('spandrel',[(x,yy+.015,z) for x,yy,z in V],[(i,i+1,26+i,25+i) for i in range(24)]),'silkp',smooth=False) if fan else 0
for y in(-4.15,YB+.05):
    for a,b in zip(PX,PX[1:]):arch_(a,b,y)
    for x in PX:tube([(x,y,0),(x,y,HT)],.045,'alu',8);L_(Tr(x,y,0),[(0,0),(.11,0),(.11,.03),(.06,.10),(.05,.14),(0,.14)],'gilt',14);L_(Tr(x,y,1.90),[(.05,0),(.09,.03),(.09,.07),(.05,.10)],'gilt',14)
    tube([(-W,y,HT),(W,y,HT)],.03,'alu',6)
reg(new('soffit',[(x,y,HT-.02-.07*abs(sin(pi*(x+W)/1.3))) for y in np.linspace(YB,-4.15,7) for x in np.linspace(-W,W,61)],[(j*61+i,j*61+i+1,j*61+62+i,j*61+61+i) for j in range(6) for i in range(60)]),'silkl')
for x in np.arange(-W+1.3,W-.1,1.3):tube([(x,YB,HT-.03),(x,-4.15,HT-.03)],.022,'mahog2',5)
for x in(-4.1,4.1):L_(Tr(x,-5.3,2.30),[(0,-.02),(.06,0),(.13,.10),(.14,.22),(.09,.33),(0,.36)],'dimglow',16);[tube([(x+.145*cos(a),-5.3+.145*sin(a),2.34+.0),(x+.145*cos(a),-5.3+.145*sin(a),2.60),(x,-5.3,2.86)],.007,'gilt',4) for a in np.linspace(0,2*pi,7)[:-1]];light((x,-5.3,2.2),10,(1,.72,.42),.15)
bigmap(Tr(0,-5.35,.46)@Rz(180),2.35);B_(I4,-1.25,1.25,-5.45,-5.40,.34,2.72,'silkp',bev=0);[tube([(x,-5.38,0),(x,-5.38,2.75)],.03,'mahog2',6) for x in(-1.27,1.27)];bigmap(Tr(0,-5.50,.46),2.35)
clock_(Tr(0,1.0,4.35),k=.82);[tube([(x,1.0,4.78),(x*.8,1.0,6.1)],.012,'gilt',5) for x in(-.6,.6)]
# ---------------- bar and bath: a partition of veneer and wide panes, so that one sees who is inside; an open doorway stands for the door
def part_(s):
    x=s*1.2;S2=SB2 if s<0 else -25.2
    for y0,y1 in((S2,-20.9),(-19.7,S1)):B_(I4,x-.03,x+.03,y0,y1,0,.95,'mahog',bev=0);B_(I4,x-.05,x+.05,y0,y1,.95,1.0,'mahog2',bev=0);[tube([(x,y,.95),(x,y,2.9)],.025,'mahog2',5) for y in np.linspace(y0,y1,max(2,round((y1-y0)/.9)+1))]
    tube([(x,S2,2.25),(x,S1,2.25)],.025,'mahog2',5);B_(I4,x-.02,x+.02,S2,S1,2.72,2.93,'mahog2',bev=0)
    for y in(-20.9,-19.7):tube([(x,y,0),(x,y,2.9)],.04,'gilt',6)
    for y in(S1,S2):
        pw=[(x,0)]+[(s*a,czl(a)) for a in(1.2,2.4,3.4,4.6,5.6)]+[(s*5.6,0)];V=[(a,y,b) for a,b in pw];reg(new('bulk',V,[tuple(range(len(V)))]),'silkl',smooth=False);B_(I4,min(x,s*5.55),max(x,s*5.55),y-.03,y+.03,0,1.0,'mahog',bev=0);B_(I4,min(x,s*5.55),max(x,s*5.55),y-.05,y+.05,1.0,1.05,'mahog2',bev=0)
[part_(s) for s in(-1,1)]
B_(I4,3.0,3.5,-24.4,-20.9,0,1.02,'mahog',bev=.01);B_(I4,2.9,3.6,-24.5,-20.8,1.02,1.07,'mahog2',bev=.01);[L_(Tr(2.45,y,0),[(0,0),(.18,0),(.02,.04),(.02,.72),(.17,.74),(.17,.79),(0,.80)],'wicker',14) for y in(-23.9,-23.0,-22.1,-21.3)]
for z in(1.3,1.7):B_(I4,2.9,5.4,S2+.06,S2+.28,z,z+.03,'mahog2',bev=0);[L_(Tr(3.0+.17*i,S2+.17,z+.03),[(.04,0),(.04,.15),(.014,.20),(.014,.27),(0,.27)],['greent','brass','rust','china'][(i*3+int(z*10))%4],8) for i in range(14)]
globe(2.6,-22.6,2.3,.1,top=2.95);light((2.6,-22.6,2.1),16,(1,.76,.48),.2);globe(-3.4,-21.8,2.6,.1,top=3.4);light((-3.4,-21.8,2.4),16,(1,.82,.6),.2)
# the small bath: a canvas tub that hangs through the floor, the saddle, the steam cabinet and the needle shower, from new_rooms.py
def hp_(M,c,r,q,m,n=40):put(tube([(c[0]+r*cos(t),c[1]+r*sin(t),c[2]) for t in np.linspace(0,2*pi,n+1)],q,m,6),M)
def coil(M,r,z0,z1,turns,q,m,seg=14,n=5):put(tube([(r*cos(2*pi*i/seg),r*sin(2*pi*i/seg),z0+(z1-z0)*i/(seg*turns)) for i in range(seg*turns+1)],q,m,n),M)
metal('isteel',(.55,.56,.58),.3);metal('bar_',(.70,.70,.68),.32);mat('leathb',(.16,.055,.025),.45);mat('tcanv',(.60,.52,.38),.8);mat('wh',(.80,.79,.75),.55);mat('fallw',(.55,.78,.84),.1);mat('bathw',(.10,.42,.44),.06,.15);mat('brown_',(.30,.19,.10),.7);mat('kcl',(.86,.80,.66),.8);mat('kred',(.60,.10,.05),.8)
NR=RD('new_rooms.py');exec(cut_(NR,'def saddle(M)','def tub('));exec(cut_(NR,'def kite(M','if WANT('))
TC=(-3.95,-20.5);T=Tr(*TC,0);s_=.72;L_(T,[(1.80*s_,0),(1.86*s_,.22),(1.80*s_,.46),(1.70*s_,.48),(1.66*s_,.40),(1.66*s_,.02)],'tcanv',48);L_(T,[(1.66*s_,-.14),(1.56*s_,-.60),(1.30*s_,-.85),(0,-.88)],'tcanv',48);[hp_(T,(0,0,z),q*s_,.04,'ash') for q,z in((1.76,.46),(1.87,.22),(1.82,.04))];L_(T,[(1.665*s_,.30),(0,.30)],'bathw',48)
L_(Tr(-4.0,-20.5,3.0)@Rx(90)@Tr(0,0,-.9),spl([(0,0),(.2,.05),(.34,.25),(.38,.9),(.22,1.74),(0,1.8)],4),'tcanv',22);tube([(-3.95,-20.5,2.66),(-3.95,-20.5,.3)],.045,'fallw',8)
if VIEWS[0]!='bake':
    e=Vector((-3.0,-21.5,1.6));man('bath',T@Tr(.55,.35,.20)@Rz(110),e);man('bath',T@Tr(-.5,-.3,.20)@Rz(-60),e,5);man('duck',T@Tr(.1,-.62,.30)@Rz(40),None)
    M=Tr(-4.35,-22.75,0)@Rz(-90);saddle(M);man('suit',M@Tr(0,-.10,.47),e);M=Tr(-2.45,-23.1,0)@Rz(0);steamcab(M);man('bench',M@Tr(0,-.17,.03),e);M=Tr(-2.05,-18.95,0)@Rz(180);needle(M);man('shower',M@Tr(0,0,.03),e)
# ---------------- the pigeon post on the bar's side of the stern: no glass there, a rail, a loft of boxes against the bar's wall, a writing shelf
def bird(M,f=None):
    put(lathe([(0,-.17),(.03,-.13),(.065,-.02),(.06,.06),(.035,.11),(0,.13)],'grille',n=10),M@Rx(-65 if f is None else -90));put(lathe([(0,-.04),(.036,0),(0,.045)],'sea',n=8),M@(Tr(0,.10,.12) if f is None else Tr(0,.15,.03)))
    if f is not None:[put(reg(new('wg',[(k*.03,.07,.03),(k*.03,-.07,.03),(k*.22,-.10,.03+f*.14),(k*.22,.10,.05+f*.14),(k*.47,-.10,.02+f*.24),(k*.43,.05,.04+f*.26)],[(0,1,2,3),(3,2,4,5)]),'grille',smooth=False),M) for k in(-1,1)]
PX0,PX1,PY=2.5,4.6,S2-.10;B_(I4,PX0,PX1,PY-.50,PY-.04,.72,.76,'mahog2',bev=0);B_(I4,PX0,PX1,PY-.06,PY-.04,.76,2.05,'ash',bev=0);[B_(I4,PX0,PX1,PY-.50,PY-.04,z,z+.03,'ash',bev=0) for z in(1.38,2.02)];[B_(I4,x-.015,x+.015,PY-.50,PY-.04,.76,2.05,'ash',bev=0) for x in np.linspace(PX0,PX1,5)];[tube([(x,PY-.45,0),(x,PY-.45,.74)],.025,'alu',5) for x in(PX0+.1,PX1-.1)];slab([(PX0-.1,PY-.62),(PX1+.1,PY-.62),(PX1+.1,PY),(PX0-.1,PY)],2.06,2.10,'greent',0)
for i in range(4):
    for z in(.80,1.42):(i+int(z))%3 and bird(Tr(PX0+.26+.52*i,PY-.32,z+.10)@Rz(150+40*i))
for p,f,a in(((6.9,-27.0,2.3),.9,-60),((8.2,-28.6,2.8),-.3,-80),((4.9,-28.0,2.35),.6,-40),((7.4,-25.6,1.9),1.,-120)):bird(Tr(*p)@Rz(a),f)
B_(Tr(4.25,-28.35,0)@Rz(-52),-.9,.9,-.22,.22,1.02,1.055,'mahog2',bev=.01);[B_(Tr(4.25+.25*k,-28.35+.3*k,1.056)@Rz(20*k),-.07,.07,-.1,.1,0,.005,'card',bev=0) for k in(-1,0,1)]
# ---------------- the sidecar in its hatch at the stern: one stands round a map, a cable takes it down
M=Tr(0,SY,0);_kc=len(OBJ);openbasket(M@Rz(90),1.5,1.02,1.2) if 1 else 0;L_(M,[(0,-.10),(1.5,-.10),(1.5,-.02),(0,-.02)],'ash',30);L_(M,[(0,0),(.34,0),(.06,.05),(.06,.84),(.62,.90),(.62,.94),(0,.94)],'mahog2',26)
o=new('smap',[(x*.44,SY+y*.44,.945) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',c_) for i,c_ in enumerate(((0,0),(1,0),(1,1),(0,1)))];o.data.materials.append(MATS['livemap']);OBJ.append(o)
for a in np.linspace(0,2*pi,7)[:-1]+.52:tube([(1.5*cos(a),SY+1.5*sin(a),1.0),(1.42*cos(a),SY+1.42*sin(a),2.25)],.02,'mahog2',5);tube([(1.42*cos(a),SY+1.42*sin(a),2.25),(0,SY,2.72)],.016,'rope',4)
L_(M,[(1.62,2.18),(1.0,2.40),(.4,2.55),(.05,2.62)],'sail',26);MOVE['car']=(M.copy(),OBJ[_kc:]);tube([(0,SY,2.6),(0,SY,3.9)],.03,'steel',6)   # the car goes down by itself (VIEW=bake: a part of its own)
rail([(SR*1.02*cos(t),SY+SR*1.02*sin(t),0) for t in np.linspace(pi/2+.45,pi/2+2*pi-.45,25)],1.0,m='mahog2',post='gilt',step=1.0)
# ---------------- where one talks in full view of the map table
def paneled(P_,z0,z1,low,door=None,m='mahog'):  # a light screen: veneer below, thin glazing bars above, along the points P_
    for a,b in zip(P_,P_[1:]):
        a,b=Vector((*a,z0)),Vector((*b,z0));V=[a,b,b+Vector((0,0,low)),a+Vector((0,0,low))];reg(new('scr',[tuple(v) for v in V],[(0,1,2,3)]),m,smooth=False)
    for p in P_:tube([(*p,z0),(*p,z1)],.022,'mahog2',5)
    for z,q in((z0+.03,.03),(z0+low,.035),(z1,.03)):tube([(*p,z) for p in P_],q,'mahog2',6)
def tabl(x,y,z):L_(Tr(x,y,z),[(0,0),(.25,0),(.04,.04),(.04,.86),(.42,.90),(.42,.94),(0,.94)],'mahog2',22);o=new('tm',[(x+a*.28,y+b*.26,z+.945) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',c_) for i,c_ in enumerate(((0,0),(1,0),(1,1),(0,1)))];o.data.materials.append(MATS['livemap']);OBJ.append(o)
if FLEX=='opera':  # the middle of the balcony, its front one gentle curve with the rest; curved panes as in the globe, a valance and drawn curtains
    zt=ZG+2.35;yb=-4.95;XB=np.linspace(-BXW,BXW,11);fp=[(x,gfr(x)-.05) for x in XB]
    paneled(fp,ZG,zt,.95);pf=[Vector((x,y+.06,ZG+.95-.02)) for x,y in fp];tube([p+Vector((0,.02,.02)) for p in pf],.05,'rust',8)
    for a,b in zip(fp[::2],fp[2::2]):c_=((a[0]+b[0])/2,(a[1]+b[1])/2);tube([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+.03,ZG+.30+.42*(1-(2*t-1)**2)**.5) for t in np.linspace(0,1,13)],.014,'gilt',4)
    for s in(-1,1):paneled([(s*BXW,y) for y in np.linspace(gfr(BXW)-.05,yb,4)],ZG,zt,.95)
    paneled([(-BXW,yb),(-1.2,yb),(-.5,yb)],ZG,zt,.95);paneled([(.5,yb),(1.2,yb),(BXW,yb)],ZG,zt,.95)
    V=[];top=[(x,gfr(x)+.02) for x in np.linspace(-BXW,BXW,41)]
    for i_,(x,y) in enumerate(top):V+=[(x,y,zt+.10),(x,y+.02*(-1)**i_,zt-.12-.10*abs(sin(pi*(x+BXW)/(2*BXW)*5)))]
    reg(new('val',V,[(2*i_,2*i_+2,2*i_+3,2*i_+1) for i_ in range(40)]),'rust');tube([(x,y,zt+.10) for x,y in top],.03,'gilt',6)
    for s in(-1,1):  # the curtains, tied back
        V=[];n9=17
        for k in range(8):
            z=zt-(zt-ZG-.98)*k/7;w=.62-.44*sin(pi*min(1,k/7*1.25)*.5)**2+.10*max(0,k-5)
            for i_ in range(n9):x=s*(BXW-.05-w*i_/(n9-1));V.append((x,gfr(x)-.16+.03*(-1)**i_,z))
        reg(new('curt',V,[(k*n9+i_,k*n9+i_+1,(k+1)*n9+i_+1,(k+1)*n9+i_) for k in range(7) for i_ in range(n9-1)]),'rust')
    slab(rot([(-BXW,yb),(BXW,yb)]+[(x,y) for x,y in fp[::-1]])[::-1],zt+.02,zt+.05,'silkl',0);tabl(0,-3.9,ZG);globe(0,-4.0,zt-.28,.08,top=zt);light((0,-4.0,zt-.45),14,(1,.78,.5),.15)
if FLEX=='booth':  # the starboard bay under the balcony, glazed on all sides, a bench along the back
    x0,x1,y0,y1=2.25,5.95,YB+.10,-4.20;zt=2.62
    paneled([(x,y1) for x in np.linspace(x0,x1,6)],0,zt,.85);paneled([(x,y0) for x in np.linspace(x0,x1,6)],0,zt,.85);paneled([(x1,y) for y in np.linspace(y0,y1,4)],0,zt,.85);paneled([(x0,y) for y in(y0,-5.9)],0,zt,.85);paneled([(x0,y) for y in(-4.95,y1)],0,zt,.85);tube([(x0,y0,zt),(x0,y1,zt)],.03,'mahog2',5)
    B_(I4,x0+.25,x1-.15,y0+.08,y0+.55,.05,.42,'mahog',bev=.02);B_(I4,x0+.25,x1-.15,y0+.08,y0+.55,.42,.52,'rust',bev=.04);tabl(4.1,-5.05,0)
if FLEX=='bow':  # the low step in the bow, behind a waist-high curved screen with panes above it
    P_=[p for p in half(4.15,3.8,.4,31) if p[1]>2.9];k=len(P_)//2;paneled(P_[:k-1],0,1.85,.42);paneled(P_[k+1:],0,1.85,.42);tabl(0,5.3,-.6)
    for s in(-1,1):p=P_[0 if s<0 else -1];q=out((p[0]*1.45,p[1]),0);paneled([p,(s*5.75,p[1]-.1)],-.3,1.85,.72)
'''
TERR=r'''part('top')
# the roof terrace drawn in new_terrace.py: an oval cut out of the balloon's crown, the cloth laced to its rim; its lift moved over the one in the walkway
mat('ash2',(.52,.37,.21),.5);RG_=random_=None
if 'armch' in globals():_ar=armch
NT=RD('new_terrace.py');NT=NT[NT.index('from mathutils'):NT.index("if WANT('top'")]
def rq(a,b):
    global NT
    assert NT.count(a)==1,a[:50];NT=NT.replace(a,b)
rq("LY=-3.35;M=Tr(0,LY,0)","LY=-2.6;LX=1.55;M=Tr(LX,LY,0)");rq("P=[(.84*np","P=[(LX+.84*np");rq("crown();T=np","T=np");rq("M=Tr(1.62,-2.45,0);","M=Tr(-.95,-3.15,0);");rq("armch(Tr(-1.75,-1.75,0)@Rz(60),'wicker')","armch(-1.75,-1.0,-90,z=0)");rq("glow((0,LY+.1,1.85)","glow((LX,LY+.1,1.85)")
def glow(p,e,c=(1,.62,.30),q=.12):light(p,e,c,q)
def uvface(P,m,uv):o=new('pic',P,[tuple(range(len(P)))]);u=o.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',uv[o.data.loops[i].vertex_index]) for i in range(len(u.data))];o.data.materials.append(MATS[m]);OBJ.append(o);return o
mat('tcanv',(.66,.58,.43),.8);_b=globals().get('ball');ball=lambda M,p,r,m,n=8:put(lathe([(0,-r),(r*.7,-r*.7),(r,0),(r*.7,r*.7),(0,r)],m,n=n),M@Matrix.Translation(Vector(p)));exec(NT);TT=Tr(0,TYC,TD);_n0=set(bpy.data.objects);terrace(gate=(.4,1.4))
# the crown: the cloth between the faces that were taken out and the rim
ball=_b
cy0,cy1=min(Y9)-TYC,max(Y9)-TYC;HA=rad(15);top9=lambda x,y:HZ_+float(np.interp(x,[hr(y)*sin(k*HA) for k in range(-3,4)],[hr(y)*cos(k*HA) for k in range(-3,4)]));V2=Vector;P=[];E_=[];xe=lambda y,k:hr(y+TYC)*sin(k*HA);yy=sorted({round(v-TYC,4) for v in Y9})
idx={(k,y):(P.append(V2((xe(y,k),y))),len(P)-1)[1] for y in yy for k in range(-2,3) if not inov(xe(y,k),y,1.03)}
for k in range(-2,3):E_+=[(idx[k,a],idx[k,b]) for a,b in zip(yy,yy[1:]) if (k,a) in idx and (k,b) in idx]
for y in(yy[0],yy[-1]):E_+=[(idx[k,y],idx[k+1,y]) for k in range(-2,2)]
n0=len(P);N_=96;P+=[V2(ov(2*pi*i/N_+.003)) for i in range(N_)];E_+=[(n0+i,n0+(i+1)%N_) for i in range(N_)];v_,_,f_,*_r=_geo.delaunay_2d_cdt(P,E_,[],0,1e-5)
reg(new('zcrown',[(p.x,p.y,top9(p.x,p.y+TYC)-TD+.003) for p in v_],[q for q in f_ if not inov(sum(v_[i].x for i in q)/3,sum(v_[i].y for i in q)/3)]),'cloth',smooth=False)
TT=Tr(0,TYC,TD);bpy.context.view_layer.update()
for o in set(bpy.data.objects)-_n0:o.matrix_world=TT@o.matrix_world
for y in np.arange(-34,16,8.):0
# the kite basket on its way: the line from the winch, the basket for four, the kites above it
KB=Vector((-.3,-27.2,24.2));AT=basketcar(Matrix.Translation(KB)@Rz(90));RG=KB+Vector((0,-.3,3.6));WN=Vector((-.95,TYC-3.15,TD+.6))
[tube([AT(rad(t),.985,1.06),RG],.018,'rope',5) for t in(40,140,220,320)];tube([WN.lerp(RG,i/16)-Vector((0,0,1.1*sin(pi*i/16))) for i in range(17)],.025,'rope',5);KT=Vector((-.3,-32.5,29.4));tube([RG,KT+Vector((0,1.5,-.9))],.02,'rope',5);kite(Matrix.Translation(KT)@Rx(15),1.0)
'''
LOFT=r'''
# ================================================================ the hidden loft at the end of the walkway, behind a painting, between two gas bags
part('loft')
LYA,LYB=-25.9,-21.75;B_(I4,-2.4,2.4,LYA,LYB,ZG-.05,ZG,'ash',bev=0);B_(I4,-2.4,2.4,LYA,LYB,ZG-.12,ZG-.08,'cream3',bev=0);panel(-2.4,-1.35,LYB,ZG,5.6,m='silkl',dx=.55);panel(-.15,2.4,LYB,ZG,5.6,m='silkl',dx=.85);panel(-1.35,-.15,LYB,ZG+2.05,5.6,m='silkl',dx=1.2);panel(-2.4,2.4,LYA,ZG,5.6,m='silkl',dx=.95)
for s in(-1,1):reg(new('lw',[(s*2.4,LYA,ZG),(s*2.4,LYB,ZG),(s*2.9,LYB,4.5),(s*2.9,LYA,4.5),(s*2.2,LYB,5.6),(s*2.2,LYA,5.6)],[(0,1,2,3),(3,2,4,5)]),'silkl',smooth=False)
reg(new('lc',[(-2.2,LYA,5.6),(2.2,LYA,5.6),(2.2,LYB,5.6),(-2.2,LYB,5.6)],[(0,1,2,3)]),'silkl')
M=Tr(-1.35,LYB+.08,ZG)@Rz(38)  # the painting, standing a little open
B_(M,0,1.2,-.02,.02,.05,2.0,'navy',bev=0);[B_(M,*q,'gilt',bev=.01) for q in((0,1.2,-.045,.045,.02,.12),(0,1.2,-.045,.045,1.93,2.03),(0,.10,-.045,.045,.02,2.03),(1.10,1.2,-.045,.045,.02,2.03))]
B_(M,.16,1.04,.02,.03,.2,.95,'sea',bev=0);B_(M,.16,1.04,.02,.03,.95,1.85,'silkp',bev=0);put(lathe([(0,-.30),(.05,-.24),(.085,-.05),(.08,.10),(.03,.28),(0,.30)],'cream2',n=16),M@Tr(.60,.03,1.45)@Ry(90));B_(M,.50,.66,.03,.05,1.26,1.32,'smoked',bev=0)
L_(Tr(.9,-23.8,ZG),[(0,0),(.25,0),(.05,.05),(.05,.68),(.5,.72),(.5,.76),(0,.76)],'mahog2',22)
for x,y,a in((1.75,-23.0,-120),(1.75,-24.7,-60),(.1,-24.6,40)):armch(x,y,a,z=ZG)
globe(.9,-23.8,4.9,.1,top=5.6);light((.9,-23.8,4.6),26,(1,.76,.46),.2);[tube([(-2.25,LYA+.3+.35*i,ZG+.14),(-1.2,LYA+.3+.35*i,ZG+.14)],.13,'canvas',10) for i in range(3)]
'''
O_=O_.replace("    return rp(s,\"# ================================================================ sizes\",KIT+\"\\n# sizes\")","    return plan(rp(s,\"# ================================================================ sizes\",KIT+\"\\n# sizes\"))")
O_=O_.replace("exec(compile(T_,'old_hull','exec'))",r'''
i=T_.index("for q in (('germany:folded'");j=T_.index("):who(*q)",i)
T_=T_[:i]+"""for q in FOLK:who(*q[:5],**(q[5] if len(q)>5 else {}))
"""+T_[j+len("):who(*q)"):]
T_=T_.replace("CAMS.update(whole=","CAMS.update(ONE);CAMS.update(whole=")
T_=T_.replace("def showextra(v):pass",SHOW)
exec(compile(T_,'plan_one','exec'))''')
s_='.47'
ONE=dict(table=((-2.6,4.6,1.5),(.35,-5,2.75),92,.35),under=((-3.6,-1.5,1.66),(-4.3,-9.5,1.7),88,.35),saloon=((1.6,-7.3,1.7),(-.5,-16,1.25),98,.35),walk=((-1.0,-8.2,4.76),(-.35,-19,4.5),84,.25),loft=((-1.9,-22.3,4.75),(1.3,-25,3.95),92,.35),box=((.1,-4.75,4.85),(.0,2.0,2.1),100,.2),opera=((1.5,4.9,1.3),(-.15,-4.0,3.75),62,.35),booth=((-.9,3.4,1.72),(3.3,-5.2,1.5),62,.4),bow=((.5,-3.4,1.72),(0,6.0,1.0),72,.1),balc=((-4.4,-5.9,4.76),(2.2,2.2,1.5),92,.25),stern=((1.0,-18.9,1.7),(-.1,-28,1.3),84,.4),top=((-.9,-15.4,22.25),(.35,-7.5,21.6),88,.0),topout=((-9.5,-3.2,26.0),(.4,-12.6,20.7),58,-.05),pig=((.9,-25.6,1.7),(5.4,-28.0,1.4),84,.35),bath=((-1.35,-20.3,1.75),(-4.4,-21.6,.8),100,.35),cut=((-60,-11,13.6),(0,-11,13.6),40,.25),cutb=((-60,-11,13.6),(0,-11,13.6),40,.25),near=((-31,20,5.0),(0,-13,6.0),62,.05))
SD=lambda n,s,y:(n,s*3.93,y,0,(s*40,y),dict(seat=.47))
FOLK=[('germany:folded',-2.6,.6,0,(0,0)),('austria:point',2.6,-.4,0,(0,0)),('russia:lapel',.4,2.6,0,(0,0)),SD('france:sitTalk',1,-14.45),SD('italy:sitBack',1,-15.65),SD('austria:sit',-1,-11.95),SD('turkey:sitBack',-1,-10.75),
 ('england:point',5.75,-1.75,1.78,(5.75,-9)),('italy:welcome',3.4,-5.6,3.1,(0,-3)),*dict(opera=[('russia:stand',-.85,-3.95,3.1,(.5,0)),('turkey:lapel',.85,-3.9,3.1,(-.5,0))],booth=[('russia:stand',3.3,-5.0,0,(5,-4.4)),('turkey:lapel',4.95,-5.0,0,(3,-4.4))],bow=[('russia:stand',-.95,5.3,-.6,(.9,5)),('turkey:lapel',.95,5.3,-.6,(-1,5))])[FLEX],('england:stand',-1.3,-11.2,3.1,(-.6,-20)),('france:welcome',1.55,-14.2,3.16,(-3,-13.6)),('germany:lapel',.15,-23.1,3.1,(1,-25)),('austria:relax',-1.2,-10.4,20.55,(1,-10)),('russia:stand',.95,-10.0,20.55,(-1,-10.3)),('turkey:lapel',-.3,-27.9,24.28,(0,-10)),('england:lean',-.3,-26.5,24.28,(0,-40)),('austria:point',3.9,-27.2,0,(9,-28)),
 ('italy:welcome',2.1,-22.2,0,(3.4,-22.6)),('germany:lapel',4.3,-22.7,0,(2,-22.6)),('england:stand',-.75,-27.5,0,(0,-28)),('turkey:stand',.75,-28.5,0,(0,-28))]
SHOW=r"""
def showextra(v):
    if v in('cut','cutb'):  # the ship sawn open along its length: everything nearer than the cut is left out, the land and the sky too. cutb: a second cut further to port, for the bath
        cx=-2.42 if v=='cut' else -5.5;c.type='ORTHO';c.ortho_scale=52.;co.location=(-60,-11,13.6);c.clip_start=60+cx;S.render.film_transparent=True;S.render.resolution_y=int(X*37/52)
        own=set(OBJ)|set(WHO);bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type=='MESH' and o not in own:o.hide_render=True
            elif o.type in('MESH','CURVE'):
                q=[(o.matrix_world@Vector(k)).x for k in o.bound_box];o.hide_render=max(q)<cx;o.visible_shadow=min(q)>cx-.3 and max(q)-min(q)<4
        bay=lambda q:-23.85<q[1]<-18.35 and q[2]<3.2
        for o in own:
            if o.type!='MESH' or o.hide_render:continue
            b=[o.matrix_world@Vector(k) for k in o.bound_box];m=sum(b,Vector())/8
            if max(q.x for q in b)-min(q.x for q in b)>3.5 or not bay(m):continue
            if m.x<1.0 if v=='cut' else m.x>-1.6:o.hide_render=True
        for o in WHO if 'WHO' in globals() else []:pass
        if not any(o.name.startswith('fill') for o in bpy.data.objects):
            for z,e in((1.8,95),(4.6,45),(12.,420),(24.,330)):
                for y in(-27,-16,-5,5):l=bpy.data.lights.new('fill','AREA');l.size=7;l.energy=e;l.color=(1,.95,.88);o=bpy.data.objects.new('fill',l);C.objects.link(o);o.location=(-14,y,z);o.rotation_euler=(0,rad(-90),0);o.visible_camera=False
"""
exec(compile(O_,'old_hull','exec'))
