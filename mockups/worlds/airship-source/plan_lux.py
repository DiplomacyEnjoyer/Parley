# Plan 1 refitted as an ocean liner: the layout of plan_one.py, every room in mahogany, white, gilt and painted ceilings, no bare rafters, no opening in the saloon floor. Concept pictures only.
#   VIEW=table,saloon,dine,star,under,balc,walk SPP=8 SIZE=900 PRE=lux python3 plan_lux.py view -> /tmp/bld/out/lux_<view>.png      needs /tmp/bld/ceil_oval.png, ceil_silk.png (liner_ceilings.py) and portraits (plan_lux_art.py)
import os
BUILD=bool(os.environ.get('BUILD'))   # the playable world: lux_build.py takes over after the model is made
os.environ['FLEX']='opera';os.environ.setdefault('FLATBOW','1');os.environ.setdefault('PRE','lux');_d0=os.path.dirname(os.path.abspath(__file__));P_=open(os.path.join(_d0,'plan_one.py')).read()
def lux(s):
    def cut(a,b,new):
        nonlocal s;i=s.index(a);j=s.index(b,i+1);s=s[:i]+new+s[j:]
    def r(a,b,n=1):
        nonlocal s;assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
    r("ZG=3.1;","ZG=3.95;");i=s.index("# ================================================================ the hull\n");s=s[:i]+'BUILD=%r\nWOODF=%r\n'%(BUILD,WOODF)+KITX+s[i:]
    r("if c.z<6.6 and YB-.1<c.y<YF","if c.z<7.7 and YB-.1<c.y<YF");r("if c.z<5.0 and abs(c.x)<2.95 and -26.0<c.y<YB:","if c.z<8.3 and abs(c.x)<6.3 and -26.0<c.y<YB:");r("TYC,TYL,TXW=-11.6","TYC,TYL,TXW=-17.6")
    r("lv=[(.10,-.74),(.62,.1),(.95,1.5),(.95,2.9),(.62,4.4),(.1,5.75)]","lv=[(.10,-.74),(.62,.1),(.95,1.5),(.95,3.1),(.62,4.9),(.1,6.35)]")
    r("V+=[(*a,5.72),(*b,max(5.95,hz(*b)+.3))]","V+=[(*a,6.33),(*b,max(6.6,hz(*b)+.3))]")
    r("N,SY0,SRUN,SX=17,1.3,5.4,","N,SY0,SRUN,SX=22,1.5,5.6,")
    # the table stands on turned legs again
    cut("    for s in(-1,1):\n        lattice((s*1.35,-1.5,.78)","    for x,y,a in()and","    for s in(-1,1):\n        for t in(-1,1):L_(Tr(s*1.5,t*1.35,0),[(0,0),(.07,0),(.10,.05),(.07,.12),(.06,.20),(.12,.42),(.13,.52),(.08,.66),(.12,.74),(.12,.82),(0,.82)],'mahog2',16)\n")
    cut("def czz(x,y)","# ================================================================ the saloon",CEILF)
    cut("def panel(x0,x1,y,z0,z1,m='sail',dx=.9)","panel(-W,-2.3,YB,ZG,6.4)",PANEL)
    cut("panel(-W,-2.3,YB,ZG,6.4)","light((0,-5.0,5.4)",BACKW)
    cut("[rail([(k*(W-1.44),-4.0,ZG)]","# back wall of the gallery",FRONTB)
    cut("for sd in(-1,1):   # one stair on either side","# ---------------- the gallery above",STAIRX)
    # the saloon
    cut("czl=lambda x:","WY,WRR=","czl=lambda x:3.40   # the top of the windows; the ceiling inside is CZS\n")
    r("((rect(SW,S1,YB),ring(WY,WRR)),(st_,ring(SY,SR)))","((rect(SW,S1,YB),None),(st_,ring(SY,SR)))");r("\nwell_(WY,WRR)\n","\n");r("main_=rot([","exec(WOODF);main_=rot([");r("/tmp/bld/of_beige.png","/tmp/bld/lf_map.png");r("(p.x/16+.5,p.y/16+.5)","(p.x/4,p.y/4)");r("slab(q,-.14,0,'ash',0);tiles(","slab(q,-.14,0,'ash',0);plain_(")
    r("b=Vector((p.x*.86,p.y if","b=Vector((p.x*(1.035 if abs(OUTL[i][0])>SW-.01 else .86),p.y if");r("tiles(slab(P_,.001,.008,'ash',0,hole=hl))","(wood_ if hl is None else plain_)(slab(P_,.001,.008,'ash',0,hole=hl))")
    r("((0,-.12),(.30,.5),(.52,1.5),(.50,2.7),(.28,3.6),(0,4.35))","((0,-.12),(.28,.5),(.50,1.4),(.46,2.5),(.12,3.45))");r("for z in(.5,1.5,2.7,3.6):\n    run=[]","for z in(.64,1.9,3.38):\n    run=[]")
    r("rail([tuple(atw(i,-.10,0)) for i in range(1,n_-1)],1.0,m='mahog2',post='gilt',step=1.3)",DADO)
    cut("part('lceil')\nXS=[","# ---------------- under the balcony: three light",SALOON);r("lanterns" if 0 else "HT=ZG-.16","HT=ZG-.16")
    cut("def arch_(x0,x1,y,fan=True)","bigmap(Tr(0,-5.35,.46)@Rz(180),2.35)",UNDER)
    r("clock_(Tr(0,1.0,4.35),k=.82);[tube([(x,1.0,4.78),(x*.8,1.0,6.1)],.012,'gilt',5) for x in(-.6,.6)]","clock_(Tr(0,1.0,4.75),k=.82)" if BUILD else "clock_(Tr(0,1.0,4.75),k=.82);[tube([(x,1.0,5.18),(x*.8,1.0,7.0)],.012,'gilt',5) for x in(-.6,.6)]")
    if BUILD:cut("def part_(s):","# ---------------- the sidecar in its hatch",'')
    else:cut("def part_(s):","B_(I4,3.0,3.5,-24.4,-20.9",PARTI);cut("TC=(-3.95,-20.5);T=Tr(*TC,0)","# ---------------- the pigeon post","")
    i=s.index("if FLEX=='opera':");s=s[:i]+"if 0:"+s[i+len("if FLEX=='opera':"):]
    i=s.index("bigmap(Tr(0,-5.35,.46)@Rz(180),2.35)");e="bigmap(Tr(0,-5.50,.46),2.35)";j=s.index(e,i)+len(e);s=s[:i]+"picture('livemap','/tmp/bld/livemap.png',.6,.42)"+s[j:]
    r("b=(a[0]*.80,.4+(a[1]-.4)*.86 if a[1]>.4 else a[1])","b=(a[0]*1.01,a[1])")
    r("lamp(x,y,2.75,5.9,16)","lamp(x,y,2.75,6.95,16)")
    # the gallery in the hull
    r('LYA,LYB=-25.9,-21.75','LYA,LYB=-25.1,-21.75');r("[(s*2.4,LYA,ZG),(s*2.4,LYB,ZG),(s*2.9,LYB,4.5),(s*2.9,LYA,4.5),(s*2.2,LYB,5.6),(s*2.2,LYA,5.6)]","[(s*2.45,LYA,ZG),(s*2.45,LYB,ZG),(s*2.45,LYB,4.5),(s*2.45,LYA,4.5),(s*2.2,LYB,5.6),(s*2.2,LYA,5.6)]")
    i=s.index("B_(I4,-2.4,2.4,-21.7,YB,ZG-.12");j=s.index("for yc,ln in((-10.7",i);s=s[:i]+s[j:];r("R0=6.95;pr","R0=6.3;pr")
    i=s.index("# the little lift");j=s.index("# ================================================================ the hidden loft",i);q=s[i:j];s=s[:i]+q.replace('-14.2','-20.2').replace('-14.8','-20.8')+s[j:]
    i=s.index("[lamp(0,y,ZG+2.55,7.6,14,.09)");j=s.index("# the little lift",i);s=s[:i]+GALL+STERN+("exec(compile(open(%r).read(),'deck','exec'))\n"%os.path.join(_d0,'stern_deck.py') if os.environ.get('DECK') else '')+s[j:]
    if BUILD:   # the loft as it is built: panelled like the landing, overhead the bellies of two silk gas bags with the evening sun in them, a green carpet, three armchairs
        i=s.index("LYA,LYB=-25.1,-21.75");j=s.index("M=Tr(-1.35,LYB+.08,ZG)",i);j=s.rindex("\n",i,j)+1;s=s[:i]+LOFT2+s[j:]
        i=s.index("B_(M,0,1.2,-.02,.02,.05,2.0,'navy'");j=s.index("L_(Tr(.9,-23.8,ZG),[(0,0),(.25,0)",i);k=s.rfind("MOVE['dloft']",i,j);j=k if k>0 else j;s=s[:i]+PAINTING+s[j:]
        i=s.index("for x,y,a in((1.75,-23.0,-120)");j=s.index("for i in range(3)]",i)+len("for i in range(3)]");s=s[:i]+"for x,y,a in((1.72,-23.05,-125),(1.72,-24.5,-55),(.02,-24.35,40)):armch(x,y,a,'drape',z=ZG)\nglobe(.9,-23.8,5.05,.1,top=6.1);light((.9,-23.8,4.75),22,(1,.80,.54),.2)"+s[j:]
    return s
WOODF='''import os as os_
picture('woodf','/tmp/bld/lf_%s.png'%os_.environ.get('FLOOR','1'),.24);picture('plainf','/tmp/bld/lf_plain.png',.28)
def paint_(o,m,f):
    u=o.data.uv_layers.new(name='u')
    for l in o.data.loops:p=o.matrix_world@o.data.vertices[l.vertex_index].co;u.data[l.index].uv=f(p.x,p.y)
    o.data.materials.clear();o.data.materials.append(MATS[m]);[setattr(q,'material_index',0) for q in o.data.polygons]
wood_=lambda o:paint_(o,'woodf',lambda x,y:((x+5.6)/11.2,(y+18.4)/11.9))
plain_=lambda o:paint_(o,'plainf',lambda x,y:(x/4,y/4))
'''
KITX=r'''# ================================================================ the liner's fittings
RD=lambda f:open(os.path.join(HERE,f)).read()
def cut_(t,a,b):i=t.index(a);return t[i:t.index(b,i+1)]
_M0=RD('liner_mood.py');exec(cut_(_M0,'def recolor(','mat(\'mahog\''));exec(cut_(_M0,'def picture(','CX=8.12'))
mat('mahog',(.17,.066,.026),.30);mat('mahog2',(.26,.105,.040),.26);metal('gilt',(.80,.52,.18),.30);mat('upper',(.82,.78,.68),.45);mat('upper2',(.88,.85,.77),.40);mat('drape',(.030,.060,.17),.85);mat('dimglow',(1,.62,.28),.5,5.);mat('rugg',(.022,.075,.050),.9);mat('linen',(.86,.83,.76),.7);mat('shade_',(.85,.55,.28),.7,1.6);metal('silv_',(.75,.75,.74),.18);mat('wglass',(.80,.84,.84),.08)
recolor('alu',(.55,.34,.13),.35,.8)
import os as os9;WALL=os9.environ.get('WALL','1');OPEN=os9.environ.get('OPEN','1');picture('silk_','/tmp/bld/ceil_silk.png' if WALL=='0' else '/tmp/bld/paper_%s.png'%WALL if len(WALL)>1 else '/tmp/bld/stripe.png',.55);picture('oval_','/tmp/bld/ceil_oval.png',.75)
def pane_(n):  # window glass: clear, with a faint reflection at a slant
    m=bpy.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes;l=m.node_tree.links;q.clear();o=q.new('ShaderNodeOutputMaterial');t=q.new('ShaderNodeBsdfTransparent');g=q.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.02;f=q.new('ShaderNodeLayerWeight');f.inputs[0].default_value=.12;k=q.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=.35;x=q.new('ShaderNodeMixShader');lp=q.new('ShaderNodeLightPath');k2=q.new('ShaderNodeMath');k2.operation='MULTIPLY'
    l.new(f.outputs['Fresnel'],k.inputs[0]);l.new(k.outputs[0],k2.inputs[0]);l.new(lp.outputs['Is Camera Ray'],k2.inputs[1]);l.new(k2.outputs[0],x.inputs[0]);l.new(t.outputs[0],x.inputs[1]);l.new(g.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0]);MATS[n]=m
pane_('pane')
def quad(P,m,uv):
    o=new('pic',[tuple(p) for p in P],[(0,1,2,3)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',uv[o.data.loops[i].vertex_index]) for i in range(4)];o.data.materials.append(MATS[m]);OBJ.append(o);return o
def frame_(M,x0,x1,z0,z1,y,r=.014,m='gilt'):put(tube([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),(x0,y,z0)],r,m,5),M)
def face(M,w,rows,dx=1.35):  # a panelled wall: M puts x along it, z up, the room on the side of -y
    for z0,z1,k in rows:
        if k=='silk' and WALL in('2','3'):k='white' if WALL=='2' else 'mahog9'
        a,b=('mahog','mahog2') if k in('mahog','silk','mahog9') else('upper','upper2');B_(M,0,w,0,.05,z0,z1,a,bev=0);n=max(1,round(w/dx));g=.10
        for i in range(n):
            x0,x1=w*i/n+g*.7,w*(i+1)/n-g*.7
            if x1-x0<.15 or z1-z0<.3:continue
            if k=='silk':quad([M@Vector(p) for p in((x0,-.006,z0+g),(x1,-.006,z0+g),(x1,-.006,z1-g),(x0,-.006,z1-g))],'silk_',[(x0/2.6,z0/2.6),(x1/2.6,z0/2.6),(x1/2.6,z1/2.6),(x0/2.6,z1/2.6)]);frame_(M,x0,x1,z0+g,z1-g,-.012,.018)
            else:B_(M,x0,x1,-.022,0,z0+g,z1-g,b,bev=.018);k in('white','mahog9') and frame_(M,x0+.05,x1-.05,z0+g+.05,z1-g-.05,-.026,.008)
        put(tube([(0,-.03,z1),(w,-.03,z1)],.022,'mahog2' if k!='white' else 'gilt',6),M);k=='mahog' and B_(M,0,w,-.05,.05,z1-.01,z1+.04,'mahog2',bev=.012)
    rows[0][0]<.2 and B_(M,0,w,-.03,.05,0,.12,'mahog',bev=0)
def colu(x,y,z0,z1,r=.085):L_(Tr(x,y,z0),[(r*2.1,0),(r*2.1,.07),(r*1.5,.14),(r,.22),(r*.86,(z1-z0)*.6),(r*.8,z1-z0-.42)],'upper2',18);L_(Tr(x,y,z1-.42),[(r*.85,0),(r*1.25,.03),(r*1.0,.08),(r*1.5,.24),(r*2.4,.36),(r*2.4,.42)],'gilt',18)
def balu(P,h=.98,step=.155,base=True):  # mahogany hand rail on bent gilt balusters, as round the old saloon
    P=[Vector(p) for p in P];u=Vector((0,0,1));tube([p+u*h for p in P],.04,'mahog2',8);base and tube([p+u*.04 for p in P],.018,'gilt',5);L=sum((b-a).length for a,b in zip(P,P[1:]));n=max(2,round(L/step));acc=0;k=0
    for a,b in zip(P,P[1:]):
        l_=(b-a).length;d=(b-a)/l_
        while k<=n and k*L/n<=acc+l_+1e-6:p=a+d*(k*L/n-acc);e=Vector((d.x,d.y,0)).normalized()*.035;tube([p+u*.04,p+u*h*.36+e,p+u*h*.68-e,p+u*(h-.03)],.010,'gilt',4);k+=1
        acc+=l_
def oval(x,y,z,a,b,m='oval_',rot_=0,zf=None):  # a painted oval in a gilt moulding, set into a ceiling
    n=64;zz=zf or (lambda X,Y:z);V=[(x,y,zz(x,y)-.03)]+[(x+a*k/8*cos(2*pi*i/n),y+b*k/8*sin(2*pi*i/n),zz(x+a*k/8*cos(2*pi*i/n),y+b*k/8*sin(2*pi*i/n))-.03) for k in range(1,9) for i in range(n)]
    o=new('oval',V,[(0,1+(i+1)%n,1+i) for i in range(n)]+[(1+(k-1)*n+i,1+(k-1)*n+(i+1)%n,1+k*n+(i+1)%n,1+k*n+i) for k in range(1,8) for i in range(n)]);u=o.data.uv_layers.new(name='u');u.data.foreach_set('uv',np.array([(.5+(V[l.vertex_index][0]-x)/a/2.05,.5+(V[l.vertex_index][1]-y)/b/2.05) for l in o.data.loops],np.float32).ravel());o.data.materials.append(MATS[m]);OBJ.append(o)
    for q,r_ in((1,.10),(1.07,.035),(.96,.025)):tube([(x+a*q*cos(t),y+b*q*sin(t),zz(x+a*q*cos(t),y+b*q*sin(t))-.05) for t in np.linspace(0,2*pi,73)],r_,'gilt',8)
def chand(x,y,z,zt,n=8,r=.55,e=30):
    tube([(x,y,z+.5),(x,y,zt)],.02,'gilt',6);L_(Tr(x,y,z-.12),[(0,-.12),(.06,-.08),(.03,0),(.11,.10),(.16,.20),(.05,.32),(.03,.60),(0,.62)],'gilt',18);tube([(x+r*.98*cos(t),y+r*.98*sin(t),z+.05) for t in np.linspace(0,2*pi,41)],.02,'gilt',6);L_(Tr(x,y,zt-.06),[(0,0),(.06,0),(.16,.05),(.16,.06)],'gilt',20)
    for i in range(n):
        a=2*pi*i/n;c_,s_=cos(a),sin(a);tube([(x+c_*q,y+s_*q,z+h_) for q,h_ in((.08,.06),(.25,-.08),(.46,-.09),(r,.04),(r,.10))],.016,'gilt',6);L_(Tr(x+c_*r,y+s_*r,z+.10),[(.05,0),(.065,.02),(.03,.03)],'gilt',12);L_(Tr(x+c_*r,y+s_*r,z+.13),[(.025,0),(.075,.05),(.085,.11),(.05,.18),(0,.20)],'dimglow',14)
    light((x,y,z-.25),e,(1,.76,.48),.4)
def sconce(p,d,e=7):p=Vector(p);d=Vector(d);q=p+d*.2+Vector((0,0,.10));tube([p,p+d*.17-Vector((0,0,.05)),q-Vector((0,0,.08))],.014,'gilt',6);L_(Matrix.Translation(q),[(.05,-.08),(.10,-.02),(.115,.06),(.08,.17),(.05,.20)],'dimglow',16);light(q+d*.2,e,(1,.74,.44),.12)
def potp(x,y,h,s,z=0,L=1.2):palm(x,y,h,13,L,s,z+.35);L_(Tr(x,y,z),[(0,0),(.22,0),(.25,.04),(.30,.34),(.33,.42),(.33,.45),(.27,.45),(.26,.40),(0,.40)],'gilt',24);[leafy(x,y,z+.42,8,.5,.08,.22,int(s*7+j),'leaf2') for j in range(2)]
def curtain(x,y,s,z0=.66,z1=3.28,w=.46):  # navy velvet at the glass, tied back with a gilt band; s: the ship's side
    V=[];T=np.linspace(0,1,14);U=np.linspace(-1,1,25)
    for t in T:
        k=float(np.interp(t,[0,.30,.55,1],[.80,.36,.72,1.]))*w
        for u in U:V.append((x-s*(.05+.045*sin(u*11)),y+u*k,z0+(z1-z0)*t))
    reg(new('drape',V,[(r*25+c_,r*25+c_+1,(r+1)*25+c_+1,(r+1)*25+c_) for r in range(13) for c_ in range(24)]),'drape');z=z0+(z1-z0)*.30;tube([(x+s*.02,y-w*.38,z),(x-s*.13,y-w*.2,z-.02),(x-s*.13,y+w*.2,z-.02),(x+s*.02,y+w*.38,z)],.024,'gilt',6)
'''
PANEL=r'''def panel(x0,x1,y,z0,z1,m='sail',dx=.9):  # a panelled wall with two good sides
    hi=z1-z0>1.5;rows=[(0,.95,'mahog'),(.95,z1-z0,'white')] if hi else [(0,z1-z0,'white')]
    face(Tr(x0,y+.05,z0)@Tr(0,0,0) if 0 else Tr(x0,y-.05,z0),x1-x0,rows,1.1);face(Tr(x1,y+.05,z0)@Rz(180),x1-x0,rows,1.1)
'''
BACKW=r'''CGX=0.   # the door to the gallery in the hull stands on the gallery's middle line
CG9={'0':1.15,'1':4.3}.get(OPEN,5.35)
for x0,x1 in((-W,CGX-CG9),(CGX+CG9,W)):face(Tr(x1,YB+.03,ZG)@Rz(180),x1-x0,[(0,.95,'mahog'),(.95,2.32,'silk'),(2.32,3.2,'white')],1.5)
face(Tr(CGX+CG9,YB+.03,ZG)@Rz(180),2*CG9,[(2.07,3.2,'white') if OPEN!='0' else (2.32,3.2,'white')],1.5)
for x in(CGX-1.2,CGX+1.2) if OPEN=='0' else ():B_(I4,x-.09,x+.09,YB+.0,YB+.12,ZG,ZG+2.3,'upper2',bev=.02);L_(Tr(x,YB+.07,ZG+2.2),[(.10,0),(.13,.03),(.10,.06),(.17,.16),(.17,.2)],'gilt',16)
OPEN=='0' and B_(I4,CGX-1.4,CGX+1.4,YB-.02,YB+.18,ZG+2.34,ZG+2.46,'gilt',bev=.02)
for x in(-4.6,-2.4,2.4,4.6) if OPEN=='0' else (-5.3,5.3):sconce((x,YB+.03,ZG+1.62),(0,1,0),6)
for s in(-1,1):potp(s*5.4,-5.95,1.5,3+s,ZG,.8)
'''
FRONTB=r'''BF=[(6.3,-4.1)]+[(x,gfr(x)-.06) for x in np.linspace(4.6,-4.6,37)]+[(-6.3,-4.1)];balu([(SX+.02,-4.1,ZG)]+[(x,y,ZG) for x,y in BF[1:-1][::-1]]+[(-SX-.02,-4.1,ZG)])
_f=[(x,y+.075) for x,y in BF[1:-1]];_f=[(SX-.0,-3.97)]+_f[::-1]+[(-SX,-3.97)]   # the white and gilt front of the balcony
reg(new('fasc',[(x,y,z) for x,y in _f for z in(ZG-.44,ZG+.03)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(_f)-1)]),'upper2',smooth=False);[tube([(x,y+.015,z) for x,y in _f],q,'gilt',6) for z,q in((ZG-.42,.028),(ZG-.33,.012),(ZG-.05,.012),(ZG+.02,.028))]
for (x0,y0),(x1,y1) in zip(_f[1:-1:3],_f[4:-1:3]):q=Vector(((x0+x1)/2,(y0+y1)/2+.03,ZG-.19));put(L_(I4,[(0,0),(.085,0),(.085,.02),(.05,.035),(0,.03)],'gilt',20),Matrix.Translation(q)@Rx(-90))
'''
STAIRX=r'''
for sd in(-1,1):   # one stair on either side, from the map room to the balcony: mahogany treads, a green runner, gilt balusters
    xa,xb=min(sd*(W-.12),sd*(-SX)),max(sd*(W-.12),sd*(-SX));xi=-sd*(SX+.02)
    for i in range(N):
        y=SY0-SRUN*i/N;z=ZG*(i+1)/N-(.012 if i==N-1 else 0);d=SRUN/N;B_(I4,xa,xb,y-d-.03,y,z-.045,z,'mahog2',bev=0);B_(I4,xa+.03,xb-.03,y-d-.01,y-d+.01,z,z+ZG/N-.045,'upper',bev=0) if i<N-1 else 0;B_(I4,xa+.28,xb-.28,y-d-.02,y+.006,z,z+.012,'rugg',bev=0)
    a,b=Vector((xi,SY0+.1,0)),Vector((xi,SY0-SRUN+.05,ZG));V=[(xi+sd*.0,a.y+.0,.0),(xi,b.y,ZG-.40),(xi,b.y,ZG+.02),(xi,a.y-.05,.16)]
    for dx in(-.03,.03):reg(new('strg',[(x+dx,y,z) for x,y,z in V],[(0,1,2,3)]),'upper2',smooth=False)
    tube([V[3],V[2]],.03,'gilt',6);tube([V[0],V[1]],.022,'gilt',6);balu([(xi,SY0-.05,.20),(xi,SY0-SRUN+.1,ZG+.0)],base=False)
    L_(Tr(xi,SY0+.06,0),[(.10,0),(.10,.10),(.06,.16),(.05,.5),(.07,.9),(.10,1.16),(.10,1.22),(0,1.24)],'mahog2',16);globe(xi,SY0+.06,1.38,.13,top=1.4)
'''
CEILF=r'''def czz(x,y):e=max(0,1-(x/7.2)**2);return 6.36+.75*e*(1-.6*max(0,(y-1)/6)**2)
V=[];F=[];nx,ny=26,54   # a white vault with a painted sky in it, as in the old saloon
for j in range(ny+1):
    y=YB+(YF+.1-YB)*j/ny;lim=W+.1 if y<.4 else (W+.1)*sqrt_(max(0,1-((y-.4)/(YF-.3))**2))
    for i in range(nx+1):x=lim*(2*i/nx-1);V.append((x,y,czz(x,y)))
for j in range(ny):
    for i in range(nx):a=j*(nx+1)+i;F.append((a,a+nx+1,a+nx+2,a+1))
reg(new('ceiling',V,F),'upper2');oval(0,.25,0,4.1,4.7,zf=czz)
RC=[(-W,YB),(-W,-3.3)]+half(W,YF-.4,.4,41)+[(W,-3.3),(W,YB)]
for d,z,q,m in((-.10,6.28,.075,'gilt'),(-.16,6.12,.03,'gilt'),(-.05,6.20,.10,'upper2')):tube([(*out(p,d),z) for p in RC],q,m,8)
V=[];[V.extend([(*out(p,.14),6.34),(*out(p,.33),5.98)]) for p in RC];reg(new('frieze',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(RC)-1)]),'upper2',smooth=True);tube([(*out(p,.33),5.97) for p in RC],.03,'gilt',6)
for s in(-1,1):chand(s*3.9,-.6,4.75,czz(s*3.9,-.6),8,.62,40)
for s in(-1,1):
    for y in(-4,0,3.5):light((s*(4.9-max(0,y)*.45),y,5.55),9,(1,.86,.66),.5)
o=L_(Tr(0,0,.009),[(3.60,0),(3.60,.012),(0,.012)],'rugg',72);[tube([(r_*cos(t),r_*sin(t),.02) for t in np.linspace(0,2*pi,73)],.022,'linen',4) for r_ in(3.36,)]
V=[];P9=[wall(p) for p in wp];n9=len(P9[0]);[V.extend([tuple(q) for q in w]) for w in P9]
reg(new('panes',V,[(i*n9+j,(i+1)*n9+j,(i+1)*n9+j+1,i*n9+j+1) for i in range(len(P9)-1) for j in range(n9-1)]),'pane')
'''
DADO=r'''for i in range(n_-1):   # a mahogany dado below the curved windows, a sill on it, a brass rail before the glass
    a,b=atw(i,-.06,0),atw(i+1,-.06,0);w=(b-a).length;M=Matrix.Translation(b)@Rz(math.degrees(math.atan2(a.y-b.y,a.x-b.x)));face(M,w,[(0,.62,'mahog')],1.3)
    c_,d=atw(i,.34,.64),atw(i+1,.34,.64);a.z=b.z=.645;reg(new('sill',[tuple(q) for q in(a,b,d,c_)],[(0,1,2,3)]),'mahog2',smooth=False)
tube([atw(i,-.02,.98) for i in range(n_)],.022,'gilt',6)
PZ=[(d,z) for d,z in PRF if z>=.5];V=[tuple(atw(i,d,z)) for i in range(n_) for d,z in PZ];k9=len(PZ);reg(new('panes2',V,[(i*k9+j,(i+1)*k9+j,(i+1)*k9+j+1,i*k9+j+1) for i in range(n_-1) for j in range(k9-1)]),'pane')
'''
SALOON=r'''part('lceil')
CZS=3.78;hw=lambda y:SW if y>=S2-1.2 else SW*sqrt_(max(0,1-((S2-1.2-y)/(S2-1.2-SE))**2))
def csz(u):u=max(0,(u-(SW-.95))/.95);return CZS-.42*(1-sqrt_(max(0,1-min(1,u)**2)))
XS=[-5.72,-5.5,-5.2,-4.95,-4.65,-2.4,0,2.4,4.65,4.95,5.2,5.5,5.72];YS=list(np.linspace(S1,S2,8))
reg(new('ceiling2',[(x*(hw(y)/SW),y,csz(abs(x))) for y in YS for x in XS],[(j*13+i,j*13+i+1,j*13+14+i,j*13+13+i) for j in range(len(YS)-1) for i in range(12)]),'upper2')
# the saloon is two storeys high: balconies all round at the height of the map room's own, a vault with a painted sky above
CZU=ZG-.20;VX=float(os9.environ.get('VX','3.45'));FY=-8.15;UW=6.15;csv=lambda x,y=0:UW+.95*sqrt_(max(0,1-(x/5.66)**2))
V=[(x,y,csv(x)) for y in(YB,S1) for x in np.linspace(-5.6,5.6,33)];reg(new('vault',V,[(i,i+1,34+i,33+i) for i in range(32)]),'upper2');oval(0,-12.55,0,3.05,5.0,zf=csv)
for s in(-1,1):   # a gilt cornice, and gilt fields in the vault above the balconies
    [tube([(s*(5.6-d),YB,z),(s*(5.6-d),S1,z)],q,m,8) for d,z,q,m in((.04,UW-.02,.07,'upper2'),(.10,UW-.10,.028,'gilt'),(.14,UW+.04,.02,'gilt'))]
    for y0,y1 in((-9.0,-6.8),(-12.35,-9.3),(-15.6,-12.65),(-18.1,-15.9)):PV=[(s*x,y,csv(x)-.015) for x,y in [(5.2,y0),(5.2,y1)]+[(x,y1) for x in np.linspace(5.2,4.1,6)]+[(4.1,y0)]+[(x,y0) for x in np.linspace(4.1,5.2,6)]];tube(PV,.016,'gilt',5)
for yy_ in(S1+.045,YB-.045):reg(new('lun',[(x,yy_,z) for x in np.linspace(-5.6,5.6,33) for z in(UW-.05,csv(x)+.02)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(32)]),'upper2',smooth=False)
# the balconies: a U of mahogany floor; white ceiling underneath, plain, with a lamp in every gilt field
fy=lambda x:FY-.30*sqrt_(max(0,1-(x/2.5)**2))
RIM=[(VX,S1+.05),(VX,FY-.9)]+[(VX-.9+.9*cos(t),FY-.9+.9*sin(t)) for t in np.linspace(.12,pi/2,9)]+[(x,fy(x)) for x in np.linspace(2.4,-2.4,17)]+[(-VX+.9-.9*cos(t),FY-.9+.9*sin(t)) for t in np.linspace(pi/2,.12,9)]+[(-VX,FY-.9),(-VX,S1+.05)]
n=len(RIM);OUT=[(5.6,S1),(5.6,FY-.9)]+[(x*5.6/VX if abs(x)<VX else x,YB) for x,y in RIM[2:-2]]+[(-5.6,FY-.9),(-5.6,S1)]
for z,m in((ZG,'mahog2'),(CZU,'upper2')):
    o=reg(new('bal',[(x,y,z) for x,y in RIM+OUT],[(i,i+1,n+i+1,n+i) for i in range(n-1)]),m,smooth=False);z==ZG and plain_(o)
    for s in(-1,1):o=reg(new('bal2',[(s*5.6,FY-.9,z),(s*5.6,YB,z),(s*(VX-.9+.9*cos(.12))*5.6/VX,YB,z)],[(0,1,2)]),m,smooth=False);z==ZG and plain_(o)
reg(new('fas2',[(x,y,z) for x,y in RIM for z in(CZU-.16,ZG+.03)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)]),'upper2',smooth=False)
def ins(p,d):return(p[0]-d*(1 if p[0]>0 else -1)*(abs(p[0])>VX-.3),p[1]-d*(abs(p[0])<=VX-.3))
[tube([(*ins(p,.015),z) for p in RIM],q,m,6) for z,q,m in((CZU-.15,.030,'gilt'),(CZU-.03,.012,'gilt'),(ZG-.05,.012,'gilt'),(ZG+.02,.045,'mahog2'))]
ROS=[(0,0),(.075,0),(.075,.02),(.045,.035),(0,.03)]
for s in(-1,1):
    for y in np.arange(-17.6,-9.2,.84):put(L_(I4,ROS,'gilt',18),Tr(s*(VX-.005),y,ZG-.17)@Ry(-90*s))
for x in np.arange(-2.1,2.2,.84):put(L_(I4,ROS,'gilt',18),Tr(x,fy(x)-.005,ZG-.17)@Rx(90))
balu([(*ins(p,-.05),ZG) for p in RIM])
for s in(-1,1):
    for y in(-9.05,-12.1,-15.15,-18.2):colu(s*(VX+.16),y,0,CZU);y>-18 and colu(s*(VX+.10),y,ZG,csv(VX),.058)
    for y0,y1 in((-9.2,-6.7),(-12.0,-9.2),(-15.05,-12.25),(-18.1,-15.3)):
        L_(Tr(s*4.55,(y0+y1)/2,CZU-.16),[(0,0),(.09,.01),(.17,.07),(.19,.15)],'dimglow',16);tube([(s*4.55+.2*cos(t),(y0+y1)/2+.2*sin(t),CZU-.015) for t in np.linspace(0,2*pi,17)],.016,'gilt',4);tube([(s*(4.55+sx*.85),yy,CZU-.01) for sx,yy in((-1,y0+.15),(1,y0+.15),(1,y1-.15),(-1,y1-.15),(-1,y0+.15))],.018,'gilt',5)
        light((s*4.5,(y0+y1)/2,3.2),7,(1,.84,.62),.4)
    B_(I4,min(s*5.34,s*5.44),max(s*5.34,s*5.44),S1,YB,3.22,3.44,'mahog2',bev=.02);[tube([(s*5.335,S1,z),(s*5.335,YB,z)],.016,'gilt',5) for z in(3.25,3.42)]
    V=[];YY=np.linspace(S1,YB,91)
    for y in YY:V+=[(s*5.40,y,3.24),(s*(5.40+.015*cos(y*9)),y,2.98-.13*abs(sin(pi*(y-S1)/1.49)))]
    reg(new('swag',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(90)]),'drape')
    for y in(-7.05,-9.05,-12.1,-15.15,-17.95):curtain(s*5.40,y,s)
    # upstairs: mahogany, silk, the rulers' portraits
    face(Tr(5.6,YB,ZG)@Rz(-90) if s>0 else Tr(-5.6,S1,ZG)@Rz(90),YB-S1,[(0,.95,'mahog'),(.95,UW-ZG,'silk')],1.7)
    for y in(-9.05,-12.1,-15.15):sconce((s*5.56,y,ZG+1.60),(-s,0,0),8)
    light((s*3.9,-10.5,5.7),14,(1,.86,.66),.5);light((s*3.9,-15,5.7),14,(1,.86,.66),.5);potp(s*5.1,-6.95,1.5,23+s,ZG,.7);potp(s*(VX-.45),-17.95,1.9,31+s,0,.95);0
for p in((0,-10.5,6.0),(0,-15,6.0)):light(p,26,(1,.88,.70),.8)
# the front wall upstairs, open to the map room's balcony
OW={'0':1.15,'1':4.3}.get(OPEN,5.35)
for x0,x1 in((-5.6,-OW),(OW,5.6)):face(Tr(x0,YB-.03,ZG),x1-x0,[(0,.95,'mahog'),(.95,UW-ZG,'silk')],1.5);sconce(((x0+x1)/2,YB-.03,ZG+1.6),(0,-1,0),6)
B_(I4,-OW,OW,YB-.05,YB-.03,(ZG+2.34 if OPEN=='0' else 6.02),UW,'upper2',bev=0);B_(I4,-OW-.25,OW+.25,YB-.18,YB+.02,*((ZG+2.34,ZG+2.46) if OPEN=='0' else (6.0,6.1)),'gilt',bev=.02)
if OPEN=='1':[colu(x,YB,ZG,6.02,.075) for x in(-4.3,-1.5,1.5,4.3)]
part('lower')
# the far wall: an arch to the bar, the bath and the sidecar, the clock on it, and above, two storeys high, the live map as a tapestry
for s in(-1,1):x0,x1=min(s*1.2,s*5.5),max(s*1.2,s*5.5);face(Tr(x1,S1+.04,0)@Rz(180),x1-x0,[(0,.95,'mahog'),(.95,CZU,'silk')],1.45)
B_(I4,-1.2,1.2,S1-.04,S1+.04,2.15,CZU,'mahog',bev=0)
for s in(-1,1):colu(s*1.2,S1+.12,0,2.15,.075);sconce((s*2.63,S1+.04,1.85),(0,1,0),8)
B_(I4,-1.42,1.42,S1-.04,S1+.24,2.13,2.20,'gilt',bev=.02);clock_(Tr(0,S1+.24,2.42),k=.40)
part('upper');face(Tr(3.95,S1+.04,CZU)@Rz(180),7.9,[(0,UW-CZU,'mahog')],1.58)
for s in(-1,1):   # a door at the end of each balcony, to the landing behind
    for a,b,z in((3.95,4.10,ZG),(5.10,5.6,ZG),(4.1,5.1,ZG+2.05)):B_(I4,min(s*a,s*b),max(s*a,s*b),S1-.04,S1+.04,z,UW,'mahog2',bev=0)
    tube([(s*4.1,S1+.05,ZG),(s*4.1,S1+.05,ZG+2.05),(s*5.1,S1+.05,ZG+2.05),(s*5.1,S1+.05,ZG)],.03,'gilt',6)
picture('tap_','/tmp/bld/tapestry2.png',.9);TPH=4.15;TPW=TPH*2280/2115;TZ=2.72;TY=S1+.17;nx,nz=49,9   # hanging cloth: soft waves, free at the foot
V=[(TPW/2-TPW*i/nx,TY+.022*sin(i*.35+.6)*(1.35-j/nz)+.010*sin(i*.9),TZ+TPH*j/nz) for j in range(nz+1) for i in range(nx+1)]
o=new('tap',V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',((l.vertex_index%(nx+1))/nx,(l.vertex_index//(nx+1))/nz)) for l in o.data.loops];o.data.materials.append(MATS['tap_']);OBJ.append(o);[setattr(f,'use_smooth',True) for f in o.data.polygons]
ZR=TZ+TPH+.05;tube([(-TPW/2-.28,TY,ZR),(TPW/2+.28,TY,ZR)],.045,'mahog2',10)
for s in(-1,1):put(L_(I4,[(0,0),(.055,0),(.06,.03),(.045,.05),(.075,.11),(.045,.18),(0,.21)],'gilt',18),Tr(s*(TPW/2+.28),TY,ZR)@Ry(90*s));tube([(s*(TPW/2+.1),TY,ZR),(s*(TPW/2+.1),TY-.05,csv(TPW/2)-.02)],.012,'gilt',5);tube([(s*(TPW/2+.16),TY,ZR),(s*(TPW/2+.18),TY+.02,ZR-1.1)],.014,'gilt',5);L_(Tr(s*(TPW/2+.18),TY+.02,ZR-1.42),[(.055,0),(.045,.18),(.02,.24),(.035,.28),(0,.33)],'gilt',12);light((s*1.1,S1+1.7,6.3),16,(1,.90,.74),.3)
for i in range(96):x=-TPW/2+TPW*(i+.5)/96;tube([(x,TY,TZ+.01),(x+.006*sin(i*3.),TY,TZ-.11)],.012,'gilt',4)
part('lower')
# ground floor: the short walls between the map room and the saloon
for s in(-1,1):face(Tr(-5.6 if s<0 else 6.5,YB+.03,0)@Rz(180),.9,[(0,.95,'mahog'),(.95,ZG-.16,'silk')],.9);face(Tr(s*5.6 if s>0 else -6.5,YB-.03,0),.9,[(0,.95,'mahog'),(.95,ZG-.16,'white')],.9)
# ---------------- port: dinner over the conflict, one long table along the glass
DX,DA,DB=-4.32,-17.5,-8.6;slab(sq(.42,(DB-DA)/2,9,40),.70,.765,'mahog2',.03,3).matrix_world=Tr(DX-.42,(DA+DB)/2,0);tube([(DX-.02,DA+.3,.72),(DX-.02,DB-.3,.72)],.012,'gilt',5)
B_(I4,DX-.80,DX-.42,DA+.15,DB-.15,.766,.770,'linen',bev=0);DY=[DA+(DB-DA)*(i+.5)/8 for i in range(8)]
for y in np.linspace(DA+.7,DB-.7,4):L_(Tr(DX-.42,y,0),[(0,0),(.26,0),(.26,.04),(.08,.10),(.06,.2),(.10,.40),(.06,.58),(.16,.70),(0,.70)],'mahog',16)
for i,y in enumerate(DY):
    chairb(At(DX+.42,y,0,90),'gilt','wicker');L_(Tr(DX-.20,y,.768),[(0,0),(.08,0),(.135,.016),(.13,.020),(.08,.008),(0,.008)],'china',24);tube([(DX-.20+.134*cos(t),y+.134*sin(t),.787) for t in np.linspace(0,2*pi,25)],.003,'gilt',4)
    for d in(-.045,.045):L_(Tr(DX-.44+d,y+.24+d*.6,.768),[(.032,0),(.004,.006),(.004,.085),(.030,.115),(.036,.155),(.030,.19)],'wglass',12)
    [B_(Tr(DX-.20,y+e,.768),-.09,.09,-.007,.007,0,.004,'silv_',bev=0) for e in(-.18,.18,.205)]
for y in [(a+b)/2 for a,b in zip(DY,DY[1:])][::2]:M=Tr(DX-.58,y,.768);L_(M,[(.07,0),(.07,.01),(.016,.03),(.012,.24),(0,.24)],'gilt',16);L_(M,[(.145,.22),(.07,.40),(.065,.40)],'shade_',20);light(M@Vector((0,0,.30)),3,(1,.72,.40),.05)
for y in [(a+b)/2 for a,b in zip(DY,DY[1:])][1::2]:M=Tr(DX-.56,y,.768);L_(M,[(.10,0),(.12,.02),(.02,.05),(.10,.10),(.13,.11)],'silv_',20) if 0 else None;L_(M,[(0,0),(.16,0),(.17,.012),(.15,.02),(.15,.05),(.12,.13),(.05,.17),(.015,.18),(.022,.20),(0,.215)],'silv_',28)
M=Tr(DX-.1,DB+.48,0);L_(M,[(0,0),(.17,0),(.03,.05),(.025,.62),(.10,.66),(.13,.90),(.145,.91),(.12,.90),(0,.72)],'silv_',22);put(L_(I4,[(0,0),(.042,0),(.042,.20),(.015,.28),(.015,.36),(0,.36)],'greent',12),M@Tr(.02,0,.74)@Rx(14))   # champagne in ice
# ---------------- starboard: the piano that plays by itself, a place to look down with the telescope, the wireless desk
_S0_=RD('ship.py');exec(cut_(_S0_,'def piano(M)','piano(At(').replace("'alu'","'mahog'").replace("'wicker'","'mahog2'"))
PM=Tr(3.72,-10.62,0)@Rz(-78);piano(PM);B_(PM,-.34,.34,-.34,-.06,.90,1.30,'mahog2',bev=.02);B_(PM,-.20,.20,-.352,-.338,.96,1.24,'ink',bev=0);[put(L_(I4,[(.030,-.19),(.030,.19)],'linen',12),PM@Tr(0,-.352,z)@Ry(90)) for z in(1.19,1.01)];B_(PM,-.15,.15,-.380,-.372,1.01,1.19,'linen',bev=0);[B_(PM,-.13+.035*(i*5%8),-.118+.035*(i*5%8),-.383,-.379,1.02+.0105*i,1.032+.0105*i,'ink',bev=0) for i in range(15)]   # the roll of paper whose holes play the keys
for x,y,a in((4.72,-12.45,-250),(4.72,-13.65,-290)):armch(x,y,a,'drape')
L_(Tr(4.80,-13.05,0),[(0,0),(.20,0),(.03,.05),(.03,.52),(.30,.55),(.30,.58),(0,.58)],'mahog2',24);L_(Tr(4.80,-13.05,.58),[(.05,0),(.012,.02),(.012,.10),(.04,.14),(.045,.20)],'wglass',12)
pass
exec(RD('inv_kit.py'));_IV=RD('inventions1900.py');exec(cut_(_IV,'def wireless(M)','wireless(At('));wireless(Tr(4.25,S1+.62,0))
tube([(3.5,S1+.25,1.0),(3.5,S1+.25,1.02)],.02,'gilt',5);_hp=None
def hp_(M,c,r,q,m,n=40):put(tube([(c[0]+r*cos(t),c[1]+r*sin(t),c[2]) for t in np.linspace(0,2*pi,n+1)],q,m,6),M)
potp(5.0,-7.25,1.7,5,0,.8);potp(-5.0,-7.1,1.7,8,0,.8);potp(2.15,S1+.55,1.6,11,0,.75);potp(-2.15,S1+.55,1.6,14,0,.75)
'''
UNDER=r'''if OPEN!='0':PX=(-6.05,-4.15,4.15,6.05)
for y in(-4.15,YB+.05):   # white and gilt columns, flat arches between them
    for x in PX:colu(x,y,0,HT)
    for a,b in zip(PX,PX[1:]):
        c=(a+b)/2;w=(b-a)/2-.06;zs=HT-.62;ar=[(c-w*cos(t),zs+.50*max(0,sin(t))**(.45 if w>3 else 1)) for t in np.linspace(0,pi,33)];V=[(x,z) for x,z in ar]+[(x,HT) for x,z in ar]
        for dy in(-.05,.05):reg(new('spandrel',[(x,y+dy,z) for x,z in V],[(i,i+1,34+i,33+i) for i in range(32)]),'upper2',smooth=False);tube([(x,y+dy*1.2,z) for x,z in ar],.022,'gilt',6)
        reg(new('soff',[(x,y+dy,z) for x,z in ar for dy in(-.05,.05)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(32)]),'upper2')
        for sg in(-1,1):ce=Vector((c+sg*(w-.30),y+.06,HT-.20));put(tube([(.10*cos(t),0,.10*sin(t)) for t in np.linspace(0,2*pi,21)],.014,'gilt',5),Matrix.Translation(ce));put(L_(I4,[(0,0),(.05,0),(.03,.03),(0,.035)],'gilt',14),Matrix.Translation(ce)@Rx(-90))
B_(I4,-W,W,YB,-4.0,HT-.01,HT,'upper2',bev=0);gf9=[(x,gfr(x)) for x in np.linspace(4.6,-4.6,37)];reg(new('sofb',[(x,y,HT-.005) for x,y in gf9]+[(x,-4.0,HT-.005) for x,y in gf9],[(i,i+1,38+i,37+i) for i in range(36)]),'upper2',smooth=False)
for a,b in zip(PX,PX[1:]):   # a coffered ceiling with a light in the middle of each bay
    n=3 if b-a>4 else 3
    for k in range(n):x0,x1=a+.25+(b-a-.5)*k/n+.07,a+.25+(b-a-.5)*(k+1)/n-.07;[tube([(x0+d,-6.2+d,HT-.02),(x1-d,-6.2+d,HT-.02),(x1-d,-4.45-d,HT-.02),(x0+d,-4.45-d,HT-.02),(x0+d,-6.2+d,HT-.02)],q,'gilt',5) for d,q in((0,.022),(.10,.009))]
    c=(a+b)/2;L_(Tr(c,-5.3,HT-.30),[(0,-.02),(.10,0),(.19,.10),(.20,.20),(.17,.28)],'dimglow',20);hp9=tube([(c+.20*cos(t),-5.3+.20*sin(t),HT-.10) for t in np.linspace(0,2*pi,25)],.016,'gilt',5);light((c,-5.3,HT-.6),14,(1,.78,.50),.15)
'''
PARTI=r'''def part_(s):
    x=s*1.2
    for y0,y1 in((S2,-20.9),(-19.7,S1)):
        face(Tr(x-s*.03,y1 if s<0 else y0,0)@Rz(-90 if s<0 else 90),y1-y0,[(0,.95,'mahog')],1.1);[tube([(x,y,.95),(x,y,2.6)],.022,'gilt',5) for y in np.linspace(y0,y1,max(2,round((y1-y0)/.9)+1))];reg(new('pn',[(x,y0,.95),(x,y1,.95),(x,y1,2.6),(x,y0,2.6)],[(0,1,2,3)]),'pane',smooth=False)
    tube([(x,S2,2.05),(x,S1,2.05)],.018,'gilt',5);B_(I4,x-.05,x+.05,S2,S1,2.6,CZS,'upper2',bev=0);[tube([(x-s*.06,S2,z),(x-s*.06,S1,z)],.022,'gilt',6) for z in(2.62,3.6)]
    for y in(-20.9,-19.7):tube([(x,y,0),(x,y,2.6)],.045,'mahog2',8)
    xa,xb=min(x,s*5.5),max(x,s*5.5);face(Tr(xa,S1-.04,0),xb-xa,[(0,.95,'mahog'),(.95,CZS,'silk')],1.45);face(Tr(xb,S2+.04,0)@Rz(180),xb-xa,[(0,.95,'mahog'),(.95,CZS,'silk')],1.45);face(Tr(xa,S2-.04,0),xb-xa,[(0,.95,'mahog'),(.95,CZS,'white')],1.45)
[part_(s) for s in(-1,1)]
'''
STERN=r'''# ---------------- the corridor past the rulers' cabins and the stair down round the stern to the pigeon post and the sidecar
WRK=[(0,.95,'mahog'),(.95,2.25,'silk')];CYE=-25.0;plain_(reg(new('lnf',[(KX0,CYE,ZG+.004),(KX1,CYE,ZG+.004),(KX1,GY1+.1,ZG+.004),(KX0,GY1+.1,ZG+.004)],[(0,1,2,3)]),'mahog2',smooth=False))
face(Tr(KX1,GY1,ZG)@Rz(-90),GY1-S2,WRK,1.6);face(Tr(KX0,S2,ZG)@Rz(90),.62,WRK,.6);face(Tr(KX0,GY1-.55,ZG)@Rz(90),.55,WRK,.6);B_(I4,KX0-.05,KX1+.05,S2,GY1,ZG+2.25,ZG+2.30,'upper2',bev=0)
B_(Tr(KX0,0,0),-.06,-.02,S2+.6,GY1-.5,ZG,ZG+2.25,'mahog',bev=0)   # two pairs of tall doors, a crown over each and light behind their etched panes: the rulers' apartments, always shut
for y in(-23.55-.02,-22.28-.75):0
for yc,w in((-23.45,.62),):
    for sg in(-1,1):
        y0,y1=sorted((yc,yc+sg*w));B_(I4,KX0-.02,KX0+.03,y0+.01,y1-.01,ZG+.03,ZG+2.02,'mahog2',bev=.01);B_(I4,KX0+.03,KX0+.05,y0+.12,y1-.12,ZG+.14,ZG+.82,'mahog',bev=.01);B_(I4,KX0+.03,KX0+.036,y0+.13,y1-.13,ZG+1.0,ZG+1.86,'etch',bev=0);M9=Tr(KX0+.036,0,0)@Rz(90);frame_(M9,y0+.13,y1-.13,ZG+1.0,ZG+1.86,0,.016);tube([(KX0+.045,(y0+y1)/2,ZG+1.0),(KX0+.045,(y0+y1)/2,ZG+1.86)],.008,'gilt',4);L_(Tr(KX0+.05,yc+sg*.07,ZG+1.0)@Ry(90),[(.03,0),(.018,.03),(.035,.055),(0,.075)],'gilt',12)
    frame_(Tr(KX0+.03,0,0)@Rz(90),yc-w-.05,yc+w+.05,ZG,ZG+2.08,0,.04);tube([(KX0+.06,yc+.42*cos(t),ZG+2.09+.12*sin(t)) for t in np.linspace(0,pi,13)],.03,'gilt',5)
for y in(-22.2,-24.72):sconce((KX0,y,ZG+1.62),(1,0,0),8)
_es9=[Vector((XC,CYE))]+[Vector((XC,y)) for y in np.linspace(CYE,-26.4,15)[1:]]+[Vector((-3.5*cos(t),-26.4-3.75*sin(t))) for t in np.linspace(0,rad(66),60)[1:]];_ac9=[0]
for a,b in zip(_es9,_es9[1:]):_ac9.append(_ac9[-1]+(b-a).length)
SL=_ac9[-1];HWS=.56
def sp(u):  # a place on the stair's middle line, u from 0 (top) to 1, and the way out to its left
    d=u*SL;i=max(1,min(len(_ac9)-1,next((k for k,q in enumerate(_ac9) if q>=d-1e-9),len(_ac9)-1)));t=(d-_ac9[i-1])/(_ac9[i]-_ac9[i-1]);a,b=_es9[i-1],_es9[i];w=(_es9[min(i+1,len(_es9)-1)]-_es9[max(0,i-2)]).normalized();return a.lerp(b,t),Vector((w.y,-w.x))   # towards the glass
json.dump(dict(mid=[[round(p.x,3),round(p.y,3)] for p in _es9[::4]+_es9[-1:]],half=HWS,top=ZG,length=SL),open('/tmp/bld/out/stern_stair.json','w'))
NS9=22
for i in range(NS9):
    z=ZG*(1-(i+1)/NS9)+.0;q=[sp((i+k*.5)/NS9) for k in(0,1,2)];L9=[p+n*HWS for p,n in q];R9=[p-n*HWS for p,n in q];zz=z if i<NS9-1 else .004
    reg(new('trd',[(p.x,p.y,zz) for p in L9+R9],[(0,1,4,3),(1,2,5,4)]),'mahog2',smooth=False);a,na=q[0];zt=ZG*(1-i/NS9);reg(new('rsr',[(p.x,p.y,h) for p in(a+na*HWS,a-na*HWS) for h in(zz,zt)],[(0,1,3,2)]),'upper',smooth=False)
    a,na=sp(i/NS9);b,nb=sp((i+1)/NS9);f9=lambda p,n,k:p+n*k;reg(new('rnr',[(*f9(a,na,.3),zz+.008),(*f9(b,nb,.3),zz+.008),(*f9(b,nb,-.3),zz+.008),(*f9(a,na,-.3),zz+.008)],[(0,1,2,3)]),'rugg',smooth=False)
UU=np.linspace(0,1,23);zs9=lambda u:ZG*(1-u)
for sg in(-1,1):
    V=[];[V.extend([(*(p+n*sg*(HWS+.02)),max(0,zs9(u)-.34)),(*(p+n*sg*(HWS+.02)),zs9(u)+.05)]) for u in UU for p,n in[sp(u)]]
    reg(new('strg',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(22)]),'upper2');tube([V[2*i+1] for i in range(23)],.03,'gilt',6);balu([(*(p+n*sg*(HWS+.01)),zs9(u)+.06) for u in np.linspace(.0,1,17) for p,n in[sp(u)]],step=.22 if sg<0 else .30,base=False)
V=[];[V.extend([(*(p+n*HWS),max(.0,zs9(u)-.30)),(*(p-n*HWS),max(.0,zs9(u)-.30))]) for u in UU for p,n in[sp(u)]];reg(new('sofs',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(20)]),'upper2')
# the walls and ceiling of the tall stern
ST9=[i for i in range(n_) if OUTL[i][1]<=S2+.02];P9=[(-SW,S2)]+[tuple(OUTL[i]) for i in ST9 if OUTL[i][1]<S2-.02]+[(SW,S2)];k9=len(P9)
for z0,z1,m in((3.38,LH,'upper2'),):reg(new('stw',[(x,y,z) for x,y in P9 for z in(z0,z1)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(k9-1)]),m)
for z,q,m in((3.42,.05,'mahog2'),(3.56,.018,'gilt'),(LH-.14,.018,'gilt'),(LH-.02,.06,'gilt')):tube([(x*.985,y*.9985+.03,z) for x,y in P9],q,m,6)
reg(new('stc',[(x,y,LH) for x,y in P9],[tuple(range(k9))]),'upper2',smooth=False)
oval(0,-27.3,0,1.75,1.75,zf=lambda x,y:LH-.02);chand(0,-27.3,5.15,LH-.06,6,.42,26) if 0 else None
for a,b,z0 in((-SW,KX0,ZG-.3),(KX1,SW,ZG-.3)):B_(I4,a,b,S2-.05,S2-.01,3.5,LH,'upper2',bev=0)
B_(I4,KX0,KX1,S2-.05,S2-.01,3.5,ZG-.02,'upper2',bev=0);B_(I4,KX0,KX1,S2-.05,S2-.01,ZG+2.25,LH,'upper2',bev=0);frame_(I4,KX0,KX1,ZG,ZG+2.25,S2-.07,.035)
[light((x,-27.6,5.6),22,(1,.88,.70),.5) for x in(-2.2,2.2)]
for s in(-1,1):xa,xb=min(s*1.2,s*5.5),max(s*1.2,s*5.5);face(Tr(xa,S2-.04,0),xb-xa,[(0,.95,'mahog'),(.95,3.5,'white')],1.45) if BUILD else 0;sconce((s*2.0 if s<0 else 1.55,S2-.05,1.9),(0,-1,0),12)
'''
GALL=r'''# ---------------- the landing behind the saloon's balconies: the lift to the roof, the painting, the closed doors to the kitchen and the rulers' cabins, a glass ceiling under the silk gas bag
GX0,GX1,GY1=-5.56,5.56,-21.72;KX0,KX1=-4.25,-2.75;XC=-3.5;mat('etch',(.95,.80,.55),.5,1.4);LH=6.20;WR=[(0,.95,'mahog'),(.95,LH-ZG,'silk')]
plain_(reg(new('lnf',[(-5.6,GY1,ZG+.004),(5.6,GY1,ZG+.004),(5.6,S1+.05,ZG+.004),(-5.6,S1+.05,ZG+.004)],[(0,1,2,3)]),'mahog2',smooth=False));B_(I4,-5.0,.6,-20.6,S1-.55,ZG,ZG+.014,'rugg',bev=0)
face(Tr(-5.6,GY1,ZG)@Rz(90),S1-GY1,WR,1.6);face(Tr(5.6,S1,ZG)@Rz(-90),S1-GY1,WR,1.6);face(Tr(-3.95,S1-.04,ZG),7.9,WR,1.58)
for a,b in((-5.6,KX0),(KX1,-1.35),(-.15,2.95),(4.25,5.6)):face(Tr(b,GY1+.10,ZG)@Rz(180),b-a,WR,1.5)
B_(I4,-1.35,-.15,GY1,GY1+.04,ZG+2.05,LH,'mahog',bev=0);face(Tr(KX1,GY1+.10,ZG)@Rz(180),KX1-KX0,[(2.2,LH-ZG,'mahog')],1.5);[colu(x,GY1+.10,ZG,ZG+2.2,.05) for x in(KX0,KX1)];B_(I4,KX0-.12,KX1+.12,GY1,GY1+.2,ZG+2.2,ZG+2.28,'gilt',bev=.02)
for a,b,t in((KX0,KX1,'CABINS'),(2.95,4.25,'KITCHEN')):   # the kitchen never opens; behind CABINS runs the corridor to the stern
    c=(a+b)/2;t=='KITCHEN' and B_(I4,a,b,GY1,GY1+.02,ZG,LH,'mahog',bev=0)
    for s in(-1,1) if t=='KITCHEN' else ():B_(I4,min(c,c+s*.60),max(c,c+s*.60),GY1+.02,GY1+.06,ZG+.02,ZG+2.05,'mahog2',bev=.01);put(tube([(.15*cos(t_),0,.15*sin(t_)) for t_ in np.linspace(0,2*pi,25)],.022,'gilt',6),Tr(c+s*.30,GY1+.07,ZG+1.55));put(L_(I4,[(0,0),(.14,0)],'dimglow',20),Tr(c+s*.30,GY1+.066,ZG+1.55)@Rx(-90));B_(I4,c+s*.06-.02,c+s*.06+.02,GY1+.06,GY1+.10,ZG+.9,ZG+1.2,'gilt',bev=.01)
    t=='KITCHEN' and frame_(I4,a,b,ZG,ZG+2.1,GY1+.07,.03)
    cu=bpy.data.curves.new('nm','FONT');cu.body=t;cu.size=.17;cu.align_x='CENTER';cu.extrude=.004;cu.font=bpy.data.fonts.load('/tmp/bld/sign.ttf');o=bpy.data.objects.new('nm',cu);bpy.context.collection.objects.link(o);o.matrix_world=Tr(c,GY1+(.07 if t=='KITCHEN' else .08),ZG+(2.17 if t=='KITCHEN' else 1.98+.36))@Rz(180)@Rx(90);o.data.materials.append(MATS['gilt'])
SX0,SX1,SYa,SYb=-3.4,.5,-21.0,-19.1   # the ceiling: white, with a skylight onto the silk
for q in((-5.6,SX0,GY1,S1),(SX0,SX1,GY1,SYa),(SX0,SX1,SYb,S1),(SX1,.85,GY1,S1),(2.25,5.6,GY1,S1),(.85,2.25,GY1,-20.95),(.85,2.25,-19.45,S1)):B_(I4,*q,LH,LH+.03,'upper2',bev=0)
tube([(SX0,SYa,LH),(SX1,SYa,LH),(SX1,SYb,LH),(SX0,SYb,LH),(SX0,SYa,LH)],.045,'gilt',8)
for x in np.linspace(SX0,SX1,8)[1:-1]:tube([(x,SYa,LH+.01),(x,SYb,LH+.01)],.018,'gilt',5)
for x in(-3.5,0,3.5):light((x,-20.0,5.9),26,(1,.86,.66),.4)
for x in(-3.95+1.58,-3.95+1.58*3,-3.95+1.58*4):sconce((x,S1-.04,ZG+1.62),(0,-1,0),9)
for x in(-2.2,1.5-.1):sconce((x,GY1+.10,ZG+1.62),(0,1,0),9)
light((-1.5,-20,7.0),50,(1,.82,.56),.5)
def portrait(k,side,y,w=.92,h=1.16,z=ZG+1.60):  # the seven rulers, a little lamp under each pair
    x=(GX0+.05) if side<0 else (GX1-.05);e=-side;P=[(x+e*.02,y+e*w/2 if side<0 else y-w/2*-1*-1,z-h/2)]
    a,b=(y-w/2,y+w/2) if side<0 else (y+w/2,y-w/2);quad([(x+e*.03,a,z-h/2),(x+e*.03,b,z-h/2),(x+e*.03,b,z+h/2),(x+e*.03,a,z+h/2)],'port%d'%k,[(1,0),(0,0),(0,1),(1,1)] if 0 else [(0,0),(1,0),(1,1),(0,1)])
    for q,r_ in((.0,.055),(.07,.022)):tube([(x+e*.04,a_*1.0,z_) for a_,z_ in((min(a,b)-q,z-h/2-q),(max(a,b)+q,z-h/2-q),(max(a,b)+q,z+h/2+q),(min(a,b)-q,z+h/2+q),(min(a,b)-q,z-h/2-q))],r_,'gilt',8)
for k in range(7):picture('port%d'%k,'/tmp/bld/port_%d.png'%k,.5)
for k,side,y in((0,-1,-7.75),(1,-1,-10.55),(2,-1,-13.6),(3,-1,-16.7),(4,1,-10.55),(5,1,-13.6),(6,1,-16.7)):portrait(k,side,y,w=1.0,h=1.26,z=ZG+1.58)
'''
a_="    return s\nSTAIR=r'''";assert P_.count(a_)==1;P_=P_.replace(a_,"    return lux(s)\nSTAIR=r'''")
ONEX=r'''
ONE.update(upa=((-3.3,-4.75,5.62),(.8,-12.5,4.9),92,.35),upb=((4.75,-10.6,5.62),(-.6,-3.2,4.7),92,.35));ONE.update(flr=((0,-8.7,5.85),(0,-14.0,.55),98,.45),table=((2.5,5.2,1.72),(-.35,-4.2,3.15),100,.45),fore=((-1.5,-3.4,1.80),(.45,4,2.45),96,.35),under=((-3.3,-2.4,1.68),(-3.0,-10,1.95),84,.45),saloon=((.9,-7.2,1.72),(-.25,-17,3.35),100,.5),dine=((-2.75,-9.15,1.72),(-5.35,-13.2,1.35),88,.5),star=((.9,-15.9,1.75),(4.9,-9.9,1.5),94,.45),back=((-1.6,-17.6,1.72),(.6,-7,3.4),100,.5),gal=((-4.75,-7.3,5.65),(1.2,-16.5,3.9),94,.45),gal2=((.35,-7.3,5.62),(-.1,-18,4.15),92,.45),balc=((-5.2,-5.9,5.6),(2.2,2.2,2.2),96,.35),land=((-5.1,-18.85,5.6),(.9,-21.3,5.05),92,.45),passage=((.0,-16.2,1.7),(.0,-26,1.6),80,.45),stairs=((3.9,-26.2,1.7),(-2.9,-28.0,2.3),96,.5),corr=((-3.5,-20.3,5.6),(-3.6,-26,4.6),84,.5),down=((-3.5,-24.9,5.6),(-1.3,-29.8,2.2),92,.45))
FOLK=[('germany:folded',-2.6,.6,0,(0,0)),('austria:point',2.6,-.4,0,(0,0)),('russia:lapel',.3,2.65,0,(0,0)),('england:point',-5.65,-1.85,2.36,(0,-1)),('italy:welcome',3.0,-4.6,3.95,(0,2)),
 *[(n,-3.90,y,0,(-40,y),dict(seat=.47)) for n,y in(('france:sitTalk',-10.27),('turkey:sitBack',-11.38),('austria:sit',-13.61),('italy:sitBack',-15.83))],
 ('england:lean',2.25,-10.3,0,(3.9,-9.4)),('germany:lapel',3.95,-14.35,0,(8,-14.9)),('russia:stand',2.9,-16.4,0,(4.2,-17.6)),
 ('england:stand',-3.95,-14.4,3.96,(0,-18.4)),('france:welcome',3.95,-12.4,3.96,(0,-13)),('russia:stand',3.95,-13.6,3.96,(3.9,-12)),('austria:relax',-1.2,-16.4,20.55,(1,-16)),('germany:lapel',-1.9,-19.9,3.96,(-3.5,-21)),('italy:welcome',2.1,-22.2,0,(3.4,-22.6)),('germany:lapel',4.3,-22.7,0,(2,-22.6)),('england:stand',-.75,-27.5,0,(0,-28)),('turkey:stand',.75,-28.5,0,(0,-28))];FOLK=[(f[0],f[1]+(1 if f[1]>0 else -1)*(float(os.environ.get('VX','3.45'))-3.45))+tuple(f[2:]) if f[3]==3.96 and abs(f[1])==3.95 else f for f in FOLK]
'''
if os.environ.get('DECK'):ONEX+="""
ONE.update(dka=((3.9,-30.9,1.72),(-1.6,-39.5,1.0 if os.environ['DECK']=='side' else 2.0),92,.15),dkb=((17,-47,4.5),(-.5,-34,3.0),62,.1),dkc=((30,-70,5),(0,-57,3.5),84,.1))
FOLK+=[('germany:lapel',-2.4,-33.2,0,(0,-37)),('england:stand',-1.4,-33.5,0,(-2.4,-33))]+([('france:welcome',-1.2,-37.25,.43,(0,-37.3)),('turkey:stand',1.2,-37.3,.43,(0,-37.3))] if os.environ['DECK']=='side' else [('russia:stand',0,-60,-.23,(0,-34))])
"""
a_="exec(compile(O_,'old_hull','exec'))";assert P_.count(a_)==1;P_=P_.replace(a_,ONEX+a_)
LOFT2=r"""LYA,LYB=-25.1,-21.75;B_(I4,-2.45,2.45,LYA,LYB,ZG-.12,ZG-.06,'cream3',bev=0);plain_(reg(new('lnf',[(-2.45,LYA,ZG+.002),(2.45,LYA,ZG+.002),(2.45,LYB,ZG+.002),(-2.45,LYB,ZG+.002)],[(0,1,2,3)]),'mahog2',smooth=False))
_wr=[(0,.95,'mahog'),(.95,2.70,'white')];face(Tr(-2.42,LYA,ZG)@Rz(90),LYB-LYA,_wr,1.1);face(Tr(2.42,LYB,ZG)@Rz(-90),LYB-LYA,_wr,1.1);face(Tr(2.42,LYA+.03,ZG)@Rz(180),4.84,_wr,1.2);face(Tr(-.12,LYB-.02,ZG),2.54,_wr,1.25);face(Tr(-2.42,LYB-.02,ZG),1.04,_wr,1.0)
B_(I4,-1.38,-.12,LYB-.04,LYB,ZG+2.05,ZG+2.9,'mahog',bev=0)
L_(Tr(.55,-23.6,ZG),[(0,.014),(1.25,.014),(1.32,.004)],'rugg',40);tube([(.55+1.16*cos(t),-23.6+1.16*sin(t),ZG+.016) for t in np.linspace(0,2*pi,49)],.012,'upper2',3)
mat('silkglow2',(.80,.66,.44),.7,.34)
for s in(-1,1):   # a bag hangs down between its nets: low in its middle, its seams drawn in
    nx,ny=10,25;V=[];x0,x1=0,s*2.46
    for j in range(ny+1):
        v=j/ny;y=LYA+(LYB-LYA)*v;seam=abs(sin(pi*v*5))**.45
        for i in range(nx+1):
            u=i/nx;belly=max(0.,1-abs(2*u-1)**2.3)**.55;V.append((x0+(x1-x0)*u,y,ZG+2.62-(.50+.06*seam)*belly-.03*seam))
    reg(new('bag9',V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]),'silkglow2')
    for k in range(1,5):
        y=LYA+(LYB-LYA)*k/5;tube([(x0+(x1-x0)*u,y,ZG+2.607-.512*max(0.,1-abs(2*u-1)**2.3)**.55) for u in np.linspace(0,1,11)],.016,'rope',4)
tube([(0,LYA,ZG+2.60),(0,LYB,ZG+2.60)],.05,'mahog2',6)
for x in(-1.2,1.2):light((x,-23.4,ZG+1.95),7,(1,.80,.52),.5)
"""
PAINTING=r"""picture('oil','/tmp/bld/oil.png',.35)
B_(M,.06,1.14,-.02,.012,.06,1.99,'mahog2',bev=0);[B_(M,*q,'gilt',bev=.014) for q in((0,1.2,-.045,.05,0,.10),(0,1.2,-.045,.05,1.95,2.05),(0,.10,-.045,.05,0,2.05),(1.10,1.2,-.045,.05,0,2.05))];[B_(M,*q,'gilt',bev=0) for q in((.10,1.10,.012,.032,.10,.13),(.10,1.10,.012,.032,1.92,1.95),(.10,.13,.012,.032,.10,1.95),(1.07,1.10,.012,.032,.10,1.95))]
quad([M@Vector(p) for p in((1.07,.018,.13),(.13,.018,.13),(.13,.018,1.92),(1.07,.018,1.92))],'oil',[(0,0),(1,0),(1,1),(0,1)]);B_(M,.14,1.06,-.045,-.02,.95,1.05,'mahog',bev=0)
"""
if BUILD:
    i=P_.index("TERR=r'''part('top')");j=P_.index("LOFT=r'''",i);P_=P_[:i]+"TERR='''part('top')\n'''\n"+P_[j:]
    a_="exec(compile(T_,'plan_one','exec'))''')";assert P_.count(a_)==1;P_=P_.replace(a_,'''i=T_.index("i=_L0.index(\\"S.render.engine");T_=T_[:i]+"exec(compile(open(os.path.join(_A,'lux_build.py')).read(),'lux_build','exec'))"
'''+a_)
    def q_(a,b,n=1):
        global P_;assert P_.count(a)==n,(P_.count(a),a[:80]);P_=P_.replace(a,b)
    q_("q=[(-SW,S2),(SW,S2),(SW,S1),(-SW,S1)];","q=[(-1.2,S2),(1.2,S2),(1.2,S1),(-1.2,S1)];")   # bar and bath bring their own floor
    q_("openbasket(M@Rz(90),1.5,1.02,1.2) if 1 else 0;","openbasket(M@Rz(-90),1.5,1.02,1.2);")   # the way in lies forward, where one comes from
    q_("np.linspace(0,2*pi,7)[:-1]+.52:tube([(1.5*cos(a),SY","np.linspace(0,2*pi,7)[:-1]:tube([(1.5*cos(a),SY")   # no post in the middle of the way in
    q_("exec(cut_(_LI,'_txt=','recolor(\\'alu\\''))","exec(cut_(_LI,'_txt=','recolor(\\'alu\\''));clock_=lambda *a,**k:0")   # the page hangs the real clocks, whose cards fall
    q_("M=Tr(-1.35,LYB+.08,ZG)@Rz(38)","_k9=len(OBJ);M=Tr(-1.35,LYB+.08,ZG);M9p=M.copy()")
    q_("L_(Tr(.9,-23.8,ZG),[(0,0),(.25,0)","MOVE['dloft']=(M9p,OBJ[_k9:])\nL_(Tr(.9,-23.8,ZG),[(0,0),(.25,0)")
    P_=P_.replace("step=.155,base=True","step=.235,base=True").replace("np.arange(-17.6,-9.2,.84)","np.arange(-17.3,-9.2,1.5)").replace("cu.size=.17","cu.size=.17;cu.resolution_u=2").replace("cu.extrude=.004","cu.extrude=0")
    q_("exec(compile(O_,'old_hull','exec'))","FOLK=[]\nexec(compile(O_,'old_hull','exec'))")
exec(compile(P_,'plan_one','exec'))
