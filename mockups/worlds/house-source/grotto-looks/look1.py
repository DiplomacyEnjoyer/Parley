# 1: long low cave, dark blue-green stone, the light comes up out of the water and out of cracks in the floor
air=ell((-1.2,0,1.0),(5.2,4.0,2.9));air=smn(air,ell((3.0,1.2,1.0),(3.6,3.2,2.5)),.8);air=smn(air,ell((-3.6,3.6,1.0),(1.5,2.6,1.9)),.4)
air=air+.32*noise(1.5,1.5,1.2,11)+.12*noise(.5,.5,1.6,12)+.05*noise(.22,.22,.5,13)
wall=-air[:,:,int((1.0-box[2][0])/H)]
pool=np.hypot((px+.4)/3.0,(py+.2)/1.75)-1+.16*n2(1.3,3);pool=np.minimum(pool,np.hypot((px-2.9)/1.7,(py-.9)/1.35)-1+.12*n2(1.,5))
E_=wall+.28*n2(.9,8)
F_=.16-1.5*step(-pool,.10,.16)+(.47*step(-E_,-1.25,.13)+.42*step(-E_,-.62,.16)+.35*step(-E_,-.28,.16))*step(pool,.22,.10)+.03*n2(.5,9)
rock=smn(-air,(Z-F_[:,:,None])*.8,.10)
for x,y,tip,l,r in[(-3.1,1.9,1.9,1.6,.34),(-2.5,2.4,2.4,1.2,.26),(-1.0,2.7,2.1,1.5,.36),(.2,2.9,2.6,1.1,.24),(-.4,.6,2.75,1.2,.30),(1.2,1.0,2.5,1.2,.26),(1.7,2.9,1.7,1.7,.36),(2.7,3.2,2.2,1.2,.26),(-2.0,-.6,2.9,1,.25),(3.7,.6,2.35,1.2,.30),(-4.2,.6,2.1,1.3,.28),(.6,-1.6,2.8,1.1,.26),(4.3,2.4,1.9,1.3,.3)]:rock=spike(rock,x,y,tip,l,r)
for x,y,r in[(.75,3.05,.26),(-4.55,2.0,.30)]:rock=smn(rock,(np.sqrt((X-x)**2+(Y-y)**2)-r*(1+.9*np.abs((Z-1.3)/1.5)**2.2)).astype(np.float32)*.8,.3)
SG=(-1.2,3.55,1.92);rock=niche(rock,SG,-.12,-1,1.55)
#--SCENE--
def glow(t,P,s,g):
    v=N(t,'ShaderNodeTexVoronoi',{'Vector':N(t,'ShaderNodeVectorMath',{0:P,1:N(t,'ShaderNodeVectorMath',{0:N(t,'ShaderNodeTexNoise',{'Vector':P,'Scale':1.7,'Detail':4}).outputs[1],3:.55},operation='SCALE').outputs[0]},operation='ADD').outputs[0],'Scale':1.05},feature='DISTANCE_TO_EDGE').outputs[0]
    line=N(t,'ShaderNodeMapRange',{0:v,1:.006,2:.020,3:1.,4:0.}).outputs[0];z=N(t,'ShaderNodeSeparateXYZ',{0:P}).outputs[2];low=N(t,'ShaderNodeMapRange',{0:z,1:.30,2:.75,3:1.,4:0.}).outputs[0];br=N(t,'ShaderNodeMapRange',{0:N(t,'ShaderNodeTexNoise',{'Vector':P,'Scale':.8}).outputs[0],1:.40,2:.56,3:0.,4:1.}).outputs[0]
    k=N(t,'ShaderNodeMath',{0:N(t,'ShaderNodeMath',{0:line,1:low},operation='MULTIPLY').outputs[0],1:br},operation='MULTIPLY').outputs[0];return N(t,'ShaderNodeMixShader',{0:k,1:s,2:N(t,'ShaderNodeEmission',{'Color':(1,.20,.018,1),'Strength':8.}).outputs[0]}).outputs[0]
cave.data.materials.append(rockmat((.012,.022,.030),(.035,.055,.062),(.095,.105,.095),wet=.30,bump=.6,extra=glow))
def pool_(t,o):
    P=N(t,'ShaderNodeNewGeometry').outputs['Position'];a=N(t,'ShaderNodeTexVoronoi',{'Vector':N(t,'ShaderNodeVectorMath',{0:P,1:N(t,'ShaderNodeVectorMath',{0:N(t,'ShaderNodeTexNoise',{'Vector':P,'Scale':1.6}).outputs[1],3:.9},operation='SCALE').outputs[0]},operation='ADD').outputs[0],'Scale':1.5,'Smoothness':1.},feature='SMOOTH_F1').outputs[0]
    r=N(t,'ShaderNodeValToRGB',{'Fac':a});e=r.color_ramp.elements;e[0].position=.15;e[0].color=(.0,.05,.09,1);e[1].position=.75;e[1].color=(.03,.66,.56,1);m=e.new(.48);m.color=(.0,.17,.21,1)
    em=N(t,'ShaderNodeEmission',{'Color':r.outputs[0],'Strength':1.0});b=N(t,'ShaderNodeBump',{'Height':N(t,'ShaderNodeTexNoise',{'Vector':P,'Scale':3.}).outputs[0],'Strength':.12,'Distance':.05});g=N(t,'ShaderNodeBsdfGlossy',{'Roughness':.03,'Normal':b.outputs[0]});t.links.new(N(t,'ShaderNodeMixShader',{0:N(t,'ShaderNodeFresnel',{'IOR':1.33}).outputs[0],1:em.outputs[0],2:g.outputs[0]}).outputs[0],o.inputs[0])
plane(.04,mat('w',pool_))
for x,y,w,s in((-1.6,-.2,170,1.6),(.8,-.2,120,1.4),(2.9,.9,130,1.3)):area((x,y,.07),(x,y,3),s,(.10,.85,.78),w)
fall(-3.7,5.3,math.pi,3.6,3.6,-.6,em=.9);area((-3.7,5.0,1.4),(-2.6,1,.8),1.8,(.55,.75,1),70)
for x,y in((-4.4,-.9),(4.9,1.9),(1.6,3.4),(-2.2,2.6)):point((x,y,down(x,y)+.12),(1,.42,.12),9,.1)
if VIEW=='a':camera((-3.9,-1.9,1.55),(1.6,1.6,1.15),88);EXPO=.25
else:camera((-.9,-2.0,1.25),(.8,3.0,1.2),70);EXPO=.25
sitter('suit',-.4,.0,-18,CAM,1.6);sitter('bench',.6,.4,17,CAM,1.2);sitter('bench',2.9,.9,74,CAM,1.2)
man('bath',(1.0,-.15,-.10),2.6,CAM);man('stand',(-2.7,2.05,down(-2.7,2.05,1.5)),math.pi+.3,CAM)
sign(SG,(-.12,-1,0),1.55)
