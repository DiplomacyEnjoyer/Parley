# 3: a tall nave of rock with natural arches, crystals that glow softly, and black water as still as glass
air=ell((0,1.2,1.6),(3.7,8.2,5.4));air=smn(air,ell((2.2,-1.5,1.),(3.0,3.6,3.0)),.8);air=smn(air,ell((0,8.4,1.6),(1.7,3.0,3.2)),.4)
air=air+.34*noise(1.7,1.7,2.4,31)+.13*noise(.5,.5,2.2,32)+.045*noise(.2,.2,.6,33)
E_=(-air[:,:,int((1.0-box[2][0])/H)])+.30*n2(1.,8)
F_=-.7+(.78+.10*n2(.7,9))*step(-E_,-1.55,.16)+.47*step(-E_,-1.05,.14)+.5*step(-E_,-.45,.16)
rock=smn(-air,(Z-F_[:,:,None])*.8,.12)
for y,rx,rz,th in((1.7,3.0,4.0,.36),(5.0,2.3,4.3,.42)):  # arches you look through
    q=np.sqrt((X/rx)**2+((Z+.2)/rz)**2);d=np.sqrt(((q-1)*min(rx,rz)*.95)**2+(Y-y-.35*np.sin(X*1.1+y)-.2*np.sin(Z))**2)-th*(1+.35*noise(.8,.8,.9,int(y*10)));rock=smn(rock,d.astype(np.float32),.30)
for x,y,tip,l,r in[(-1.2,3.2,4.0,2.2,.28),(1.3,3.6,4.6,1.8,.24),(.4,6.6,4.2,1.8,.26),(-2.2,.2,3.4,2,.3),(2.0,.1,3.9,2.,.3),(-.6,.9,5.0,1.4,.22)]:rock=spike(rock,x,y,tip,l,r)
for x,y,r,z0 in((-.75,3.6,.62,.13),(.35,2.5,.55,.10),(-.35,1.35,.6,.12),(.55,.25,.58,.10),(.1,-.95,.6,.13),(-.35,4.9,.6,.12)):rock=smn(rock,np.maximum(np.sqrt((X-x)**2+((Y-y)*1.15)**2)-r-.35*np.clip(z0-Z,0,1.2)*.4-.05*np.sin(np.arctan2(X-x,Y-y)*5+x*9),Z-z0).astype(np.float32),.07)
SG=(2.75,3.35,2.05);rock=niche(rock,SG,-1,-.62,1.45)
#--SCENE--
cave.data.materials.append(rockmat((.010,.010,.017),(.035,.032,.048),(.105,.090,.115),wet=.26,bump=.55))
def mir(t,o):
    P=N(t,'ShaderNodeNewGeometry').outputs['Position'];b=N(t,'ShaderNodeBump',{'Height':N(t,'ShaderNodeTexNoise',{'Vector':P,'Scale':1.1}).outputs[0],'Strength':.02,'Distance':.03});g=N(t,'ShaderNodeBsdfGlossy',{'Color':(.86,.88,.95,1),'Roughness':.0,'Normal':b.outputs[0]});d=N(t,'ShaderNodeBsdfDiffuse',{'Color':(.001,.002,.004,1)});t.links.new(N(t,'ShaderNodeMixShader',{0:N(t,'ShaderNodeMapRange',{0:N(t,'ShaderNodeFresnel',{'IOR':1.6}).outputs[0],1:0.,2:.6,3:.22,4:1.}).outputs[0],1:d.outputs[0],2:g.outputs[0]}).outputs[0],o.inputs[0])
plane(0,mat('mir',mir))
def crys(col,e):
    def f(t,o):
        g=N(t,'ShaderNodeNewGeometry');fr=N(t,'ShaderNodeLayerWeight',{'Blend':.35}).outputs[1];z=N(t,'ShaderNodeSeparateXYZ',{0:N(t,'ShaderNodeTexCoord').outputs['Object']}).outputs[2];k=N(t,'ShaderNodeMapRange',{0:z,1:0.,2:1.,3:1.25,4:.28}).outputs[0]
        k=N(t,'ShaderNodeMath',{0:k,1:N(t,'ShaderNodeMapRange',{0:N(t,'ShaderNodeTexNoise',{'Vector':g.outputs['Position'],'Scale':7.,'Detail':4}).outputs[0],1:.3,2:.7,3:.45,4:1.4}).outputs[0]},operation='MULTIPLY').outputs[0];k=N(t,'ShaderNodeMath',{0:k,1:e},operation='MULTIPLY').outputs[0]
        t.links.new(N(t,'ShaderNodeBsdfPrincipled',{'Base Color':(*[c*.5 for c in col],1),'Roughness':.07,'Coat Weight':.8,'Emission Color':(*col,1),'Emission Strength':k}).outputs[0],o.inputs[0])
    return mat('c',f)
VI,TE,RO=crys((.30,.09,1.),1.15),crys((.02,.45,.85),1.0),crys((1.,.14,.40),.95)
def cluster(x,y,z,nrm,s,m,n=16):
    up=Vector(nrm).normalized();q0=up.to_track_quat('Z','Y')
    for i in range(n):
        t=rng.uniform(0,.95)*(0 if i==0 else 1);a=rng.uniform(0,6.28);d=(q0@Vector((math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t))));s_=s*1.55;L=s_*(1.1 if i==0 else rng.uniform(.35,.85));r=L*rng.uniform(.075,.125);v=[(r*math.cos(j*1.0472)*k,r*math.sin(j*1.0472)*k,h) for h,k in((-.12,.9),(L*.80,1.)) for j in range(6)]+[(r*.2,0,L)]
        o=obj([(p[0],p[1],p[2]/1.) for p in v],[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)]+[(j+6,(j+1)%6+6,12) for j in range(6)],m);o.location=(x+rng.normal(0,.05)*s,y+rng.normal(0,.05)*s,z);o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    c={id(VI):(.42,.2,1),id(TE):(.1,.65,1),id(RO):(1,.3,.55)}[id(m)];point(Vector((x,y,z))+up*s*.6,c,190*s*s+25,.3)
def grow(fr,to,s,m,n=16):
    h,k=hit(fr,to)
    if h:cluster(*(h-k*.05),(k+Vector((0,0,.55))),s,m,n)
grow((0,2.4,1.2),(-4,2.8,.5),.95,VI);grow((0,3.6,1),(4,4.2,.6),1.1,TE,13);grow((0,5.6,1),(-4,6.2,.5),1.1,TE);grow((0,1,1.4),(4,1.2,2.2),.6,VI);grow((0,.5,3),(-3,1.2,4.8),.7,RO,8);grow((0,3.4,3.2),(3,3.2,5),.8,VI,9);grow((0,6,2),(4,6.6,2.6),.8,VI);grow((0,4,3),(-4,4.4,3.8),.7,VI);grow((1,-1.5,1),(5,-.4,.5),.7,RO);grow((0,0,1),(-4,-.6,.4),.65,TE)
for fr,to,s,m in(((0,1.2,2),(-4,.9,2.6),.7,VI),((0,2.2,1),(4,2.6,.35),.8,RO),((0,4.6,2.4),(4,5.2,3.3),.75,TE),((0,2.6,3),(-4,2.9,3.6),.8,TE),((0,5,1),(-4,4.9,.4),.9,RO),((0,-.3,2),(4,.1,1.5),.55,VI),((.3,3.0,1.4),(4,3.75,.9),.6,TE),((0,7,1),(3,7.5,.4),.9,VI),((0,.2,3),(1.5,.8,5.5),.7,TE),((0,3,3),(-1.5,3.4,6),.8,RO)):grow(fr,to,s,m)
for x,y in((-1.5,1.9),(1.55,2.8),(1.5,.9),(-1.35,4.3)):cluster(x,y,-.15,(rng.normal(0,.2),rng.normal(0,.2),1),.42,VI if x<0 else TE,7)
fall(0,9.0,math.pi,4.4,6.4,-.5,col=(.62,.80,1.),em=.55);area((0,8.5,2.6),(0,2,1),2.4,(.55,.72,1),150)
mist(.012,(.85,.88,1))
if VIEW=='a':camera((.15,-2.6,1.62),(0,4.5,1.75),82);EXPO=1.25
else:camera((-1.35,.75,1.35),(2.0,3.0,1.25),72);EXPO=1.25
def wallman(k,y,side,z=1.0):  # on the ledge along the wall
    x=0
    prev=[]
    while x<5:
        q=down(side*x,y,2.0);prev.append(q)
        if len(prev)>6 and q-prev[-7]>.30 and prev[-7]>-.45:break
        x+=.04
    q=down(side*(x+.12),y,2.);print('ledge',k,y,side,round(x,2),round(q,2));man(k,(side*(x+.10),y,q-.475),side*math.pi/2,CAM)
wallman('suit',2.7,1);wallman('bench',3.9,1);wallman('bench',2.2,-1);
man('stand',(-.35,4.9,.12),math.pi,CAM);man('bath',(1.05,1.75,-.12),math.pi*.75,CAM)
sign(SG,(-1,-.62,0),1.45)
