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
