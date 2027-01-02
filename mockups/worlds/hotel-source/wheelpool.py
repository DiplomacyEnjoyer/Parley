# Second round (1 January 2027, evening), pictures only: no bathing ball, a tiled pool hall under the floor of the hall in three looks, a secret room behind falling water,
# the space suits beside the shell, and the devices slimmed.  Loaded by wheelone.py when POOL=hotel|night|glass; text, run after the kit there.
POOL=os.environ['POOL'];SLIM=os.environ.get('SLIM','1')=='1';R3=os.environ.get('ROUND')=='3';FLOORW=os.environ.get('FLOORW','0')=='1'
BC=Vector((0,300,0));ZP=-3.9;ZW=-4.06;ZB=-5.25;XW=7.24
from mathutils.geometry import tessellate_polygon
# ---- tiles without any unwrapping, and walls with openings: everything from the place in space
def _nodes(n):
    t=MATS[n].node_tree;N=t.nodes;L=t.links
    def M_(op,a,b=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:L.new(v,q.inputs[i])
        return q.outputs[0]
    return N,L,M_
def tiles(n,c1,c2,g,w,h,r=.22,off=.5,gr=.006,bump=.25):
    flat(n,c1,r);N,L,M_=_nodes(n);G=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(G.outputs['Position'],s.inputs[0]);k=N.new('ShaderNodeSeparateXYZ');L.new(G.outputs['True Normal'],k.inputs[0])
    nz=M_('GREATER_THAN',M_('ABSOLUTE',k.outputs[2]),.7);nx=M_('GREATER_THAN',M_('ABSOLUTE',k.outputs[0]),M_('ABSOLUTE',k.outputs[1]));mix=lambda f,a,b:M_('ADD',M_('MULTIPLY',f,a),M_('MULTIPLY',M_('SUBTRACT',1,f),b))
    u=mix(nz,s.outputs[0],mix(nx,s.outputs[1],s.outputs[0]));v=mix(nz,s.outputs[1],s.outputs[2]);c=N.new('ShaderNodeCombineXYZ');L.new(u,c.inputs[0]);L.new(v,c.inputs[1])
    b=N.new('ShaderNodeTexBrick');b.offset=off;L.new(c.outputs[0],b.inputs['Vector'])
    for q,x in(('Color1',(*c1,1)),('Color2',(*c2,1)),('Mortar',(*g,1)),('Scale',1),('Mortar Size',gr),('Mortar Smooth',.1),('Brick Width',w),('Row Height',h)):b.inputs[q].default_value=x
    P=N['Principled BSDF'];L.new(b.outputs['Color'],P.inputs['Base Color']);B=N.new('ShaderNodeBump');B.inputs['Strength'].default_value=bump;B.inputs['Distance'].default_value=.004;B.invert=True;L.new(b.outputs['Fac'],B.inputs['Height']);L.new(B.outputs[0],P.inputs['Normal'])
def pierce(src,n,W_):  # the same material with openings: ('o',centre,direction,radius,half length) or ('b',low corner,high corner) or ('l',centre,direction,radius,half width): a lying lens
    MATS[n]=MATS[src].copy();N,L,M_=_nodes(n);G=N.new('ShaderNodeNewGeometry');P=G.outputs['Position'];tot=0
    def V_m(op,a,b):
        q=N.new('ShaderNodeVectorMath');q.operation=op;L.new(a,q.inputs[0])
        if b is not None:q.inputs[1].default_value=b
        return q.outputs['Value' if op in('LENGTH','DOT_PRODUCT') else 'Vector']
    for w in W_:
        if w[0]=='o':q=V_m('SUBTRACT',P,w[1]);a=M_('LESS_THAN',V_m('LENGTH',V_m('CROSS_PRODUCT',q,w[2]),None),w[3]);f=M_('MULTIPLY',a,M_('LESS_THAN',M_('ABSOLUTE',V_m('DOT_PRODUCT',q,w[2])),w[4]))
        else:
            s=N.new('ShaderNodeSeparateXYZ');L.new(P,s.inputs[0]);f=1
            if w[0]=='b':
                for i in range(3):f=M_('MULTIPLY',f,M_('MULTIPLY',M_('GREATER_THAN',s.outputs[i],w[1][i]),M_('LESS_THAN',s.outputs[i],w[2][i])))
            else:
                dx=M_('MAXIMUM',M_('SUBTRACT',M_('ABSOLUTE',M_('SUBTRACT',s.outputs[0],w[1][0])),w[4]),0);dz=M_('SUBTRACT',s.outputs[2],w[1][2]);f=M_('MULTIPLY',M_('LESS_THAN',M_('ADD',M_('MULTIPLY',dx,dx),M_('MULTIPLY',dz,dz)),w[3]**2),M_('GREATER_THAN',s.outputs[1],9))
        tot=M_('ADD',tot,f)
    o=N['Material Output'];X=N.new('ShaderNodeMixShader');T=N.new('ShaderNodeBsdfTransparent');L.new(o.inputs[0].links[0].from_socket,X.inputs[1]);L.new(T.outputs[0],X.inputs[2]);L.new(M_('MINIMUM',tot,1),X.inputs[0]);L.new(X.outputs[0],o.inputs[0])
def front(x,d):  # where the bow's outline, moved in by d, stands at this x, and which way it looks
    P=[Vector((*p,0)) for p in plan_(d,60) if p[1]>=9.59];P.sort(key=lambda p:p.x)
    for a,b in zip(P,P[1:]):
        if a.x<=x<=b.x and b.x>a.x:t=(x-a.x)/(b.x-a.x);e=b-a;return a.lerp(b,t),Vector((-e.y,e.x,0)).normalized()
WZ=-2.06
WINS=[]
if POOL=='hotel':
    for x,r in((-5.75,.95),(-2.95,1.34),(0,1.34),(2.95,1.34),(5.75,.95)):p,d=front(x,.35);WINS.append(('o',(p.x,p.y,WZ),tuple(d),r,1.1))
    WINS.append(('o',(7.6,6.3,WZ),(1,0,0),1.34,1.0))
elif POOL=='night' and R3:  # third round: one long eye across the whole bow, a round window to the side, a small one at the foot of the stair, and one in the floor of the pool
    WINS=[('l',(.7,12,WZ),None,1.42,4.5),('o',(7.6,6.6,WZ),(1,0,0),1.30,1.0)];p,d=front(-6.45,.35);WINS.append(('o',(p.x,p.y,WZ),tuple(d),.55,1.0))
    if FLOORW:WINS.append(('o',(.7,4.7,-5.6),(0,0,1),1.75,1.2))
elif POOL=='night':WINS=[('l',(.6,12,WZ),None,1.38,3.1)]
else:WINS=[('b',(-9,4.75,-3.72),(9,20,-.56))]
def inwin(p):
    for w in WINS:
        if w[0]=='o' and (p-Vector(w[1])).xy.length<w[3]+.45 or w[0]=='l' and p.y>9.6 and abs(p.x-w[1][0])<w[3]+w[4]+.3 or w[0]=='b' and p.y>4.5:return True
    return False
# ---- colors of the three looks
K=dict(hotel=dict(w=((.035,.16,.115),(.05,.20,.145),(.30,.36,.30),.15,.15),f=((.60,.57,.47),(.52,.49,.40),(.30,.30,.26),.10,.10),p=((.10,.36,.33),(.14,.44,.40),(.50,.56,.50),.05,.05),c=((.66,.62,.50),(.62,.58,.46),(.42,.40,.33),.15,.15)),
 night=dict(w=((.010,.022,.060),(.016,.034,.085),(.20,.13,.045),.10,.10),f=((.030,.036,.050),(.022,.028,.042),(.16,.11,.05),.60,.60),p=((.010,.07,.17),(.02,.12,.24),(.24,.17,.06),.05,.05),c=((.006,.011,.030),(.006,.011,.030),(.006,.011,.030),9.,9.)),
 glass=dict(w=((.62,.60,.52),(.56,.55,.47),(.36,.36,.31),.20,.10),f=((.50,.48,.40),(.05,.17,.12),(.28,.28,.24),.15,.15),p=((.20,.46,.42),(.26,.54,.49),(.55,.60,.54),.05,.05),c=((.52,.50,.42),(.50,.48,.40),(.40,.39,.33),.30,.30)))[POOL]
for k_,o_ in(('w',.5),('f',0),('p',0),('c',0)):tiles('P'+k_,*K[k_],off=o_,r=.14 if k_!='c' else .4)
if POOL=='night':
    N_,L__,M_=_nodes('Pc');G_=N_.new('ShaderNodeNewGeometry');v_=N_.new('ShaderNodeTexVoronoi');v_.inputs['Scale'].default_value=2.3;L__.new(G_.outputs['Position'],v_.inputs['Vector']);s_=M_('LESS_THAN',v_.outputs['Distance'],.035);P_=N_['Principled BSDF'];P_.inputs['Emission Color'].default_value=(1,.68,.28,1);L__.new(M_('MULTIPLY',s_,7),P_.inputs['Emission Strength'])
[pierce(a,a+'o',WINS) for a in('Pw','hull','creamb','brass','Pp')]
flat('stoned',(.030,.036,.036),.35);flat('goldm',(.50,.30,.09),.32,.85);flat('towelw',(.74,.71,.63),.95);mat('aqua',(.35,1,.88),.4,4.);mat('flamep',(1,.58,.20),.5,12)
def seethru(n,tint,a,streak=0):  # water seen from above; or a falling sheet
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*tint,1);g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.05;w=N.new('ShaderNodeLayerWeight');w.inputs[0].default_value=a;x=N.new('ShaderNodeMixShader')
    no=N.new('ShaderNodeTexNoise');mp=N.new('ShaderNodeMapping');ge=N.new('ShaderNodeNewGeometry');L.new(ge.outputs['Position'],mp.inputs[0]);L.new(mp.outputs[0],no.inputs['Vector'])
    if streak:
        mp.inputs['Scale'].default_value=(14,14,.55);no.inputs['Scale'].default_value=1.6;no.inputs['Detail'].default_value=4;r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.44;r.color_ramp.elements[1].position=.72;r.color_ramp.elements[1].color=(.85,.85,.85,1);r.color_ramp.elements[0].color=(.10,.10,.10,1);L.new(no.outputs[0],r.inputs[0]);d=N.new('ShaderNodeBsdfTranslucent');d.inputs[0].default_value=(.75,.92,.92,1);e=N.new('ShaderNodeBsdfDiffuse');e.inputs[0].default_value=(.75,.92,.92,1);cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.40;cr.color_ramp.elements[0].color=(.035,.055,.06,1);cr.color_ramp.elements[1].position=.74;cr.color_ramp.elements[1].color=(.62,.82,.84,1);L.new(no.outputs[0],cr.inputs[0]);L.new(cr.outputs[0],e.inputs[0]);h=N.new('ShaderNodeMixShader');h.inputs[0].default_value=.8;L.new(d.outputs[0],h.inputs[1]);L.new(e.outputs[0],h.inputs[2]);sx=N.new('ShaderNodeSeparateXYZ');L.new(ge.outputs['Incoming'],sx.inputs[0]);gt=N.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=0;L.new(sx.outputs[0],gt.inputs[0]);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY_ADD';mu.inputs[1].default_value=.9;L.new(gt.outputs[0],mu.inputs[0]);L.new(r.outputs[0],mu.inputs[2]);mn=N.new('ShaderNodeMath');mn.operation='MINIMUM';mn.inputs[1].default_value=1;L.new(mu.outputs[0],mn.inputs[0]);L.new(mn.outputs[0],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(h.outputs[0],x.inputs[2])
    else:
        mp.inputs['Scale'].default_value=(1.3,1.3,1.3);no.inputs['Scale'].default_value=2.2;no.inputs['Detail'].default_value=2;b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.35;b.inputs['Distance'].default_value=.05;L.new(no.outputs[0],b.inputs['Height']);L.new(b.outputs[0],g.inputs['Normal']);L.new(w.outputs[1],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(g.outputs[0],x.inputs[2])
    L.new(x.outputs[0],N['Material Output'].inputs[0]);MATS[n]=m
seethru('watr',(.55,.90,.88) if POOL!='night' else (.35,.72,.90),.22);seethru('fall',(.88,.97,.97),0,1)
def sheet_(polys,z,m,up=True):
    P=[Vector((*p,z)) for q in polys for p in q];T=tessellate_polygon([[Vector((*p,0)) for p in q] for q in polys]);return reg(new('sheet',P,[tuple(t) if up else tuple(t)[::-1] for t in T]),m,smooth=False)
def wall_(P,z0,z1,m,close=False):
    k=len(P);V=[Vector((*p,z)) for z in(z0,z1) for p in P];return reg(new('pwall',V,[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k if close else k-1)]),m,smooth=False)
def rrect(x0,x1,y0,y1,r,n=8):return [(cx+r*cos(a0+pi/2*i/n),cy+r*sin(a0+pi/2*i/n)) for cx,cy,a0 in((x1-r,y1-r,0),(x0+r,y1-r,pi/2),(x0+r,y0+r,pi),(x1-r,y0+r,1.5*pi)) for i in range(n+1)]
def grow(P,d):
    o=[];k=len(P)
    for i in range(k):a,b=Vector(P[i-1]),Vector(P[(i+1)%k]);e=(b-a).normalized();o.append((P[i][0]+e.y*d,P[i][1]-e.x*d))
    return o
SEC_=(-7.2,-3.4,-1.0,3.3)       # the secret room: behind the falling water
if POOL=='night':PO=[(1.3+3.75*cos(t),4.0+3.75*sin(t)) for t in np.linspace(0,2*pi,61)[:-1]]
elif POOL=='hotel':PO=rrect(-1.9,4.1,-2.6,8.7,1.0)
else:
    q_=[(6.5,4.9)]+[p for p in plan_(1.55,40) if p[1]>=4.9 and p[0]>-4.2];QB=[(5.3,4.9)]+[b for p,b in zip(plan_(1.55,40),plan_(3.0,40)) if p[1]>=4.9 and p[0]>-4.2];PO=q_+[(-4.2,q_[-1][1]-.02),(-4.2,4.9)];PB=[(max(-4.15,x),y) for x,y in QB]+[(-4.15,QB[-1][1]-.02),(-4.15,4.9)]
def room_outline():
    f=[p for p in plan_(.80,40) if p[1]>=3.7];a=f[0][0];return [(a,-5.0),(a,-1.0)]+f+[(-a,SEC_[3])]
def poolhall():
    R=room_outline();a=R[0][0];x0,x1,y0,y1=SEC_
    wall_(R,ZP-.02,-.44,'Pwo');wall_([(-a,y1),(x1,y1)],ZP,-.44,'Pw');wall_([(x1,y0),(-a,y0),(-a,-5.0),(a,-5.0)],ZP,-.44,'Pw')
    full=R+[(x1,y1),(x1,y0),(-a,y0),(-a,-5.0)]
    st=[(SX0+.005,SY0),(SX1,SY0),(SX1,SY1),(SX0+.005,SY1)];sheet_([full,PO],ZP,'Pf')
    full2=[p for p in full];c_=[p for p in plan_(.35,40) if p[1]>=-5.2];c_=[(c_[0][0],-5.2)]+c_+[(-c_[0][0],-5.2)];sheet_([c_,st[::-1]],-.445,'Pc',False)
    # the basin, deep enough to stand in up to the chest, steps to walk down into it
    pb=globals().get('PB',PO);n=len(PO);reg(new('basin',[Vector((*p,ZB)) for p in pb]+[Vector((*p,-4.5)) for p in PO]+[Vector((*p,ZP)) for p in PO],[(i+j,(i+1)%n+j,n+(i+1)%n+j,n+i+j) for i in range(n) for j in(0,n)]),'Pp',smooth=False);sheet_([pb],ZB,'Pp');sheet_([PO],ZW,'watr')
    for k_,(d0,d1,z0,z1) in enumerate(((0,.34,ZP+.045,ZP+.045),(0,0,ZP-.06,ZP+.045),(.34,.34,ZP+.045,ZP))):
        A=grow(PO,d0);B=grow(PO,d1);n=len(A);reg(new('cope',[Vector((*p,z0)) for p in A]+[Vector((*p,z1)) for p in B],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]),'trav' if POOL!='night' else 'goldm',smooth=False)
    stp={'hotel':lambda i:(-.9,3.1,-2.6,-1.9+.38*i),'glass':lambda i:(-.2,3.2,4.9,5.3+.38*i),'night':lambda i:(.1,2.5,.2,1.15+.38*i)}[POOL]
    for i in range(5):u=stp(4-i);B_(I4,*u,ZB,ZP-.24*(5-i)+.0-0*.1,'Pf' if POOL!='night' else 'Pp',bev=0)
    u=stp(0)
    for x in(u[0],u[1]):tube(curve([(x,u[2]-.30,ZP),(x,u[2]-.25,ZP+.85),(x,u[2]+.35,ZP+.80),(x,u[2]+1.6,ZP-.35),(x,u[2]+1.75,ZP-.9)],6),.024,'brass',8)
    # the stair, solid and tiled
    n=21;h=(SY1-SY0)/n
    for i in range(n):y=SY0+h*i;z=-(i+1)*3.9/n;B_(I4,SX0,SX1,y,y+h+.01,ZP if i<n-1 else ZP-.01,z,'Pf' if POOL!='night' else 'stoned',bev=0);B_(I4,SX1,SX1+.05,y,y+h,ZP,z+.03,'Pw',bev=0)
    tube([(SX1+.02,SY0,.95),(SX1+.02,SY1,-2.95),(SX1+.02,SY1+.12,-2.98)],.032,'brass',8);[tube([(SX1+.02,y,-(y-SY0)/(SY1-SY0)*3.9),(SX1+.02,y,.95-(y-SY0)/(SY1-SY0)*3.9)],.016,'white2' if POOL=='glass' else 'brass',5) for y in np.linspace(SY0+.2,SY1,11)]
    rail([(SX1+.04,SY0,0),(SX1+.04,SY1+.05,0),(SX0,SY1+.05,0)]);[(tube([(x,SY0,0),(x,SY0,1.25)],.045,'smoked',8),globe(x,SY0,1.38,.11)) for x in(SX0,SX1+.04)];light((-6.55,4.3,1.5),16,(1,.78,.48),.12)
    windows();falls();secretroom();showers();LOOKS[POOL]()
def windows():
    for w in WINS:
        if w[0]=='o':
            M=aimz(w[1],w[2]);r=w[3];L_(M,[(r+.01,-.50),(r+.01,.62)],'copperd',48)
            for z,t,m in((-.47,.085,'brass'),(.50,.11,'copperd')):put(tube([(r*1.03*cos(a),r*1.03*sin(a),z) for a in np.linspace(0,2*pi,49)],t,m,8),M)
        elif w[0]=='l':
            c,_,_,r,hw=w[1:] if len(w)==6 else (w[1],0,0,w[3],w[4]);o=[(c[0]+hw+r*cos(t),c[2]+r*sin(t)) for t in np.linspace(-pi/2,pi/2,20)]+[(c[0]-hw-r*cos(t),c[2]-r*sin(t)) for t in np.linspace(-pi/2,pi/2,20)];I=[];J=[]
            for k in range(len(o)):  # many points along the straight edges, so that the frame follows the bow
                p,q=o[k],o[(k+1)%len(o)];m=14 if abs(p[0]-q[0])>1 else 1
                for j in range(m):x=p[0]+(q[0]-p[0])*j/m;z=p[1]+(q[1]-p[1])*j/m;I.append(Vector((*front(x,.86)[0][:2],z)));J.append(Vector((*front(x,-.02)[0][:2],z)))
            loft([[a,b] for a,b in zip(I,J)],'copperd',True);tube(I+[I[0]],.085,'goldm',8);tube(J+[J[0]],.11,'copperd',8)
        else:
            z0,z1=w[1][2],w[2][2];P=[p for p in plan_(.55,40) if p[1]>=4.75];P=[(P[0][0],4.75)]+P+[(P[-1][0],4.75)]
            for z in(z0,z1,z1-.95):tube([Vector((*p,z)) for p in P],.06 if z in(z0,z1) else .03,'white2',7)
            L=[0]
            for a,b in zip(P,P[1:]):L.append(L[-1]+(Vector(b)-Vector(a)).length)
            k=round(L[-1]/1.45)
            for i in range(k+1):s=L[-1]*i/k;j=min(len(P)-2,max(0,int(np.searchsorted(L,s))-1));t=(s-L[j])/max(1e-6,L[j+1]-L[j]);p=Vector(P[j]).lerp(Vector(P[j+1]),t);tube([(*p,z0),(*p,z1)],.045,'white2',7)
            for z,m in((z0,'trav'),(z1,'trav')):
                A=[p for p in plan_(.84,40) if p[1]>=4.75];B=[p for p in plan_(.12,40) if p[1]>=4.75];k=min(len(A),len(B));loft([[Vector((*a,z)),Vector((*b,z))] for a,b in zip(A[:k],B[:k])],m)
def falls():  # a wall of dark stone with water running down it; the way in is behind the water
    x0,x1,y0,y1=SEC_;c=1.35;w=.58;zt=-1.78
    for a,b,z0,z1 in((y0,c-w,ZP,-.44),(c+w,y1,ZP,-.44),(c-w,c+w,zt,-.44)):B_(I4,x1-.14,x1,a,b,z0,z1,'stoned',bev=0)
    for z in np.arange(ZP+.28,-1.3,.31):[B_(I4,x1,x1+.045,a,b,z,z+.27,'stoned',bev=0) for a,b in((y0+.15,c-w-.03),(c+w+.03,y1-.15))]
    V=[Vector((x1+.16+.05*sin(y*3),y,z)) for z in(ZP,-1.16) for y in np.linspace(y0+.15,y1-.15,40)];reg(new('fallw',V,[(i,i+1,41+i,40+i) for i in range(39)]),'fall')
    B_(I4,x1,x1+.26,y0+.10,y1-.10,-1.18,-1.02,'goldm',bev=.01);B_(I4,x1+.01,x1+.42,y0+.15,y1-.15,ZP+.002,ZP+.014,'goldm',bev=0);light((x1+.9,1.35,-1.0),16,(.75,.95,1),.3)
def secretroom():
    x0,x1,y0,y1=SEC_;B_(I4,x0,x1-.14,y0+.02,y1-.02,ZP,ZP+.006,'ox',bev=0)
    for a,b,c_,d in((x0,x0+.05,y0,y1),(x0,x1-.13,y0+.01,y0+.06),(x0,x1-.13,y1-.06,y1-.01)):B_(I4,a,b,c_,d,ZP,-.5,'goldt',bev=0)
    for a,b in((y0,.77),(1.93,y1)):B_(I4,x1-.19,x1-.14,a,b,ZP,-.5,'goldt',bev=0)
    B_(I4,x1-.19,x1-.14,.77,1.93,-1.78,-.5,'goldt',bev=0);maptable(Tr(-5.55,1.35,ZP),1.2)
    for n,x,y in(('austria:relax',-6.3,2.35),('russia:lapel',-6.45,.75),('italy:welcome',-4.9,2.6)):who(n,(x,y,ZP),(-5.5,1.35))
    for x,y in((-6.9,2.9),(-6.9,-.6),(-3.9,-.6),(-3.9,2.95),(-5.4,-.75)):L_(Tr(x,y,ZP),[(.10,0),(.10,.03),(.02,.06),(.02,1.0),(.06,1.05),(0,1.05)],'brass',14);L_(Tr(x,y,ZP+1.05),[(.035,0),(.035,.22),(0,.22)],'towelw',10);L_(Tr(x,y,ZP+1.28),[(0,0),(.018,.03),(0,.10)],'flamep',8);light((x,y,ZP+1.50),7,(1,.62,.28),.08)
    light((-5.5,1.35,-1.1),26,(1,.66,.34),.35)
tiles('goldt',(.34,.17,.045),(.44,.24,.07),(.10,.05,.02),.05,.05,r=.28,off=0)
def showers():  # the back left corner: one man under the shower, towels on hooks, the sign on a side wall
    v=Vector(PEYE);x=-6.35
    for i,y in enumerate((-4.2,-2.9)):
        tube(curve([(-7.15,y,-2.9),(-7.10,y,-1.75),(-6.8,y,-1.55),(x,y,-1.58)],6),.022,'brass',8);L_(Tr(x,y,-1.66),[(.02,.07),(.14,.0),(.14,-.02),(0,-.02)],'brass',24)
        if i==0:[put(tube([(0,0,0),(0,0,-2.1)],.0028,'waterl',3),Tr(x,y,-1.70)@Tr(.11*cos(k*2.4)*((k+1)/22)**.5,.11*sin(k*2.4)*((k+1)/22)**.5,0)) for k in range(22)]
    man('shower',Tr(x,-4.2,ZP)@Rz(-60),v);B_(I4,-5.05,-3.6,-1.50,-1.08,ZP+.40,ZP+.47,'cedar',bev=.01);[B_(I4,a,a+.07,-1.46,-1.12,ZP,ZP+.40,'cedar2',bev=0) for a in(-4.95,-3.77)];man('bench',Tr(-4.3,-1.30,ZP+.02)@Rz(180),v)
    for i,a in enumerate((-4.9,-4.45,-4.0,-3.6)):put(tube([(0,0,0),(0,-.08,-.01),(0,-.10,.05)],.011,'brass',5),Tr(a,-1.0,-2.15));L_(Tr(a,-1.09,-3.12)@Matrix.Diagonal((1,.42,1,1)),spl([(.22,0),(.19,.35),(.15,.65),(.18,.82),(.05,.95),(0,.95)],3),'towelw',12)
    Q=Matrix(((0,0,1,-7.20),(1,0,0,-1.9),(0,1,0,-2.1),(0,0,0,1))) if 0 else Matrix(((0,0,1,-XW+.03),(1,0,0,-1.85),(0,1,0,-2.25),(0,0,0,1)));SIGNP(Q);light((-5.6,-3.1,-1.0),30,(1,.84,.62),.3);globe(-5.6,-3.1,-.95,.12,top=-.44)
def lounger(M):
    p=[(0,-.95,.34),(0,.15,.34),(0,.95,.86)]
    for s in(-1,1):put(tube([(s*.30,y,z) for _,y,z in p],.022,'brass',6),M);[put(tube([(s*.30,y,0),(s*.30,y,z)],.018,'brass',5),M) for y,z in((-.85,.34),(.15,.34),(.75,.70))]
    for (_,a,c_),(_,b,d) in zip(p,p[1:]):loft([[M@Vector((x,a,c_+.02)),M@Vector((x,b,d+.02))] for x in(-.30,.30)],'towelw');loft([[M@Vector((x,a,c_+.09)),M@Vector((x,b,d+.09))] for x in(-.30,.30)],'towelw');[loft([[M@Vector((x,a,c_+.02)),M@Vector((x,b,d+.02))],[M@Vector((x,a,c_+.09)),M@Vector((x,b,d+.09))]],'towelw') for x in(-.30,.30)]
def waterlamps(P,e=20,c=(.45,1,.90)):
    for x,y,dx,dy in P:L_(aimz((x,y,-4.6),(dx,dy,0)),[(.13,0),(.13,.02),(0,.02)],'aqua',18);light((x+dx*.5,y+dy*.5,-4.55),e,c,.2)
def l_hotel():
    v=Vector(PEYE);xa,xb=-2.55,4.75;Y=(-2.2,1.0,4.2,7.4)
    arc_=[(1.1+3.65*cos(t),-1.42+.88*sin(t)) for t in np.linspace(pi,0,25)];loft([[Vector((x,y,z)) for x,z in arc_] for y in np.linspace(-5,9.2,12)],'Pc')
    for x in(xa,xb):
        for y in Y:L_(Tr(x,y,ZP),[(.20,0),(.20,.10),(.14,.16),(.115,.30),(.10,2.15),(.14,2.20),(.12,2.24),(.22,2.44),(.22,2.50)],'white2',18);L_(Tr(x,y,ZP),[(.145,.16),(.15,.2),(.145,.24)],'brass',18);globe(x+(.30 if x<0 else -.30),y,-1.95,.11);tube([(x,y,-1.9),(x+(.30 if x<0 else -.30),y,-1.75)],.014,'brass',5);light((x+(.45 if x<0 else -.45),y,-2.0),13,(1,.80,.52),.15)
        B_(I4,x-.14,x+.14,-5,9.2,-1.45,-1.30,'white2',bev=0);B_(I4,x-.05,x+.05,-5,9.2,-1.32,-.44,'Pw',bev=0)
    for y in Y:tube([(x,y,z-.03) for x,z in arc_],.06,'white2',7)
    waterlamps([(-1.88,y,1,0) for y in(-.5,2.6,5.7)]+[(4.08,y,-1,0) for y in(-.5,2.6,5.7)],34);[lounger(Tr(6.15,y,ZP)@Rz(0)) for y in(-.2,2.0,4.2)]
    man('bath',Tr(.2,5.3,ZW-.30)@Rz(180),v);man('bath',Tr(2.9,2.6,ZW-.30)@Rz(165),v);man('bench',Tr(6.25,-3.1,ZP+.02)@Rz(100),v,5);B_(I4,6.0,6.5,-3.8,-2.4,ZP+.40,ZP+.47,'cedar',bev=.01);who('france:table',(-1.0,9.9,ZP),(2.5,13));who('turkey:stand',(.3,10.1,ZP),(2.5,13));light((1.1,10.6,-.9),30,(1,.82,.56),.3);light((6.0,2,-.9),18,(1,.82,.56),.3);light((-4.3,7,-.9),22,(1,.82,.56),.3)
def l_night():
    v=Vector(PEYE);waterlamps([(1.3+3.72*cos(t),4.0+3.72*sin(t),-cos(t),-sin(t)) for t in np.linspace(.2,2*pi+.2,9)[:-1]],30,(.25,.72,1))
    for t in np.linspace(0,2*pi,13)[:-1]:
        x,y=1.3+5.0*cos(t),4.0+5.0*sin(t)
        if -2.9<x<6.9 and y<8.2:L_(Tr(x,y,ZP),[(.07,0),(.07,.16),(0,.16)],'towelw',12);L_(Tr(x,y,ZP+.17),[(0,0),(.02,.03),(0,.11)],'flamep',8);light((x,y,ZP+.45),3.0,(1,.60,.26),.06)
    for y in(-1.0,2.0,5.0):lounger(Tr(6.55,y,ZP)@Rz(0)) if y!=2.0 else None
    for x in(-2.2,4.8):[put(tube([(0,0,0),(0,0,z)],.02,'goldm',6),Tr(x,-4.85,ZP)) for z in(1.7,)];globe(x,-4.85,-2.1,.12);light((x,-4.5,-2.0),16,(1,.66,.32),.15)
    man('bath',Tr(-.3,5.6,ZW-.30)@Rz(180),v);man('bath',Tr(3.2,5.0,ZW-.30)@Rz(160),v);B_(I4,4.0,5.6,-4.75,-4.3,ZP+.40,ZP+.47,'cedar2',bev=.01);man('bench',Tr(4.8,-4.5,ZP+.02)@Rz(0),v,5);who('austria:relax',(-1.4,10.2,ZP),(1,14));who('france:table',(3.2,10.3,ZP),(1,14));light((.9,10.8,-3.3),9,(1,.66,.34),.3)
def l_glass():
    v=Vector(PEYE);waterlamps([(x,4.93,0,1) for x in(-3.4,-1.6,4.2,5.8)],30)
    for y in np.arange(-4.4,11,1.55):  # the iron ribs of the hall go on down here
        hw=7.12 if y<9.4 else 6.2;tube([(hw*cos(t)*abs(cos(t))**-.35 if 0 else hw*(1 if cos(t)>0 else -1)*abs(cos(t))**.45,y,-3.0+2.5*abs(sin(t))**.55) for t in np.linspace(0,pi,33)],.05,'white2',6) if y>40 else tube([(x_,y,-.52) for x_ in(-3.3 if y>-1 else -7.1,7.1)],.05,'white2',6)
    for x,y,h,s in((6.5,2.9,2.2,1),(-4.9,11.0,0,2),(6.6,-4.3,2.2,3)):
        if h:palm(x,y,h,11,1.25,s,ZP+.4);L_(Tr(x,y,ZP),[(.30,0),(.36,.45),(.40,.48),(.30,.48),(0,.42)],'brass',20)
    [lounger(Tr(x,2.3,ZP)@Rz(a)) for x,a in((-1.6,6),(.0,0))];[(globe(x,y,-1.25,.13,top=-.5),light((x,y,-1.45),30,(1,.84,.60),.2)) for x,y in((-1.5,1.5),(3.4,1.5),(-1.5,-3.2),(3.4,-3.2))];light((1,8.6,-.9),30,(1,.86,.64),.4)
    man('bath',Tr(-2.2,8.0,ZW-.30)@Rz(180),v);man('bath',Tr(4.3,8.0,ZW-.30)@Rz(165),v);B_(I4,6.3,6.85,-1.8,1.0,ZP+.40,ZP+.47,'cedar',bev=.01);man('bench',Tr(6.6,-.3,ZP+.02)@Rz(95),v,5);who('france:table',(4.1,3.8,ZP),(1,14));who('austria:relax',(5.1,3.6,ZP),(1,14))
LOOKS=dict(hotel=l_hotel,night=l_night,glass=l_glass)
PEYE=dict(hotel=(1.0,-4.2,-2.2),night=(1.0,-3.0,-2.15),glass=(1.3,-.3,-2.15))[POOL]
def SIGNP(Q):
    sign(Q)
    Q=Matrix(((-1,0,0,0),(0,0,1,-4.97),(0,1,0,-2.3),(0,0,0,1)))@Tr(-1.1,0,0);flatmap(Q,1.9);frame(Q,1.9,1.74,.06,'goldm',.03);light((1.1,-3.6,-1.1),14,(1,.84,.62),.3)
def under(M,R,m):  # a flat belly for the lookout, so that it hangs less into the pool's view
    L_(M,spl([(0,-.95),(.5*R/2.95,-.93),(1.8*R/2.95,-.72),(R*.97,-.25),(R,-.06)],5),m,48);L_(M,[(R+.02,-.30),(R+.05,-.26),(R+.05,-.06),(R+.02,-.02)],'brass',48)
FE=Vector((-13,-27,9.5));FA=Vector((2,4,1.5))
def visor():  # one looks out of a diver's helmet: a fixed frame that helps against motion sickness
    d=(FA-FE).normalized();M=Matrix.Translation(FE+d*.20)@(-d).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((1.28,.86,1,1))
    put(_lathe([(.150,.0),(.154,.012),(.165,.014),(.172,.0),(.175,.02),(.30,.10),(.34,.25)],'copperd',n=72),M);put(tube([(.153*cos(a),.153*sin(a),.006) for a in np.linspace(0,2*pi,73)],.0055,'brass',8),M);rivets([tuple(M@Vector((.19*cos(a),.19*sin(a),.030))) for a in np.linspace(0,2*pi,21)[:-1]],'brass',.0045);light(tuple(FE-d*.05+Vector((0,0,.03))),.12,(1,.85,.65),.02)
# ---- suits where one goes outside: the gallery, on both sides of the shell's door
def suits():
    for i,x in enumerate((-6.9,-6.2,-5.5,-1.9,-1.2,-.5,.2)):suit(At(x,-9.55,3.3,0),'p%d'%(i+1))
def floater():
    k=len(OBJ);suit(I4,'p4');bpy.context.view_layer.update();F=Tr(2.6,17.2,-3.4)@Rz(150)@Ry(16)@Rx(-12);[setattr(o,'matrix_world',F@o.matrix_world) for o in OBJ[k:]];tube(curve([tuple(F@Vector((0,-.3,1.1))),(4.6,19.5,-1.5),(8.5,17,2.0),(10,9,5)],12),.018,'towelw',5);light((2.0,15.2,-1.4),60,(1,.9,.74),.3)
def devices():
    backmap();cost('suits (7)',suits);cost('organ',organ,At(2.6,-9.18,3.3,0));light((2.0,-7.3,6.1),46,(1,.80,.52),.4);light((-3.4,-7.6,5.9),30,(1,.80,.52),.4);cost('scrubber',scrubber,At(-4.9,2.1,0,-60));cost('voice recorder',telegraphone,Tr(-3.8,-12.9,.796)@Tr(.46,.32,0)@Rz(-28));light((-2.6,-11.6,2.3),20,(1,.80,.52),.2);cost('mirror',seer,SHM@Tr(2.02*sin(rad(-52)),2.02*cos(rad(-52)),1.72)@Rz(180+52)@Rx(90));PLANV or floater()
    if 'outfloat' in VIEWS:visor()
    if 'sun' in VIEWS or OUT or 'outfloat' in VIEWS:
        M=Matrix.Translation((11.3,-11.3,2.0));d=Vector(SUNV_).normalized();B=M@d.to_track_quat('Z','Y').to_matrix().to_4x4();cost('sun engine',sunengine,B);tube([(8.0,-9.0,-.7),(11.3,-11.3,-.6),(11.3,-11.3,1.9)],.13,'hull',8);tube([(8.0,-9.6,-3.0),(11.3,-11.3,-.6)],.10,'hull',7)
RATIO={'suits (7)':.15,'organ':.16,'scrubber':.35,'voice recorder':.14,'mirror':.5,'sun engine':.5}
def cost(n,f,*a):
    k=len(OBJ);f(*a);bpy.context.view_layer.update()
    if SLIM:
        for o in OBJ[k:]:
            if o.type=='MESH' and sum(len(p.vertices)-2 for p in o.data.polygons)>40:
                import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);b.to_mesh(o.data);b.free();m=o.modifiers.new('d','DECIMATE');m.ratio=max(RATIO.get(n,.3),14/len(o.data.polygons))
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();print('TRI',n,sum(len(p.vertices)-2 for o in OBJ[k:] for p in o.evaluated_get(dg).data.polygons),flush=True)
PARTS=[(globals().get(f.__name__,f),n) for f,n in PARTS if n not in('tub','st','bt')]+[(poolhall,'ph')]
