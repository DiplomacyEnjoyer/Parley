# Three creepier places for the old men, each a place a 1901 airship would really have (for the verdict of 2 Jan 2027, 19:17 UTC). Rough pictures. Run by new_rooms.py after new_baths4.py.
# Views: shad,shad2 (the drying room: only shadows behind the sheets) . slee,slee2 (the berths: men who lie awake) . lis,lis2 (the listening room: where every speaking tube ends)
mat('dark5',(.045,.020,.011),.42);mat('paint5',(.10,.13,.115),.5);emis('bulb5',(1,.70,.38),9)
m=bpy.data.materials.new('sheet5');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.remove(N['Principled BSDF']);a_=N.new('ShaderNodeBsdfTranslucent');b_=N.new('ShaderNodeBsdfDiffuse');c_=N.new('ShaderNodeMixShader');c_.inputs[0].default_value=.28;[setattr(q.inputs['Color'],'default_value',(.86,.80,.68,1)) for q in(a_,b_)];L.new(a_.outputs[0],c_.inputs[1]);L.new(b_.outputs[0],c_.inputs[2]);L.new(c_.outputs[0],N['Material Output'].inputs['Surface']);MATS['sheet5']=m
def hung(M,w,z0,z1,m='sheet5',amp=.018,k=5.,seed=0):  # a sheet hanging from a rail, x along it
    n,q=49,13;V=[M@Vector((-w/2+w*i/(n-1),amp*(1-.75*j/(q-1))*sin(2*pi*k*i/(n-1)+seed+.5*sin(j*.5)),z0+(z1-z0)*j/(q-1)+(.02*sin(i*.35+seed) if j==0 else 0))) for i in range(n) for j in range(q)];return reg(new('sht',V,[(i*q+j,(i+1)*q+j,(i+1)*q+j+1,i*q+j+1) for i in range(n-1) for j in range(q-1)]),m)
def shell5(a,l,H,m,ceil='dark5',fl=True):  # a plain long room, door at y 0
    for p,q in((-a,-.56),(.56,a)):B_(I4,p,q,-.06,0,0,H,m,bev=0)
    gap5();B_(I4,-.56,.56,-.06,0,2.2,H,m,bev=0);[B_(I4,min(s*a,s*(a+.06)),max(s*a,s*(a+.06)),-.06,l,0,H,m,bev=0) for s in(-1,1)];B_(I4,-a,a,l,l+.06,0,H,m,bev=0);B_(I4,-a-.1,a+.1,-.1,l+.1,H,H+.06,ceil,bev=0);fl and planks(-a,a,0,l,.14);knockdoor(I4,'italy:stand')
# ---------------------------------------------------------------- the drying room: the ship's linen hangs in the engines' hot air; behind every sheet sits a man, and one sees only his shadow, which turns as one walks by. One sheet is drawn back, and the bench behind it is empty
def r_shad():
    a,l,H=3.6,5.75,2.75;shell5(a,l,H,'dark5');xs=1.35;n=4;w=1.30;y0=.55;eye=(.1,.6,1.66)
    for s in(-1,1):
        tube([(s*xs,.25,2.32),(s*xs,l-.1,2.32)],.018,'brass2',7);tube([(s*(a-.10),.2,.16),(s*(a-.10),l-.2,.16)],.05,'copper',8)
        for i in range(n+1):B_(I4,min(s*(xs+.06),s*a),max(s*(xs+.06),s*a),y0+i*w-.015,y0+i*w+.015,0,2.3,'dark5',bev=0)
        B_(I4,min(s*(xs+.52),s*(xs+1.1)),max(s*(xs+.52),s*(xs+1.1)),y0,y0+n*w,.42,.46,'mahog2',bev=0)
        for i in range(n):
            y=y0+(i+.5)*w;M=Tr(s*xs,y,0)@Rz(90);op=(s==1 and i==1)
            if op:hung(Tr(s*xs,y+w*.40,0)@Rz(90),.26,.14,2.30,amp=.07,k=4)
            else:hung(M,w-.05,.14,2.30,seed=i*1.7+s);dman(('bench','suit')[(i+(s>0))%2],Tr(s*(xs+.72),y,0)@Rz(90*s),(s*.2,y*.55+.3,1.66),False)
            for j in range(8):B=Tr(s*xs,y-w/2+.08+j*w/7.6,2.325);0
            L_(Tr(s*(a-.05),y,1.25)@Ry(-90*s),[(.0,0),(.05,.01),(.05,.03),(0,.06)],'bulb5',12);glow((s*(a-.12),y,1.20),85 if not op else 30,(1,.66,.34),.035)
    hung(Tr(0,l-1.0,0),2.6,.14,2.30,seed=3);tube([(-1.42,l-1.0,2.32),(1.42,l-1.0,2.32)],.018,'brass2',7);glow((0,l-.07,1.2),45,(1,.66,.34),.035);dman('bench',Tr(0,l-.42,0)@Rz(180),(0,0,1.66),False)
    bigmap(Tr(-1.45,.08,1.15)@Rz(180),1.15);clock_(Tr(1.05,.12,2.02),k=.34);plate(Tr(1.05,.03,1.55)@Rz(180)@Rx(90),'THESE MEN\nARE DEAF',.72,.30,.092);glow((0,2.9,2.6),5,(1,.66,.36),.2);glow((-.7,.7,2.45),4,(1,.66,.36),.1);glow((.9,.7,2.45),1.0,(1,.66,.36),.1);steam(-xs,xs,.05,l-.7,.05,H,.035)
# ---------------------------------------------------------------- the berths: two tiers along both walls as in a sleeping car, a man in every one, on his side, awake. One is made up and empty
def head5(p,u,look):  # a lying head: u points from the neck to the crown, the face turns as far as it can towards `look`
    p,u=Vector(p),Vector(u).normalized();f=Vector(look)-p;f=(f-u*f.dot(u)).normalized();x=f.cross(u);R=Matrix((x,f,u)).transposed().to_4x4();part4('bench','head',Matrix.Translation(p)@R,'men')
def r_slee():
    hw,l,H=1.02,6.5,2.72;dp=.82;a=hw+dp;shell5(a,l,H,'dark5');B=1.94;y0=.34;eye=(.1,.9,1.66)
    for s in(-1,1):
        q=lambda p,r:(min(s*p,s*r),max(s*p,s*r))
        for i in range(4):B_(I4,*q(hw,a),y0+i*(B+.06)-.03,y0+i*(B+.06)+.03,0,H,'mahog',bev=.005);tube([(s*(hw+.0),y0+i*(B+.06),0),(s*hw,y0+i*(B+.06),H)],.022,'brass2',7)
        B_(I4,*q(hw,a),0,y0,0,H,'mahog',bev=0);B_(I4,*q(hw+.02,a),y0,l,0,.34,'mahog',bev=0);B_(I4,*q(hw+.01,a),y0,l,2.28,H,'mahog',bev=0);tube([(s*hw,y0,2.28),(s*hw,l,2.28)],.018,'gilt',6)
        for zb in(.34,1.30):
            B_(I4,*q(hw,a),y0,l,zb,zb+.05,'mahog',bev=0);B_(I4,*q(hw-.01,hw+.03),y0,l,zb+.02,zb+.17,'mahog2',bev=.01);tube([(s*(hw-.01),y0,zb+.18),(s*(hw-.01),l,zb+.18)],.014,'gilt',6)
            for i in range(3):
                ya=y0+i*(B+.06)+.05;yb=ya+B-.08;empty=(s==1 and zb>1 and i==1);zm=zb+.16;B_(I4,*q(hw+.05,a-.03),ya,yb,zb+.05,zm,'linen',bev=.03);xm=s*(hw+.40)
                P=Matrix.Translation((xm,yb-.24,zm+.05))@Matrix.Diagonal((.30,.20,.085,1));ball(P,(0,0,0),1,'linen',18)
                L_(Tr(s*(a-.012),(ya+yb)/2,zm+.42)@Ry(-90*s),[(0,0),(.13,0)],'porth',24);L_(Tr(s*(a-.012),(ya+yb)/2,zm+.42)@Ry(-90*s),[(.13,-.01),(.13,.02),(.165,.03),(.18,0)],'gilt',24)
                if empty:B_(I4,*q(hw+.06,a-.05),ya+.03,yb-.72,zm,zm+.035,'linen',bev=.015);B_(I4,*q(hw+.06,a-.05),yb-.95,yb-.72,zm+.03,zm+.06,'linen',bev=.015);continue
                n_,k_=20,13;V=[]   # the sheet over him
                for u in np.linspace(0,1,n_):
                    h=(.10+.17*sin(min(1,u*1.15)*pi*.56)**1.0+.05*math.exp(-((u-.42)/.10)**2))*(1 if u<.985 else .8);wd=.20+.10*sin(u*pi*.55)
                    for v in np.linspace(-1,1,k_):V.append((xm+wd*1.18*v,ya+.05+u*(B-.60),zm+.004+h*max(0,1-abs(v)**2.6)))
                reg(new('ov',V,[(i_*k_+j,(i_+1)*k_+j,(i_+1)*k_+j+1,i_*k_+j+1) for i_ in range(n_-1) for j in range(k_-1)]),'linen')
                head5((xm-s*.02,yb-.42,zm+.17),(0,1,.12),eye)
            [glow((s*(hw+.25),y0+(i+.5)*(B+.06),zb+.86),.8,(1,.72,.44),.06) for i in range(3)];glow((s*(hw+.30),l-.1,zb+.72),.5,(1,.66,.36),.05)
    for y in(1.3,3.3,5.3):L_(Tr(0,y,H-.14),[(0,0),(.07,.02),(.09,.07),(.03,.14)],'bulb5',16);glow((0,y,H-.25),11,(1,.64,.34),.08)
    tube([(0,0,.0),(0,0,.01)],.01,'soot',4);bigmap(Tr(0,l-.06,1.05),1.35);clock_(Tr(0,l-.10,2.28)@Rz(180),k=.34);plate(Tr(.81,.03,1.62)@Rz(180)@Rx(90),'THESE MEN\nARE DEAF',.44,.20,.058)
# ---------------------------------------------------------------- the listening room: every speaking tube of the ship ends here, each at a man's ear
def r_lis():
    R,cy,H=2.95,2.62,2.95;cylw(R,cy,0,H,'dark5',-pi/2+.19,1.5*pi-.19);disc(R,cy,0,'mahog',0);domec(R,cy,H,.35,'dark5');lid(R,cy-R,cy+R,H+.5)
    for p,q in((-1.2,-.56),(.56,1.2)):B_(I4,p,q,-.33 if 0 else -.06,0,0,H,'dark5',bev=0)
    gap5();B_(I4,-.56,.56,-.06,0,2.2,H,'dark5',bev=0);knockdoor(I4,'italy:stand');eye=(.05,1.2,1.68);g=np.random.default_rng(3);N_=7
    for i in range(N_):
        t=rad(-28+236*i/(N_-1));x,y=(R-.42)*cos(t),cy+(R-.42)*sin(t);suited(x,y,(0,cy-.3),(eye[0],eye[1],1.62),(.030,.030,.034),pad=True);d=Vector((cos(t),sin(t),0));e=Vector((-sin(t),cos(t),0));o=Vector((x,y,0))
        for s in(-1,1):  # a horn at each ear, its tube runs up the wall and over the ceiling
            h=o+e*s*.33+Vector((0,0,1.66))+d*.02;ax=(-e*s).normalized();X=Matrix.Translation(h)@ax.to_track_quat('Z','Y').to_matrix().to_4x4();L_(X,[(.018,-.22),(.024,-.12),(.05,-.05),(.125,.03),(.13,.036),(.045,-.04),(0,-.14)],'brass2',20)
            w=h+e*s*.10-ax*.12;c9=Vector((0,cy,H+.16));P=[h-ax*.15,w-ax*.05+Vector((0,0,.0)),w+d*.16+Vector((0,0,.10)),Vector(((R-.05)*cos(t),cy+(R-.05)*sin(t),2.05))+e*s*.42,Vector(((R-.05)*cos(t),cy+(R-.05)*sin(t),H-.12))+e*s*.36,Vector(((R-.4)*cos(t),cy+(R-.4)*sin(t),H+.06))+e*s*.26,c9+d*.5+e*s*.06];tube(spl([tuple(p) for p in P],6) if 0 else P,.022,'brass2',8)
        for j in range(5):q=(j-2)*.085;b=rad(-28+236*(i+.5)/(N_-1));i<N_-1 and tube([((R-.05)*cos(b+q/R),cy+(R-.05)*sin(b+q/R),z) for z in(0,H)],.018,'brass2',7)
    L_(Tr(0,cy,H-.35),[(.62,.30),(.60,.24),(.30,.06),(.12,0),(0,0)],'brass2',40)
    L_(Tr(0,cy,0),[(0,0),(.34,0),(.30,.05),(.06,.12),(.055,.96),(.42,1.0),(.42,1.04),(0,1.04)],'mahog2',36);uvface([(x,cy+y,1.046) for x,y in((-.36,-.33),(.36,-.33),(.36,.33),(-.36,.33))],'livemap',[(0,0),(1,0),(1,1),(0,1)])
    L_(Tr(0,cy,2.30),[(.24,0),(.08,.15),(.02,.18),(0,.18)],'soot',28);tube([(0,cy,2.48),(0,cy,H)],.008,'soot',5);L_(Tr(0,cy,2.27),[(0,0),(.045,.01),(.045,.05),(0,.08)],'bulb5',14);glow((0,cy,2.22),62,(1,.74,.44),.05)
    clock_(Tr(0,.10,2.42),k=.34);plate(Tr(.88,.06,1.62)@Rz(180)@Rx(90),'THESE MEN\nARE DEAF',.52,.23,.066);[glow((1.9*cos(rad(q)),cy+1.9*sin(rad(q)),2.55),9,(1,.74,.46),.1) for q in(-10,45,90,135,190)]
for nm,(fn,c0_,c1_,pl) in dict(
 shad=(r_shad,((-.35,.35,1.66),(.25,4.2,1.25),92,1.1),((-.85,2.9,1.66),(1.5,.5,1.15),96,1.1),[('england_swim:lapel',-.55,3.9,0,(.5,3.4)),('austria_swim:welcome',.35,3.6,0,(-.5,3.9))]),
 slee=(r_slee,((.28,.25,1.62),(-.10,4.0,1.18),94,1.1),((-.55,1.2,1.60),(1.4,2.7,1.10),92,1.1),[('england_swim:lapel',-.35,4.1,0,(.5,3.4)),('austria_swim:welcome',.35,3.5,0,(-.4,4.2))]),
 lis=(r_lis,((.35,.28,1.68),(-.05,4.2,1.42),100,.9),((-1.1,3.9,1.68),(.9,1.1,1.42),100,.9),[('england:lapel',-.95,2.2,0,(.8,2.5)),('austria:lapel',.95,2.3,0,(-.8,2.4))])).items():
    if WANT(nm,nm+'2'):
        with place('%s %s2'%(nm,nm),Tr(0,-4.2,2.2)@Rz(90)) as P_:fn();[who(*q) for q in pl];P_.cam(nm,*c0_);P_.cam(nm+'2',*c1_)
