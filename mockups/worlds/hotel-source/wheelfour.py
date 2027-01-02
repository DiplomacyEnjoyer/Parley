# Fourth round (2 January 2027, later), pictures only: the night pool goes back to the second round's picture, which Sean called perfect; only the lockable door is added and the wall behind the falling water is solid.
# Outside, three ways to have the map: OUTMAP=arm|helmet|folder (view outmap).  Loaded after wheelnight.py with POOL=night ROUND=4.
PO=[(1.3+3.75*cos(t),4.0+3.75*sin(t)) for t in np.linspace(0,2*pi,61)[:-1]];PB=[(1.3+3.45*cos(t),4.0+3.45*sin(t)) for t in np.linspace(0,2*pi,61)[:-1]]  # the bottom a little narrower: the hull curves in there
PEYE=(1.0,-3.0,-2.15);showers,floater=_r2['showers'],_r2['floater'];OUTMAP=os.environ.get('OUTMAP')
def secretroom():  # no room: dark stone closes the gap behind the water
    B_(I4,SEC_[1]-.14,SEC_[1],1.35-.58,1.35+.58,ZP,-1.78,'stoned',bev=0)
def doorwall():
    yf=front(XS,.80)[0].y
    for x in(XS,XS+.16):wall_([(x,SEC_[3]),(x,yf+.05)],ZP,-.44,'Pwd')
    light((-6.5,9.6,-1.3),9,(1,.66,.34),.15);globe(-6.5,9.6,-1.1,.11,top=-.44)
    Q=Tr(XS+.08,DY,DZ)@Ry(90);L_(Q,[(1.06,-.10),(1.06,.10)],'goldm',48);[put(tube([(1.09*cos(t),1.09*sin(t),z) for t in np.linspace(0,2*pi,49)],.055,'goldm',8),Q) for z in(-.09,.09)]
    D=Tr(XS+.22,DY-1.06,DZ)@Rz(float(os.environ.get('GATE','0')))@Tr(0,1.06,0)@Ry(90);c=lambda r,x=0,n=48:[(x+r*cos(t),r*sin(t)) for t in np.linspace(0,2*pi,n+1)[:-1]];[put(sheet_([c(1.03),c(.31,-.50)[::-1]],z,'copperd',z>0),D) for z in(-.04,.04)];put(tube([(1.03*cos(t),1.03*sin(t),0) for t in np.linspace(0,2*pi,49)],.045,'copperd',8),D);put(tube([(-.50+.31*cos(t),.31*sin(t),0) for t in np.linspace(0,2*pi,49)],.055,'goldm',8),D);[put(tube([(.98*cos(t),.98*sin(t),z) for t in np.linspace(0,2*pi,49)],.022,'goldm',6),D) for z in(-.045,.045)]
    if KNOCK:who('italy:welcome',(-6.72,10.15,ZP),(-3,10));light((-6.0,9.6,-1.9),10,(1,.8,.55),.15)
def poolhall():
    k=len(OBJ);_r2['poolhall']();doorwall();bpy.context.view_layer.update();print('TRI pool hall, not slimmed',sum(len(p.vertices)-2 for o in OBJ[k:] if o.type=='MESH' for p in o.data.polygons),flush=True)
# ---- at the ring, seen by oneself
FE=Vector((-4.6,-42.9,13.15));FA=Vector((-2.6,-20.,7.6))
def mitt(C,p,d,s):  # a rubber mitten: palm, four fingers in one, a thumb
    q=Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4();M=C@Matrix.Translation(p)@q
    L_(M@Matrix.Diagonal((1,.62,1,1)),spl([(.0,-.05),(.046,-.03),(.052,.02),(.050,.07),(.036,.115),(0,.13)],4),'rubber',20);put(tube(curve([(s*.03,0,-.01),(s*.068,-.01,.03),(s*.072,-.015,.075)],5),.017,'rubber',9),M);L_(M,[(.058,-.075),(.066,-.065),(.066,-.045),(.056,-.035)],'brass',24)
def sleeve(C,a,b):put(tube(curve([a,Vector(a).lerp(Vector(b),.5)+Vector((0,-.012,0)),b],8),.058,'suit',18),C)
def outmap():
    C=Matrix.Translation(FE)@(FA-FE).to_track_quat('-Z','Y').to_matrix().to_4x4();
    def face(p,roll=0):
        z=-Vector(p).normalized();x=Vector((0,1,0)).cross(z).normalized();y=z.cross(x);return C@Matrix.Translation(p)@Matrix((x,y,z)).transposed().to_4x4()@Rz(roll)
    visor();light(tuple(C@Vector((.15,.12,-.12))),.55,(1,.90,.74),.05)
    if OUTMAP=='arm':
        a,b=(-.44,-.33,-.36),(-.02,-.145,-.50);d=Vector(b)-Vector(a);sleeve(C,a,b);mitt(C,Vector(b)+d.normalized()*.07,d,-1);p=Vector((-.155,-.108,-.370));M=face(p,12);flatmap(M@Tr(0,0,.012),.165,'maplit');frame(M@Tr(0,0,.012),.165,.1507,.009,'brass',.022);B_(M,-.088,.088,-.08,.08,-.02,.0,'copperd',bev=.006)
        for t in(.30,.72):q=Vector(a).lerp(Vector(b),t);L_(C@Matrix.Translation(q)@d.to_track_quat('Z','Y').to_matrix().to_4x4(),[(.060,-.014),(.066,-.012),(.066,.012),(.060,.014)],'smoked',22)
    if OUTMAP=='helmet':
        p=Vector((0,-.070,-.185));M=face(p);flatmap(M@Tr(0,0,.004),.076,'maplit');frame(M@Tr(0,0,.004),.076,.0694,.004,'brass',.01)
    if OUTMAP=='folder':
        for s in(-1,1):
            M=face((s*.107,-.137,-.43),0)@Ry(-s*6);B_(M,-.104,.104,-.105,.105,-.012,0,'redl' if 'redl' in MATS else 'ox',bev=.004)
            if s<0:flatmap(M@Tr(0,0,.004),.190,'maplit')
            else:
                B_(M,-.095,.095,-.096,.096,0,.003,'paperw',bev=0);[B_(M,-.078,.078 if i%3 else .02,.074-.019*i,.0762-.019*i,.003,.0036,'inkl',bev=0) for i in range(9)]
            h=Vector((s*.235,-.205,-.41));sleeve(C,(s*.44,-.42,-.26),tuple(h));mitt(C,h+Vector((-s*.022,.022,-.02)),(-s*.55,.55,-.5),-s)
m_=MATS['livemap'].copy();MATS['maplit']=m_;N_=m_.node_tree.nodes;i_=[n for n in N_ if n.type=='TEX_IMAGE'][0];e_=N_.new('ShaderNodeEmission');e_.inputs[1].default_value=.75;m_.node_tree.links.new(i_.outputs[0],e_.inputs[0]);m_.node_tree.links.new(e_.outputs[0],[n for n in N_ if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
flat('paperw',(.80,.74,.60),.9);flat('inkl',(.10,.07,.05),.9)
PARTS=[(globals().get(f.__name__,f),n) for f,n in PARTS]+([(outmap,'om')] if OUTMAP else [])
