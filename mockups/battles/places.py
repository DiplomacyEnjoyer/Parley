# Where there is water and where there is land, for the battles: battle_places.json, from the airship's own picture of the provinces.   python places.py   (numpy, scipy, pillow)
# wet: one bit for each fifth of a degree, 1 = open water (a cell whose neighbors are water too); dry: the same for land; seas: the middle of each
import base64,json,os,numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion as inner
here=os.path.dirname(os.path.abspath(__file__));w=here+'/../worlds/';prov=json.load(open(w+'calm_gentle.json'))['prov'];x0,x1,y0,y1=json.load(open(w+'airship_europe.json'))['cells'];c=np.array(Image.open(w+'airship_cells_europe.png'));H,W=c.shape
sea=np.isin(c,[i+1 for i,p in enumerate(prov) if p.get('sea')]);b64=lambda m:base64.b64encode(np.packbits(m).tobytes()).decode()
# the middle of each sea, chosen by eye on a map; if the picture has a shore there, the nearest open water
AT=dict(bla=[34.2,43.4],adr=[15.9,42.7],aeg=[25.3,38.4],ion=[18.6,37.0],tys=[12.2,40.0],eas=[30.5,33.8],wes=[4.0,39.0],lyo=[5.2,42.0],eng=[-3.6,49.8],nth=[3.2,55.6],bal=[18.8,56.2],ska=[10.3,58.1],hel=[7.0,54.8],nwg=[2,65],bot=[19.6,61.8],iri=[-7.9,51.5],mao=[-11,44],nao=[-13,57],bar=[36,70.4])
c[int((y1-31.2)/(y1-y0)*H):]=0;sea&=np.arange(H)[:,None]<int((y1-31.2)/(y1-y0)*H) # south of this the picture has sea where Africa is
ok=inner(sea,border_value=1);ys,xs=np.nonzero(ok);X,Y=x0+(xs+.5)/W*(x1-x0),y1-(ys+.5)/H*(y1-y0);seas={}
for k,(x,y) in AT.items(): n=np.argmin(((X-x)*.7)**2+(Y-y)**2);seas[k]=[round(float(X[n]),2),round(float(Y[n]),2)]
json.dump({'box':[x0,x1,y0,y1],'size':[W,H],'wet':b64(inner(sea,border_value=1)),'dry':b64(inner(~sea,border_value=1)),'seas':seas},open(here+'/battle_places.json','w'));print(seas)
