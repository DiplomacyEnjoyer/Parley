# Round 2, the callousness built into the rooms: opera glasses at every place, captured flags along the balconies, the king's war-game chest. Concept pictures only, on top of plan_lux.py.
#   VIEW=glasses,flags,chest SPP=14 SIZE=1400 python3 empire.py view  -> /tmp/bld/out/emp_<view>.png     (inputs as for plan_lux.py)
import os,sys
from PIL import Image,ImageDraw,ImageFilter
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../worlds/airship-source');sys.path.insert(0,A);os.environ.setdefault('PRE','emp');os.environ.setdefault('WALL','0');s=open(A+'/plan_lux.py').read()
def r(a,b):
    global s;assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
def flag(k):   # the national flags of 1901, sun-bleached
    W,H=480,320;im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im);h=lambda *c:[d.rectangle((0,H*i/len(c),W,H*(i+1)/len(c)),fill=x) for i,x in enumerate(c)];v=lambda *c:[d.rectangle((W*i/len(c),0,W*(i+1)/len(c),H),fill=x) for i,x in enumerate(c)]
    wh,rd,bl=(214,204,182),(140,28,26),(28,42,92)
    if k=='fr':v(bl,wh,rd)
    if k=='de':h((22,20,20),wh,rd)
    if k=='at':h(rd,wh,rd)
    if k=='ru':h(wh,(34,58,118),rd)
    if k=='it':v((36,88,50),wh,rd);d.polygon([(215,110),(265,110),(265,175),(240,210),(215,175)],fill=rd,outline=bl,width=7);d.rectangle((234,114,246,200),fill=wh);d.rectangle((219,142,261,154),fill=wh)
    if k=='tr':h(rd);d.ellipse((130,80,290,240),fill=wh);d.ellipse((165,92,300,227),fill=rd);import math;d.polygon([(300+(34 if i%2==0 else 14)*math.cos(i*math.pi/5+math.pi),160+(34 if i%2==0 else 14)*math.sin(i*math.pi/5)) for i in range(10)],fill=wh)
    if k=='gb':
        h(bl);[d.line(p,fill=wh,width=62) for p in((0,0,W,H),(0,H,W,0))];[d.line(p,fill=rd,width=22) for p in((0,0,W,H),(0,H,W,0))]
        d.rectangle((W/2-54,0,W/2+54,H),fill=wh);d.rectangle((0,H/2-54,W,H/2+54),fill=wh);d.rectangle((W/2-32,0,W/2+32,H),fill=rd);d.rectangle((0,H/2-32,W,H/2+32),fill=rd)
    import random,numpy as np;random.seed(k);a=np.asarray(im).astype(float);n=np.asarray(Image.effect_noise((60,40),90).resize((W,H),Image.BICUBIC)).astype(float)/128;a=a*(.62+.20*n[...,None])+np.array((26,20,12))   # old, sooty, mended cloth
    im=Image.fromarray(a.clip(0,255).astype('uint8'));d=ImageDraw.Draw(im)
    for _ in range(9):x,y,q=random.randint(60,470),random.randint(10,310),random.randint(2,7);d.ellipse((x-q,y-q,x+q,y+q*1.3),fill=(14,11,9))
    im.save('/tmp/bld/flag_%s.png'%k)
for k in('fr','de','at','ru','it','tr','gb'):flag(k)
r("VX=3.45;","VX=4.1;")
for a in("('england:stand',-3.95,","('france:welcome',3.95,","('russia:stand',3.95,-13.6"):r(a,a.replace('3.95','4.75'))
# 1. opera glasses laid at every place, by the knife
r("for y in [(a+b)/2 for a,b in zip(DY,DY[1:])][::2]:M=Tr(DX-.58","""mat('pearl9',(.80,.76,.70),.22)
for i,y in enumerate(DY):
    M=Tr(DX-.25,y-.345,.770+.043)@Rz(90+(i*37%23-11))@Rx(90)@Matrix.Scale(1.4,4)
    for e in(-.031,.031):L_(M@Tr(e,0,0),[(0,0),(.027,0),(.029,.004),(.029,.012),(.026,.016),(.019,.050),(.0165,.054)],'pearl9',20);L_(M@Tr(e,0,0),[(.030,.002),(.031,.006),(.030,.010)],'gilt',20);L_(M@Tr(e,0,.054),[(.0175,0),(.019,.004),(.019,.014),(.017,.017),(.011,.016)],'gilt',20)
    for z in(.016,.050):B_(M@Tr(0,0,z),-.030,.030,-.006,.006,0,.005,'gilt',bev=0)
    L_(M@Tr(0,0,.018),[(0,0),(.007,0),(.007,.012),(.010,.014),(.010,.024),(.007,.026),(.007,.034),(0,.034)],'gilt',14)
for y in [(a+b)/2 for a,b in zip(DY,DY[1:])][::2]:M=Tr(DX-.58""")
# 2. captured flags on poles along both balconies, as in the soldiers' church of the Invalides
r("for s in(-1,1):   # a door at the end of each balcony","""for k9 in('fr','de','at','ru','it','tr','gb'):picture('fl_'+k9,'/tmp/bld/flag_%s.png'%k9,.92)
def captured(s,y,k,sd):
    p0=Vector((s*(VX-.03),y,ZG-.10));p1=p0+Vector((-s*1.10,0,.50));tube([p0,p1],.019,'mahog2',8);d=(p1-p0).normalized();L_(Matrix.Translation(p1)@Vector((0,0,1)).rotation_difference(d).to_matrix().to_4x4(),[(0,0),(.022,0),(.034,.03),(.014,.07),(.026,.11),(0,.20)],'gilt',12);L_(Matrix.Translation(p0)@Vector((0,0,1)).rotation_difference(d).to_matrix().to_4x4(),[(.045,-.02),(.045,.06),(.028,.10)],'gilt',12)
    nu,nv=26,14;V=[];U=[];hoist=.86;fly=1.12   # the cloth falls straight down from the slanting pole, in folds
    for j in range(nv+1):
        v=j/nv
        for i in range(nu+1):
            u=i/nu;q=p1-d*(.03+hoist*v);a=.055*min(1,u*3);drop=fly*u*(.95-.12*v)
            tat=.05*(sin(v*31+sd*3)+sin(v*53+sd))*max(0,u-.9)*10+(.16*max(0,sin(v*23+sd*5))**6 if u>.99 else 0)
            V.append((q.x+s*(.20*u*(1-v))+.02*sin(u*6+sd),q.y+a*sin(v*17+u*2.2+sd)+.05*u*sin(sd*2+u*4),q.z-drop+tat));U.append((u,1-v))
    o=new('capt',V,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]);w=o.data.uv_layers.new(name='u');[setattr(w.data[l.index],'uv',U[l.vertex_index]) for l in o.data.loops];o.data.materials.append(MATS['fl_'+k]);OBJ.append(o);[setattr(f,'use_smooth',True) for f in o.data.polygons]
for s,ks in((-1,('fr','ru','at','tr')),(1,('gb','it','ru','de'))):
    for i,k in enumerate(ks):captured(s,-10.55-1.9*i,k,i+3*s+5)
for s in(-1,1):   # a door at the end of each balcony""")
# 3. the king's war-game chest, where the telescope stood
r("M=Tr(4.55,-14.35,0)@Rz(-90);[tube(","""def tk9(M,m):B_(M,-.030,.030,-.017,.017,.0,.017,m,bev=.004);B_(M,-.016,.012,-.011,.011,.017,.028,m,bev=.003);B_(M,.012,.040,-.0025,.0025,.020,.025,m,bev=0)
def sh9(M,m):B_(M,-.034,.034,-.011,.011,.0,.012,m,bev=.005);B_(M,-.014,.012,-.007,.007,.012,.021,m,bev=.002);L_(M@Tr(-.002,0,.020),[(.004,0),(.004,.012),(0,.012)],m,8)
mat('baize9',(.018,.060,.034),.95)
M9=Tr(4.72,-13.9,0)@Rz(-90);CW,CD=.66,.30;B_(M9,-CW,CW,-CD,CD,.10,.16,'mahog2',bev=.01);B_(M9,-CW,-CW+.05,-CD,CD,.16,.94,'mahog2',bev=.006);B_(M9,CW-.05,CW,-CD,CD,.16,.94,'mahog2',bev=.006);B_(M9,-CW,CW,CD-.03,CD,.16,.94,'mahog2',bev=0);B_(M9,-CW-.03,CW+.03,-CD-.03,CD+.03,.94,.975,'mahog2',bev=.012)
for a in(-1,1):
    for b in(-1,1):L_(M9@Tr(a*(CW-.07),b*(CD-.07),0),[(0,0),(.022,0),(.045,.05),(.030,.10),(0,.10)],'gilt',14)
COL9=dict(AUSTRIA=(.50,.055,.03),ENGLAND=(.045,.07,.26),FRANCE=(.10,.33,.50),GERMANY=(.045,.045,.05),ITALY=(.05,.25,.09),RUSSIA=(.62,.58,.52),TURKEY=(.62,.44,.07))
def drawers9():
    for k,(nm,c) in enumerate(COL9.items()):
        mat('pc9_'+nm,c,.32);z=.825-.108*k;o9={1:.19,3:.40}.get(k,0);D=M9@Tr(0,-o9,z);B_(D,-CW+.055,CW-.055,-CD-.005,-CD+.016,0,.102,'mahog',bev=.004)
        for a in(-.38,.38):L_(D@Tr(a,-CD-.005,.05)@Rx(90),[(0,0),(.010,0),(.008,.010),(.016,.018),(.010,.028),(0,.030)],'gilt',12)
        B_(D,-.10,.10,-CD-.010,-CD-.005,.030,.072,'gilt',bev=0);cu=bpy.data.curves.new('t9','FONT');cu.body=nm;cu.size=.030;cu.align_x='CENTER';cu.extrude=.0006;ot=bpy.data.objects.new('t9',cu);bpy.context.collection.objects.link(ot);ot.matrix_world=D@Tr(0,-CD-.0115,.040)@Rx(90);ot.data.materials.append(MATS['ink'])
        if o9:
            B_(D,-CW+.06,CW-.06,-CD+.016,-CD+.016+o9+.01,.004,.012,'baize9',bev=0)
            for e in(-1,1):B_(D,min(e*(CW-.06),e*(CW-.072)),max(e*(CW-.06),e*(CW-.072)),-CD,-CD+o9+.02,.004,.085,'mahog',bev=0)
            for j in range(int((o9-.02)/.072)+1 if o9<.2 else 5):
                for i in range(8):(tk9 if j%2==0 else sh9)(D@Tr(-.50+.143*i,-CD+.060+.072*j,.012)@Matrix.Scale(1.4,4),'pc9_'+nm)
drawers9()
light((3.6,-13.7,2.1),30,(1,.86,.66),.25)
if 0:M=Tr(4.55,-14.35,0)@Rz(-90);[tube(""")
r("('germany:lapel',3.95,-14.35,0,(8,-14.9))","('germany:lapel',3.55,-15.05,0,(4.7,-14.0))")
r("ONE.update(flr=","ONE.update(glasses=((-3.72,-12.72,1.40),(-5.3,-12.98,.78),64,.5),glasses2=((-3.55,-9.35,1.52),(-5.15,-12.3,.80),66,.5),flags=((.9,-6.9,1.72),(-.15,-16.5,3.95),92,.5),flags2=((4.9,-8.0,5.62),(-2.0,-14.2,4.2),80,.5),chest=((3.45,-13.45,1.60),(4.55,-13.95,.58),62,.55),flr=")
__file__=A+'/plan_lux.py';exec(compile(s,'plan_lux','exec'))
