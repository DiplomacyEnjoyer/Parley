# Every area of the airship that is in the game today, with the real characters and the calmer war of the liner pictures. Concept pictures of what exists; the model is ship.py.
#   VIEW=table,back,lounge SPP=8 SIZE=960 python3 ship_today.py view -> /tmp/bld/out/now_<view>.png
import os
HERE=os.path.dirname(os.path.abspath(__file__));_A=HERE;os.environ.setdefault('PRE','now')
_S0=open(os.path.join(_A,'ship.py')).read();_L0=open(os.path.join(_A,'liner.py')).read();__file__=os.path.join(_A,'ship.py')
a=_S0.index("# ================================================================ the views");b=_S0[:a].rindex("\nwho(-2.75");b0=_S0[b:a]
CAM0=_S0[_S0.index("Z=1.66"):_S0.index("EYE=(0,0,1.6)")]
exec(compile(_S0[:b],'ship','exec'));HERE=_A
i=_L0.index("_c=json.load(open('/tmp/bld/cast.json'))");exec(compile("import json,math\n"+_L0[i:_L0.index("who('england:point'",i)],'cast','exec'))
exec(CAM0);KEEPC=dict(CAMS);KEEPB=BKT.copy();Bx,By=BKT.x,BKT.y;Cx,Cy=CAR.x,CAR.y
for q in (('germany:folded',-2.75,1.1,0,(0,.2)),('austria:point',2.85,.2,0,(0,0)),('england:stand',1.9,5.0,-.6,(9,12)),('russia:lapel',3.0,4.5,-.6,(1.5,5)),('turkey:lapel',-1.2,-2.9+5.3,0,(0,0)),
 ('france:welcome',Bx-D.y*.72,By+D.x*.72,-.55,(Bx,By)),('italy:welcome',Bx+D.y*.72+.1,By-D.x*.72,-.55,(Bx,By)),('italy:welcome',-3.9,-9.2,0,(0,-12)),('england:stand',Cx+2.8,Cy,0,(Cx,Cy)),('russia:stand',-.35,-15.6,ZG,(0,-7)),('germany:lapel',-1.0,-5.0,ZG,(0,0)),
 ('france:welcome',-.75,-12.7,TOP,(.15,-12.9)),('turkey:lapel',.15,-12.9,TOP,(-.75,-12.7)),('austria:relax',-2.2,-20.5,0,(-5,-19))):who(*q)
i=_L0.index("_air=open(os.path.join(HERE,'../hotel-source/airships.py'))");_x=_L0[i:_L0.index("CAMX=dict(",i)];exec(compile(_x,'landx','exec'))
Z=1.66;CAMS=KEEPC;ZG=3.1
CAMS.update(whole=((-95,62,-6),(0,-30,13),54,.0),wide=((-104,68,-6),(0,-43,13),58,.0),near=((-31,25,6.5),(0,-10,6.5),60,.05),stair=((2.6,2.6,1.9),(-5.6,-3.2,1.9),84,.2),ball=((1.4,-4.55,ZG+Z),(-5.0,-5.6,ZG+.9),90,.5),deck=((-2.6,-17.7,Z),(1.8,-21.4,.9),88,.15),carpeek=((Cx+3.4,Cy+.5,Z),(Cx,Cy-.1,1.3),66,.3))
BULL=[]
def showextra(v):pass
i=_L0.index("S.render.engine='CYCLES';S.cycles.max_bounces=6",_L0.index("TRIANGLES"));exec(compile("import time\n"+_L0[i:],'render','exec'))
