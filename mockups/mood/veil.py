# The absent guest: one ruler is out of the game. His portrait is under black cloth, his place at the long table is cleared and his chair leans against it. Concept pictures only, on top of plan_lux.py.
#   VIEW=dine,veil SPP=12 SIZE=1000 python3 veil.py view  -> /tmp/bld/out/veil_<view>.png     (inputs as for plan_lux.py)
import os,sys
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../worlds/airship-source');sys.path.insert(0,A);os.environ.setdefault('PRE','veil');os.environ.setdefault('WALL','0');s=open(A+'/plan_lux.py').read()
def r(a,b):
    global s;assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
r("for i,y in enumerate(DY):\n    chairb(","for i,y in enumerate(DY):\n    if i==5:chairb(At(DX+.40,y,0,90)@Rx(float(os9.environ.get('TIP','-17'))),'gilt','wicker');continue\n    chairb(")
r("portrait(k,side,y,w=1.0,h=1.26,z=ZG+1.58)\n","""portrait(k,side,y,w=1.0,h=1.26,z=ZG+1.58)
mat('crepe',(.006,.006,.008),.62);V=[];nx,nz=60,26;z1=ZG+1.58+.63+.10;z0=ZG+1.58-.63-.17   # black cloth over the seventh
for j in range(nz+1):
    q=j/nz
    for i in range(nx+1):
        u=2*i/nx-1;f=min(1,q*2.2);V.append((GX1-.05-.13-f*(.030*sin(u*13+.4)+.016*sin(u*29+1))-.02*q,-16.7+u*(.64-.03*f+.015*sin(q*5+u*3)),z1-(z1-z0)*q-.03*f*cos(u*13+.4)*q))
V+=[(GX1-.04,V[i][1],z1+.01) for i in range(nx+1)];n_9=(nx+1)*(nz+1)
reg(new('veil',V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)]+[(i,i+1,n_9+i+1,n_9+i) for i in range(nx)]),'crepe')
""")
r("('turkey:sitBack',-11.38),('austria:sit',-13.61)","('austria:sit',-12.49)");r("('russia:stand',3.95,-13.6,3.96,(3.9,-12))","('russia:stand',4.35,-14.9,3.96,(5.6,-16.6))");r("('france:welcome',3.95,-12.4,3.96,(0,-13)),","")
r("ONE.update(flr=","ONE.update(veil=((-3.6,-12.6,5.66),(5.6,-13.9,5.15),56,.45),gap=((-2.35,-11.15,1.86),(-5.0,-11.5,1.02),76,.5),flr=")
__file__=A+'/plan_lux.py';exec(compile(s,'plan_lux','exec'))
