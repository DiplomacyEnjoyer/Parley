# Bar, bath, pigeon post and terrace (light_rooms/, made by light_rooms.py) in their places aboard. Run by lux_build.py.
exec(open(os.path.join(HERE,'light_rooms_load.py')).read())
SPOTS={}
def put_room(name,M,g,door=None,**k):
    R=light_room(name,M,**k);SPOTS[name]=dict(M=[list(r) for r in M],**R['spots'])
    for n,L in R['groups'].items():
        if door and n in('door','bolt','shutter'):continue
        GRP.setdefault(g,[]).extend(L)
    if door:MOVE[door]=(R['hinge']['door'],[o for n in('door','bolt','shutter') for o in R['groups'].get(n,[])])
    for l in R['spots'].get('lamps',[]):light(M@Vector(l['at']),l['e'],l['c'],l['r'])
    return R
put_room('bath',Tr(-1.2,-21.8,0)@Rz(90),'bath','dbath');put_room('bar',Tr(1.2,-21.8,0)@Rz(-90),'bar','dbar',skip=('bartender',))
# the bar finished: silk in gilt frames over the wainscot, and a tall mahogany back-bar with mirror and bottles on the wall towards the stern
for o in [o for o in GRP['bar'] if mat0(o)=='mirr' and bb(o)[0][1]<-18.9 and bb(o)[1][0]<1.5 or o['g']=='fit' and bb(o)[1][1]>-18.75 and bb(o)[0][2]>1.3 and mat0(o) in('enam','ink')]:GRP['bar'].remove(o);OBJ.remove(o) if o in OBJ else 0;bpy.data.objects.remove(o)
_k=len(OBJ);_Z0,_Z1=1.16,2.54
quad([(1.262,-20.55,1.25),(1.262,-19.05,1.25),(1.262,-19.05,2.45),(1.262,-20.55,2.45)],'silk_',[(0,.48),(.58,.48),(.58,.94),(0,.94)])
for yw,sg,P9 in((-18.50,-1,((1.34,2.62),(2.72,4.00))),(-25.10,1,((1.34,1.86),(4.02,4.60)))):
    for xa,xb in P9:
        M9=Tr(xa,yw+sg*.012,0) if sg<0 else Tr(xb,yw+sg*.012,0)@Rz(180);w9=xb-xa;quad([M9@Vector(p) for p in((0,0,_Z0),(w9,0,_Z0),(w9,0,_Z1),(0,0,_Z1))],'silk_',[(0,_Z0/2.6),(w9/2.6,_Z0/2.6),(w9/2.6,_Z1/2.6),(0,_Z1/2.6)]);frame_(M9,0,w9,_Z0,_Z1,-.014,.020)
    for xs in((1.34+4.00)/2,) if sg<0 else():sconce((xs,yw-.02,1.86),(0,-1,0),9)
M9=Tr(2.94,-25.10,0)@Rz(180)   # x from -1 to 1 along the wall, the room towards -y
B_(M9,-1.0,1.0,-.34,0,.0,1.02,'mahog',bev=0);B_(M9,-1.05,1.05,-.38,0,1.02,1.07,'mahog2',bev=.01);[B_(M9,x-.45,x+.45,-.355,-.34,.16,.88,'mahog2',bev=.012) for x in(-.5,.5)]
quad([M9@Vector(p) for p in((-.90,-.012,1.07),(.90,-.012,1.07),(.90,-.012,2.50),(-.90,-.012,2.50))],'mirr',[(0,0),(1,0),(1,1),(0,1)])
for x in(-.95,-.32,.32,.95):L_(M9@Tr(x,-.10,1.07),[(.045,0),(.045,.05),(.028,.09),(.025,1.30),(.05,1.40),(.05,1.43)],'gilt',10)
for z in(1.50,1.92):B_(M9,-.95,.95,-.20,-.015,z,z+.022,'mahog2',bev=0);tube([M9@Vector((-.95,-.205,z+.07)),M9@Vector((.95,-.205,z+.07))],.007,'gilt',4)
B_(M9,-1.05,1.05,-.22,0,2.50,2.60,'mahog2',bev=.012);B_(M9,-1.00,1.00,-.235,-.22,2.53,2.57,'gilt',bev=0)
_r=np.random.default_rng(5)
for z in(1.072,1.522,1.942):
    for x in np.arange(-.86,.87,.105):
        if min(abs(x-c) for c in(-.95,-.32,.32,.95))<.06 or _r.random()<.10:continue
        h9,r9=_r.uniform(.24,.34),_r.uniform(.030,.040);L_(M9@Tr(x+_r.uniform(-.01,.01),-.11,z),[(0,0),(r9,0),(r9,h9*.58),(.012,h9*.74),(.012,h9),(0,h9)],('g_green','g_amber','g_red','g_blue','g_amber','g_green')[int(_r.integers(6))],7)
light((2.94,-24.55,2.35),16,(1,.80,.52),.25);light((3.0,-21.8,2.55),30,(1,.82,.58),.5)
GRP['bar'].extend(OBJ[_k:])
put_room('pigeon',Tr(3.45,-25.24,0)@Rz(180),'pigeon',only=('loft',))
_t=rad(38);_n=Vector((cos(_t)/5.6,-sin(_t)/4.6,0)).normalized();_p=Vector((5.6*cos(_t),-26.4-4.6*sin(_t),0))-_n*.42
put_room('pigeon',Matrix.Translation(_p)@Rz(math.degrees(math.atan2(-_n.x,_n.y)))@Tr(-2.5,-4.2,0),'pigeon',only=('shelf',))
put_room('terrace',Tr(0,-17.6,TD),'terrace')
json.dump(SPOTS,open(os.environ.get('OUT9','/tmp/bld/out/')+'liner_spots.json','w'))
for o in [o for L in(GRP['bath'],GRP['bar'],GRP['pigeon'],GRP['terrace']) for o in L]:
    lo,hi=bb(o)
bpy.context.view_layer.update()
for k in('bath','bar','pigeon','terrace'):
    B9=[bb(o) for o in GRP[k]];print('ROOM',k,[round(min(b[0][i] for b in B9),2) for i in range(3)],[round(max(b[1][i] for b in B9),2) for i in range(3)])
