# 2: a round, warm hollow with terraces of honey-coloured flowstone stepping up round a milky hot pool, steam and candles
air=ell((0,0,.9),(5.9,5.7,3.9));air=smn(air,ell((0,0,3.6),(2.2,2.2,1.6)),.9);air=smn(air,ell((-3.9,4.1,1.7),(1.7,2.6,1.7)),.4)
air=air+.22*noise(1.6,1.6,1.8,21)+.13*noise(.42,.42,2.6,22)+.04*noise(.2,.2,.9,23)
ang=np.arctan2(px,py);rr=np.hypot(px,py*1.05)+.30*n2(1.5,4)+.13*n2(.55,5)-.10*np.abs(np.sin(ang*9+n2(1.,6)*2))
gap=np.clip(1-np.hypot((px+2.3)/1.1,(py-2.6)/1.1),0,1)  # the terraces dip where you come in
lv=[(2.15,.52),(3.15,.40),(4.15,.42)]
F_=np.full(rr.shape,-.9,np.float32)+.55*step(rr,1.75,.12)
for r_,h_ in lv:F_=F_+h_*step(rr,r_+gap*1.4,.13)+.05*np.exp(-((rr-r_-gap*1.4-.10)/.07)**2)
rock=smn(-air,(Z-F_[:,:,None])*.75+.02*noise(.3,.3,.25,29),.16)
for i in range(26):
    a=rng.uniform(0,6.28);r=rng.uniform(1.2,4.3);rock=spike(rock,r*math.sin(a),r*math.cos(a),4.35-.42*r+rng.uniform(-.25,.5),rng.uniform(.6,1.2),rng.uniform(.08,.17),k=.25)
for a,r in((.55,4.15),(1.35,4.2),(-1.2,4.1),(2.4,4.0)):rock=smn(rock,(np.sqrt((X-r*math.sin(a))**2+(Y-r*math.cos(a))**2)-.27*(1+.8*np.abs((Z-1.9)/1.6)**2)-.03*np.sin(Z*11)).astype(np.float32)*.8,.35)
SIGN=.10 if 0 else .02;SG=(1.45,3.75,2.0);rock=niche(rock,SG,-.42,-1,1.5)
#--SCENE--
cave.data.materials.append(rockmat((.13,.065,.035),(.36,.225,.13),(.68,.54,.38),wet=.38,bump=.5,streak=.8))
def milk(t,o):
    P=N(t,'ShaderNodeNewGeometry').outputs['Position'];b=N(t,'ShaderNodeBump',{'Height':N(t,'ShaderNodeTexNoise',{'Vector':P,'Scale':2.4,'Detail':3}).outputs[0],'Strength':.16,'Distance':.06});t.links.new(N(t,'ShaderNodeBsdfPrincipled',{'Base Color':(.10,.42,.48,1),'Roughness':.06,'Normal':b.outputs[0],'Emission Color':(.10,.52,.60,1),'Emission Strength':.15}).outputs[0],o.inputs[0])
plane(-.10,mat('milk',milk))
fall(-3.35,3.75,math.pi+.72,4.2,4.4,-.9,col=(.70,.80,.95),em=1.0);area((-3.0,3.3,1.7),(0,0,.5),1.8,(.62,.74,1),55)
wax=plain((.86,.76,.58),.5,sss=.4);fl=plain((1,.5,.1),.5,em=((1,.50,.13),38.));nc=0
def candle(x,y,z,h,r):
    q=10;v=[(x+r*math.sin(i/q*6.283),y+r*math.cos(i/q*6.283),z+k) for k in(-.03,h) for i in range(q)]+[(x,y,z+h-.008)];obj(v,[(i,(i+1)%q,(i+1)%q+q,i+q) for i in range(q)]+[(i+q,(i+1)%q+q,2*q) for i in range(q)],wax,True)
    v=[(x,y,z+h+.005)]+[(x+.011*math.sin(i),y+.011*math.cos(i),z+h+.026) for i in(0,1.57,3.14,4.71)]+[(x,y,z+h+.072)];obj(v,[f for i in range(4) for f in((0,1+i,1+(i+1)%4),(5,1+(i+1)%4,1+i))],fl,True)
MANS=[('suit',40,1.9),('bench',74,1.9),('bench',-62,1.9),('suit',150,1.9)]
for i in range(120):
    a=rng.uniform(0,6.28);r=rng.uniform(2.3,4.6);x,y=r*math.sin(a),r*math.cos(a)
    if any(abs((math.degrees(a)-m[1]+180)%360-180)<15 and r<3.3 for m in MANS) or math.hypot(x+2.6,y-2.9)<1.5:continue
    if math.hypot(x-.5,y+2.6)<1.3 or math.hypot(x+1.4,y+2.6)<1.2:continue
    for j in range(rng.integers(1,6)):
        u,v=x+rng.normal(0,.12),y+rng.normal(0,.12);z=down(u,v,1.9);h=bvh.ray_cast(Vector((u,v,1.9)),Vector((0,0,-1)))
        if h[1] is None or abs(h[1].z)<.86 or z<.1:continue
        hh=rng.uniform(.05,.24);candle(u,v,z,hh,rng.uniform(.02,.038));nc+=1
        if j==0:point((u,v,z+hh+.10),(1,.56,.24),6.5,.03)
print('candles',nc);area((0,0,4.3),(0,0,0),1.2,(1,.62,.30),8)
mist(.020,(1,.93,.84))
if VIEW=='a':camera((-1.5,-2.75,1.62),(.35,1.9,1.12),84);EXPO=-.25
else:camera((-.9,-1.55,.75),(1.5,2.2,1.25),68);EXPO=-.25
for k,d,r in MANS[:3]:sitter(k,0,0,d,CAM,r)
man('bath',(-.35,.75,-.24),math.pi-.2,CAM);man('stand',(3.0,.0,down(3.0,.0,1.9)),1.75,CAM) if False else None
sign(SG,(-.42,-1,0),1.5)
