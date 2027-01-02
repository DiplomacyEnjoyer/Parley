# Pictures for plan_lux.py: seven framed portraits cut from the characters' own pictures (/tmp/bld/port_0..6.png) and the live map woven as a tapestry (/tmp/bld/tapestry.png)
from PIL import Image,ImageFilter,ImageDraw;import numpy as np
from scipy import ndimage as nd
a=Image.open('/mnt/project-files/avatars/2-the-seven.jpg').convert('RGB');k=a.width/1500
B=[(118,185),(307,205),(496,190),(707,185),(900,210),(1098,190),(1323,215)]
for i,(x,y) in enumerate(B):
    w,h=230,290;c=a.crop((int((x-w/2)*k),int((y-h*.53)*k),int((x+w/2)*k),int((y+h*.47)*k))).resize((460,580),1);q=np.asarray(c).astype(float)
    Y,X=np.mgrid[0:580,0:460];r=np.hypot((X-230)/235,(Y-270)/300)[...,None];v=np.clip(1.15-r,0,1)**.9;o=(q*.92*np.array([1.,.94,.80]))*v+np.array([38,27,17.])*(1-v);Image.fromarray(o.clip(0,255).astype('uint8')).filter(ImageFilter.ModeFilter(3)).save('/tmp/bld/port_%d.png'%i)
# the tapestry: the live map with its printed names, a woven border of ginkgo leaves, threads over everything
M=Image.open('/tmp/bld/livemap.png').convert('RGB').resize((1900,1735),1);b=190;W,H=1900+2*b,1735+2*b;T=Image.new('RGB',(W,H),(18,30,62));d=ImageDraw.Draw(T);T.paste(M,(b,b));g=(196,146,62)
for o,w in((10,9),(28,3),(b-30,4),(b-16,12)):d.rectangle((o,o,W-o,H-o),outline=g,width=w)
def leaf(x,y,an,s,c):
    P=[(x,y)]+[(x+s*(1+.06*np.cos(9*t))*np.cos(an+t),y+s*(1+.06*np.cos(9*t))*np.sin(an+t)) for t in np.linspace(-.85,.85,25) if abs(t)>.05];d.polygon(P,fill=c);d.line([(x,y),(x-s*.7*np.cos(an),y-s*.7*np.sin(an))],fill=g,width=5)
e=b/2-2;n=22;n2=20
for j in range(n):
    x=b+(j+.5)*1900/n
    for y in(e,H-e):leaf(x,y+(18 if j%2 else -18)*0,(-1.0 if j%2 else 1.0)+(0 if y<H/2 else 3.14),46,[(206,160,80),(120,142,92),(176,88,52)][j%3])
for j in range(n2):
    y=b+(j+.5)*1735/n2
    for x in(e,W-e):leaf(x,y,(1.57+(.6 if j%2 else -.6))*(1 if x<W/2 else -1),46,[(206,160,80),(120,142,92),(176,88,52)][j%3])
for x in(e,W-e):
    for y in(e,H-e):d.ellipse((x-52,y-52,x+52,y+52),fill=(140,52,40),outline=g,width=8);[leaf(x,y,t,40,(206,160,80)) for t in np.arange(4)*np.pi/2+.78]
q=np.asarray(T).astype(float);Y,X=np.mgrid[0:H,0:W];rng=np.random.default_rng(2);th=.90+.07*np.sin(Y*np.pi/2.5)+.05*np.sin(X*np.pi/3+(Y//5%2)*np.pi);slub=nd.gaussian_filter(rng.normal(size=(H,W)),(.6,9))*.16;gray=q.mean(2,keepdims=True);q=(gray+(q-gray)*.92)*np.array([1.,.965,.88])*(th+slub)[...,None];Image.fromarray(q.clip(0,255).astype('uint8')).save('/tmp/bld/tapestry.png')
