# A rough idea only: an open deck round the stern, with the sidecar in davits (DECK=side) or the kite basket (DECK=kite). Loaded by plan_lux.py after the stern.
DK=os.environ['DECK'];ea=lambda t,a=5.95,b=7.3:(a*cos(t),-28.0+b*sin(t));TD9=[pi+.14+(pi-.28)*i/48 for i in range(49)]
ED=[ea(t) for t in TD9];IN9=[(5.5*cos(t),-25.6+5.3*sin(t)) for t in TD9]
plain_(reg(new('dk',[(x,y,.0) for x,y in ED+IN9],[(i,i+1,50+i,49+i) for i in range(48)]),'mahog2',smooth=False))
reg(new('dku',[(x,y,-.22) for x,y in ED+IN9],[(i,i+1,50+i,49+i) for i in range(48)]),'upper2',smooth=False)
reg(new('dkf',[(x*1.005,y-.01,z) for x,y in ED for z in(-.24,.03)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(48)]),'upper2')
for z,q in((-.22,.03),(.02,.03)):tube([(x*1.008,y-.02,z) for x,y in ED],q,'gilt',6)
g0,g1=21,27   # the gate in the rail, in the middle of the stern
for a,b in((0,g0),(g1,48)):balu([(x*.985,y+.06,0) for x,y in ED[a:b+1]])
for i in(6,15,33,42):x,y=ED[i];tube([(x*.97,y+.1,-.2),(x*.8,y+1.6,-1.0),(x*.62,y+3.2,-1.15)],.045,'upper2',8)
for x,y,s in((-3.9,-31.2,63),):potp(x,y,1.5,s,0,.7)
if DK=='side':
    SYd=-37.3
    for s in(-1,1):tube([(s*1.25,-34.7,0),(s*1.25,-34.8,1.7),(s*1.22,-35.3,2.75),(s*1.1,-36.3,3.2),(s*1.0,-37.3,3.15)],.055,'gilt',10);tube([(s*1.0,-37.3,3.15),(s*.95,-37.3,.95)],.014,'mahog2',5)
    Md9=Matrix.Translation(Vector((-2.6,SYd,-.15)))@Matrix.Rotation(pi/2,4,'Y')   # a boat-shaped car, cotton over hoops, like a small sister of the ship's balloon
    o=L_(Md9,[(0,0),(.35,.18),(.72,.75),(.95,1.6),(1.0,2.6),(.95,3.5),(.72,4.4),(.35,5.0),(0,5.2)],'cream3',32)
    for v in o.data.vertices:
        w=o.matrix_world@v.co
        if w.z>.42:w.z=.42
        v.co=o.matrix_world.inverted()@w
    rim=[(2.45*cos(t),SYd+.90*sin(t),.44) for t in np.linspace(0,2*pi,49)];tube(rim,.075,'mahog',8);tube([(x*1.02,y,z-.13) for x,y,z in rim],.02,'gilt',6)
    reg(new('fl9',[(2.2*cos(t),SYd+.74*sin(t),.425) for t in np.linspace(0,2*pi,40)[:-1]],[tuple(range(39))]),'rugg',smooth=False)
    L_(Tr(0,SYd,.3),[(0,0),(.2,0),(.1,.1),(.09,.7),(.45,.74),(.47,.79),(0,.79)],'mahog2',28);B_(I4,-.6,.6,-36.45,-35.25,-.03,.02,'mahog2',bev=.01)
else:
    BK=Vector((0,-60,.2));HK=Vector((0,-34.9,.9));L_(Tr(0,-34.6,0),[(0,0),(.34,0),(.30,.12),(.18,.2),(.18,.75),(.3,.82),(.3,.9),(0,.9)],'gilt',24)   # the winch at the gate
    KS9=[Vector((0,-76-10*i,7.5+4.5*i)) for i in range(3)]
    tube([HK,BK+Vector((0,0,2.3)),KS9[0]],.022,'mahog2',6);tube(KS9,.022,'mahog2',6)
    for s in(-1,1):
        for t in(-1,1):tube([BK+Vector((s*.55,t*.55,.55)),BK+Vector((0,0,2.3))],.014,'mahog2',5)
    L_(Matrix.Translation(BK-Vector((0,0,.5))),[(0,0),(.62,0),(.74,.5),(.80,1.05),(.74,1.05),(.58,.06),(0,.06)],'ash',28);tube([(BK.x+.8*cos(t),BK.y+.8*sin(t),BK.z+.56) for t in np.linspace(0,2*pi,33)],.06,'mahog',8)
    for c9 in KS9:   # box kites with wings, as of about 1901
        for dy in(-1.5,1.5):
            Pk9=[(-1.7,-.9),(1.7,-.9),(1.7,.9),(-1.7,.9)]
            for i in range(4):
                a,b=Pk9[i],Pk9[(i+1)%4];reg(new('kt',[(c9.x+a[0],c9.y+dy-.7,c9.z+a[1]),(c9.x+b[0],c9.y+dy-.7,c9.z+b[1]),(c9.x+b[0],c9.y+dy+.7,c9.z+b[1]),(c9.x+a[0],c9.y+dy+.7,c9.z+a[1])],[(0,1,2,3)]),'cream3',smooth=False)
            for s in(-1,1):reg(new('kw',[(c9.x+s*1.7,c9.y+dy-.7,c9.z+.9),(c9.x+s*1.7,c9.y+dy+.7,c9.z+.9),(c9.x+s*3.9,c9.y+dy+.5,c9.z+1.7)],[(0,1,2)]),'cream3',smooth=False)
        for s in(-1,1):
            for z in(-.9,.9):tube([(c9.x+s*1.7,c9.y-2.3,c9.z+z),(c9.x+s*1.7,c9.y+2.3,c9.z+z)],.035,'mahog2',5)
