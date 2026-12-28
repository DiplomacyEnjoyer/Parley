import numpy as np
from PIL import Image
from scipy import ndimage as nd
D='/mnt/project-files/grotto-looks/';nm={'1':'lit-from-below','2':'steam-and-candles','3':'crystals-and-black-water'};r=np.random.default_rng(5)
def fog(h,w,sx,sy):
    out=0
    for k,a in((1,1),(2,.5),(4,.25)):
        g=r.uniform(-1,1,(int(h/sy*k)+4,int(w/sx*k)+4));y,x=np.mgrid[:h,:w];out=out+a*nd.map_coordinates(g,[y/sy*k+1,x/sx*k+1],order=3)
    return out
sheet=Image.new('RGB',(1600,1500))
for i in '123':
    for j,v in enumerate('ab'):
        a=np.asarray(Image.open(f'o{i}{v}.png').convert('RGB')).astype(np.float32)/255;h,w,_=a.shape
        if i=='2':
            y=np.linspace(0,1,h)[:,None];f=np.clip(.28+fog(h,w,330,230)*.75,0,1)*np.exp(-((y-.66)/.20)**2)*.42;glow=nd.gaussian_filter(a,(60,60,0));a=a*(1-f[...,None])+f[...,None]*np.clip(glow*.9+np.array([.24,.21,.17]),0,1)
        b=np.clip(a-.72,0,1);a=np.clip(a+.9*nd.gaussian_filter(b,(14,14,0)),0,1) # a little bloom round the lights
        im=Image.fromarray((a*255).astype('u1'));n={'1':'1','2':'2','3':'3'}[i];im.save(f'{D}{n}-{nm[i]}-{v}.jpg',quality=92);sheet.paste(im.resize((800,500)),(j*800,'123'.index(i)*500))
sheet.save('con.jpg')
