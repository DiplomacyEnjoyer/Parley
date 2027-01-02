# Three ideas of how the whole space works (the owner, 2027-01-02, 19:17 UTC: a division one sees but never has to walk around; a spiral stair that lands on the balcony itself).
# PART9=opera: the big map is the stage, two great peacock columns with round sofas mark the way in, a spiral stair by the after starboard windows.
# PART9=stairs: two spiral stairs stand between the rooms and are the division; the two stairs at the bow are gone. PART9=colonnade: columns below, open above, the same spiral stair aft.
# Rough shapes for pictures; nothing here is thinned out for a headset yet.
import bmesh
mat('blood9',(.105,.007,.012),.85);TAU=2*pi
def drop9(o,k):GRP[k].remove(o);OBJ.remove(o) if o in OBJ else 0;bpy.data.objects.remove(o)
def well9(cx,cy,R,z0,z1,keys=('upper','lower','lceil'),n=12):   # an upright round hole through everything between z0 and z1
    for k in keys:
        for o in list(GRP.get(k,())):
            if o.type!='MESH':continue
            lo,hi=bb(o)
            if hi[0]<cx-R or lo[0]>cx+R or hi[1]<cy-R or lo[1]>cy+R or hi[2]<z0 or lo[2]>z1:continue
            if all(math.hypot(x-cx,y-cy)<R for x in(lo[0],hi[0]) for y in(lo[1],hi[1])) and lo[2]>=z0 and hi[2]<=z1:drop9(o,k);continue
            M_=o.matrix_world;I_=M_.inverted();b=bmesh.new();b.from_mesh(o.data)
            for v in b.verts:v.co=M_@v.co
            for i in range(n):
                t=TAU*(i+.5)/n;d=Vector((cos(t),sin(t),0));bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=Vector((cx,cy,0))+d*R,plane_no=d,dist=1e-5)
            f=[q for q in b.faces if z0<=q.calc_center_median().z<=z1 and all((Vector((cos(TAU*(i+.5)/n),sin(TAU*(i+.5)/n)))).dot(Vector((q.calc_center_median().x-cx,q.calc_center_median().y-cy)))<R for i in range(n))]
            bmesh.ops.delete(b,geom=f,context='FACES')
            for v in b.verts:v.co=I_@v.co
            me=o.data.copy();b.to_mesh(me);o.data=me;b.free()
def eye3(p,nn,up,r,k=12):   # an eye anywhere: nn looks at you, up is the way the feather points
    p,nn,up=Vector(p),Vector(nn).normalized(),Vector(up);up=(up-nn*up.dot(nn)).normalized();w=up.cross(nn)
    for q,o,m,e,k_ in((1.,.010,'gilt',0,k),(.78,.016,'eyeg9',0,k-2),(.5,.022,'eyen9',-.10,k-4),(.17,.028,'gilt',.16,4)):
        reg(new('eye3',[tuple(p+nn*o+up*(r*(1.28*q*cos(t)+e))+w*(r*.92*q*sin(t))) for t in np.linspace(0,TAU,k_+1)[:-1]],[tuple(range(k_))]),m,smooth=False)
def tree9(x,y,z0,z1,R,r=.16,h=1.25,n=20,foot=True):   # a great column: the peacock's neck below, its tail spread all round under the ceiling
    L_(Tr(x,y,z0),([(r*2.0,0),(r*2.0,.10),(r*1.5,.16),(r*1.6,.24),(r*1.15,.34)] if foot else [(r*1.15,0)])+[(r,.5),(r*.92,z1-z0-h)],'upper2',20);L_(Tr(x,y,z0),[(r*1.25,.30),(r*1.3,.34),(r*1.12,.40)],'gilt',20)
    L_(Tr(x,y,z1-h),[(r*.95,-.10),(r*1.45,-.04),(r*1.1,.02),(r*1.35,.07),(r*.95,.12)],'gilt',20)
    T_=np.linspace(0,pi/2,9);pr=[(r+(R-r)*(1-cos(t)),h*sin(t)*.97) for t in T_];o=L_(Tr(x,y,z1-h),pr,'enam9',40)
    L_(Tr(x,y,z1),[(R-.02,-.06),(R+.05,-.05),(R+.05,0),(0,0)],'gilt',40)
    for i in range(n*2):
        a=TAU*i/(n*2);d=Vector((cos(a),sin(a),0));u1=1. if i%2==0 else .80
        P=[]
        for u in np.linspace(.05,.90*u1,7):t=u*pi/2;q=r+(R-r)*(1-cos(t));nn=(d*cos(t)*h-Vector((0,0,1))*sin(t)*(R-r)).normalized();P.append(Vector((x,y,z1-h+h*sin(t)*.97))+d*q+nn*.006)
        tube([tuple(p) for p in P],.009,'gilt',3);t=.90*u1*pi/2;nn=(d*cos(t)*h-Vector((0,0,1))*sin(t)*(R-r)).normalized();eye3(P[-1],nn,P[-1]-P[-2],(.085 if i%2==0 else .066)*min(1.25,R/1.5))
def borne9(x,y,R=1.02):   # a round sofa with its back to a column, as in the halls of grand hotels
    L_(Tr(x,y,0),[(R-.10,.0),(R-.08,.10)],'gilt',40);L_(Tr(x,y,0),[(R-.06,.10),(R,.16),(R,.38),(R-.05,.45),(R-.12,.47),(.52,.45),(.47,.60),(.42,.95),(.36,1.04),(.26,1.05)],'blood9',40)
    for a in np.linspace(0,TAU,17)[:-1]:tube([(x+(R+.004)*cos(a),y+(R+.004)*sin(a),z) for z in(.14,.40)],.008,'gilt',3)
    L_(Tr(x,y,1.03),[(.30,0),(.31,.05),(.20,.07)],'mahog2',24)
def spiral9(cx,cy,R,a0,turns,sgn,z1,r=.11,N=22,gap=50,col=None,well=True,rail_=True):   # foot at the angle a0, turning sgn; the last step is the floor above
    rh=z1/N;da=sgn*rad(360*turns)/(N-1);a0=rad(a0);H=lambda a:max(0,(a-a0)/da*rh)
    col=col or (lambda:L_(Tr(cx,cy,0),[(r*2,0),(r*2,.1),(r*1.2,.2),(r,.3),(r*.95,z1+1.0),(r*1.5,z1+1.06),(r*1.2,z1+1.16),(0,z1+1.24)],'upper2',18));col()
    for i in range(N-1):
        a,b=a0+da*i,a0+da*(i+1.10);z=(i+1)*rh;q=[a+(b-a)*t for t in(0,.5,1)];V=[(cx+r*.9*cos(t),cy+r*.9*sin(t)) for t in q]+[(cx+R*cos(t),cy+R*sin(t)) for t in q[::-1]];n_=len(V);F=tuple(range(n_))
        for zz,m,f in((z,'mahog2',F if sgn>0 else F[::-1]),(z-.05,'upper2',F[::-1] if sgn>0 else F)):reg(new('tr9',[(x,y,zz) for x,y in V],[f]),m,smooth=False)
        reg(new('te9',[(x,y,zz) for zz in(z-.05,z) for x,y in V],[(i_,(i_+1)%n_,n_+(i_+1)%n_,n_+i_) for i_ in range(n_)]),'gilt',smooth=False)
        W=[(cx+(.34 if j in(0,3) else R-.16)*cos(t),cy+(.34 if j in(0,3) else R-.16)*sin(t),z+.006) for j,t in enumerate((a,a,a+da,a+da))];reg(new('tc9',W,[(0,1,2,3) if sgn>0 else (3,2,1,0)]),'blood9',smooth=False)
        t=a+da*.5;e=.03;P=[(cx+(R-.03+s_)*cos(t+w_),cy+(R-.03+s_)*sin(t+w_),z+zz) for s_,w_,zz in((0,0,0),(e,.01,.35),(-e,-.01,.66),(0,0,.90+rh*.5))];tube(P,.011,'gilt',4);put(L_(I4,[(0,-.05),(.022,0),(0,.05)],'gilt',6),Tr(*P[2]))
    A=np.linspace(a0+da*.4,a0+da*(N-1),60);tube([(cx+(R-.03)*cos(a),cy+(R-.03)*sin(a),H(a)+.95+rh*.5) for a in A],.036,'mahog2',8)
    for dz0,dz1,m,o_ in((-.20,.03,'upper2',0),):
        for s_ in(-.012,.012):reg(new('ts9',[(cx+(R+.01+s_)*cos(a),cy+(R+.01+s_)*sin(a),max(0,H(a)+rh*.6+zz)) for a in A for zz in(dz0,dz1)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(59)]),m)
    for zz in(-.20,.03):tube([(cx+(R+.02)*cos(a),cy+(R+.02)*sin(a),max(0,H(a)+rh*.6+zz)) for a in A],.016,'gilt',4)
    L_(Tr(cx+(R-.03)*cos(a0),cy+(R-.03)*sin(a0),0),[(.07,0),(.07,.08),(.04,.14),(.036,.95),(.07,1.0),(.06,1.06),(.03,1.1),(.065,1.17),(.05,1.25),(0,1.29)],'gilt',14)
    a1=a0+da*(N-1);g=rad(gap)   # the rail round the hole, open where one steps off
    if rail_:
        B=np.linspace(a1+sgn*g,a1+TAU*sgn-sgn*.02,30);balu([(cx+(R+.09)*cos(a),cy+(R+.09)*sin(a),z1) for a in B],.98,.17)
        E=np.linspace(0,TAU,41)
        for zz,m,q in((z1-.02,'gilt',.03),(z1-.30,'gilt',.025)):tube([(cx+(R+.06)*cos(a),cy+(R+.06)*sin(a),zz) for a in E],q,m,5)
        reg(new('wl9',[(cx+(R+.06)*cos(a),cy+(R+.06)*sin(a),zz) for a in E for zz in(z1-.31,z1)],[(2*i+2,2*i,2*i+1,2*i+3) for i in range(40)]),'upper2')
    return a1
F2_=F2
def aft_stair():   # by the after starboard windows; the gallery goes round it in a bow, so that it is a box over the saloon as well
    cx,cy,R=5.48,-19.75,1.08
    for k in('lower',):
        for o in list(GRP[k]):
            if o.type=='MESH' and not mat0(o).startswith(('drape','pane','alu','woodf')):
                lo,hi=bb(o)
                if lo[0]>3.7 and hi[0]<6.55 and lo[1]>-21.28 and hi[1]<-18.55 and hi[2]<3.3 and mat0(o) not in('silk_','mahog','upper2'):drop9(o,k)
    part('upper');well9(cx,cy,2.04,3.4,5.2,n=24)
    Ro=2.04;A=np.linspace(rad(68),rad(292),40);hit=lambda a,q:(cx+q*cos(a),cy+q*sin(a));cl=lambda p:(min(p[0],6.66),max(-21.34,p[1]))
    FULL=np.linspace(0,TAU,73)
    for zz,m,fl in((F2-.005,'plainf',0),(F2-.30,'upper2',1)):
        V=[(*cl(hit(a,q)),zz) for a in FULL for q in(R+.05,Ro)];reg(new('br9',V,[((2*i,2*i+1,2*i+3,2*i+2) if not fl else (2*i+2,2*i+3,2*i+1,2*i)) for i in range(72)]),m,smooth=False)
    RA=np.linspace(rad(98),rad(228),40);RA=[a for a in np.linspace(rad(90),rad(270),60) if hit(a,Ro)[0]<4.93]
    e=[(*hit(a,Ro-.03),F2) for a in RA];balu(e);reg(new('bf9',[(*hit(a,Ro),zz) for a in RA for zz in(F2-.32,F2+.03)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(RA)-1)]),'upper2')
    for zz,q in((F2+.02,.03),(F2-.31,.03)):tube([(*hit(a,Ro+.01),zz) for a in RA],q,'gilt',5)
    for a in RA[3::7]:p=Vector((*hit(a,Ro+.02),F2-.15));eye3(p,(cos(a),sin(a),0),(0,0,1),.085)
    part('lower');spiral9(cx,cy,R,180,1.25,-1,F2)
def stage9():   # the big map as the stage of an opera house
    part('lower')
    for o in list(GRP['lower']):   # the four palms at the rear wall and the two lamps make room for the curtains
        lo,hi=bb(o)
        if o.type=='MESH' and lo[1]>-21.30 and hi[1]<-19.6 and min(abs(lo[0]),abs(hi[0]))>1.45 and max(abs(lo[0]),abs(hi[0]))<5.3 and lo[2]<3.3 and hi[2]<3.6 and mat0(o) in('leaf','leaf2','leaf3','bark','gilt'):drop9(o,'lower')
    a,b=BW9/2+.17,BZ9+BH9+.17;y=BY9+.34
    for s in(-1,1):
        x0,x1=sorted((s*(a+.02),s*(a+1.25)));velvet9(x0,x1,.02,b+.20,2.5,s,'blood9',y=y)
    n=7;swagY=y+.10
    for k in range(n):
        p,q=-a-1.25+(2*a+2.5)*k/n,-a-1.25+(2*a+2.5)*(k+1)/n;N,M_=14,6;V=[(p+(q-p)*i/N,swagY+.05*math.sin(pi*j/M_*2.5)+.03,b+.28-(.50*(.35+.65*math.sin(pi*i/N)))*j/M_) for j in range(M_+1) for i in range(N+1)]
        reg(new('swag9',V,[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(M_) for i in range(N)]),'blood9');tube([V[M_*(N+1)+i] for i in range(N+1)],.022,'gilt',4)
        put(L_(I4,[(0,-.16),(.035,-.13),(.02,-.03),(.04,0),(0,.03)],'gilt',8),Tr(p,swagY+.05,b+.10)) if k else None
    tube([(-a-1.3,swagY,b+.30),(a+1.3,swagY,b+.30)],.045,'gilt',8)
if PK=='opera':
    part('lower')
    for s in(-1,1):tree9(s*3.35,-6.55,0,H1-.04,1.85,.17,1.30);borne9(s*3.35,-6.55)
    part('upper')
    for s in(-1,1):tree9(s*3.35,-6.55,F2,H2-.02,1.35,.14,1.15,16)
    stage9();aft_stair()
if PK=='colonnade':aft_stair()
if PK=='stairs':
    for k in('upper','lower','deck','lceil','ceil'):   # the two long stairs at the bow
        for o in list(GRP.get(k,())):
            if o.type!='MESH':continue
            lo,hi=bb(o)
            if min(abs(lo[0]),abs(hi[0]))>4.75 and max(abs(lo[0]),abs(hi[0]))<6.75 and lo[0]*hi[0]>0 and lo[1]>-4.45 and hi[1]<2.2 and hi[2]<5.5 and mat0(o) not in('alu','pane') and not(lo[2]<.05 and hi[2]>3.2 and hi[0]-lo[0]<.5 and hi[1]-lo[1]<.5):drop9(o,k)
    part('upper')
    for s in(-1,1):
        balu([(s*4.55,-4.06,F2),(s*6.45,-4.06,F2)]);bx(s*4.5,s*6.5,F2-.30,F2,'upper2',.03,-4.05)
    for s in(-1,1):
        cx,cy,R=s*3.75,-6.35,1.25;part('upper');well9(cx,cy,R+.05,3.3,5.3,n=24);part('lower')
        def nc(cx=cx,cy=cy):L_(Tr(cx,cy,0),[(.34,0),(.34,.10),(.24,.16),(.17,.40),(.155,3.9)],'upper2',20);part('upper');tree9(cx,cy,3.9,H2-.02,1.75,.155,1.35,20,foot=False);part('lower')
        spiral9(cx,cy,R,180 if s>0 else 0,1.25,-s,F2,.155,col=nc)
part(None)
