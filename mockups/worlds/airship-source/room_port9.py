# The place to port behind the saloon: the old bath goes; the court and the shower room are closed rooms that the page sets down there (night_rooms.js). Here stay only the opening for their door
# and, outside, a closed wall with blind round windows, as on the upper floor. Run by lux_big.py; real metres.
for o in list(GRP['bath'])+(list(MOVE.pop('dbath')[1]) if 'dbath' in MOVE else []):
    for L in(*GRP.values(),OBJ):
        while o in L:L.remove(o)
    bpy.data.objects.remove(o)
GRP['bath']=[]
part('lower');XI=-1.14*BX;Y0=one9((-3,-21.18,0))[1];Y1=one9((-3,-22.42,0))[1];YM=one9((-1.5,-21.8,0))[1];YA=one9((-3,-18.44,0))[1];YB=one9((-3,-25.16,0))[1]
def blk(x0,x1,y0,y1,z0,z1,m):
    V=[(x,y,z) for y in(min(y0,y1),max(y0,y1)) for z in(z0,z1) for x in(min(x0,x1),max(x0,x1))];return reg(new('r9',V,[(0,1,3,2),(5,4,6,7),(1,5,7,3),(4,0,2,6),(2,3,7,6),(4,5,1,0)]),m,smooth=False)
for y0,y1 in((Y0+.02,YM+.63),(YM-.63,Y1-.02)):blk(XI-.07,XI+.045,y0,y1,0,3.52,'mahog')
blk(XI-.07,XI+.045,Y0+.02,Y1-.02,2.18,3.52,'mahog');tube([(XI+.05,Y0,2.2),(XI+.05,Y1,2.2)],.014,'gilt',5)
XO=-7.30
blk(XO-.06,XO,YA-.02,YB+.02,-.14,3.52,'upper2')
for z0,z1,m in((-.16,.16,'mahog'),(.95,1.05,'mahog'),(3.30,3.52,'mahog')):blk(XO-.10,XO-.05,YA,YB,z0,z1,m)
n_=6
for i in range(n_):
    y=YA+(YB-YA)*(i+.5)/n_;w=(YA-YB)/n_/2-.10
    for z0,z1 in((.28,.84),(1.17,3.18)):
        p=[(XO-.075,y-w,z0),(XO-.075,y+w,z0),(XO-.075,y+w,z1),(XO-.075,y-w,z1)];[tube([p[k],p[(k+1)%4]],.013,'gilt',4) for k in range(4)]
    tube([(XO-.085,y+.34*cos(t),2.2+.42*sin(t)) for t in np.linspace(0,2*pi,21)],.035,'gilt',5);reg(new('r9o',[(XO-.07,y+.33*cos(t),2.2+.41*sin(t)) for t in np.linspace(0,2*pi,20,endpoint=False)],[tuple(range(20))]),'mahog',smooth=False)
for y in(YA,YB):blk(XO-.08,-5.5,y-.03,y+.03,-.14,3.52,'upper2')
part(None)
# Upstairs the shower room opens onto the landing: a door opening of 1.1 x 2.1 m in the rear wall, beside the lift. Its panels are cut there; the room brings door and frame itself.
part('upper');XL,XR,ZT=.05,1.15,3.95+2.10;YF=one9((0,-21.57,5))[1]+.05;YR=-25.60
def clamp9(o,f):
    c=o.copy();c.data=o.data.copy();bpy.context.scene.collection.objects.link(c);M9=o.matrix_world.copy();I=M9.inverted()
    for v in c.data.vertices:v.co=I@Vector(f(*(M9@v.co)))
    GRP['upper'].append(c);OBJ.append(c) if o in OBJ else 0
n9['door up']=0
for o in list(GRP['upper']):
    if o.type!='MESH' or not len(o.data.vertices):continue
    lo,hi=bb(o)
    if hi[0]<XL+.02 or lo[0]>XR-.02 or hi[1]>YF+.05 or lo[1]<-25.75 or lo[2]>ZT or hi[2]<3.99 or hi[2]>7.2:continue
    if hi[0]-XR>.12:clamp9(o,lambda x,y,z:(max(x,XR),y,z))
    if XL-lo[0]>.2:clamp9(o,lambda x,y,z:(min(x,XL),y,z))
    if len(o.data.vertices)==8 and hi[0]-lo[0]>2 and hi[2]>ZT+.2:clamp9(o,lambda x,y,z:(min(max(x,XL),XR),y,max(z,ZT)))   # above the door
    for L in(*GRP.values(),OBJ):
        while o in L:L.remove(o)
    bpy.data.objects.remove(o);n9['door up']+=1
for x0,x1 in((XL-.14,XL),(XR,XR+.14)):blk(x0,x1,YF,YR,3.95,ZT+.14,'mahog')
blk(XL,XR,YF,YR,ZT,ZT+.14,'mahog');y=YF+.012;tube([(XL-.02,y,3.96),(XL-.02,y,ZT+.02),(XR+.02,y,ZT+.02),(XR+.02,y,3.96)],.014,'gilt',5)
blk(XL,XR,YF-.03,YR,3.94,3.955,'mahog2')   # its sill
print('DOOR UP',n9['door up'],flush=True);part(None)
