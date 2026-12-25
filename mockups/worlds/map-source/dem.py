import rasterio,numpy as np
from rasterio.windows import from_bounds,Window
from concurrent.futures import ThreadPoolExecutor
u='/vsicurl/https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/60s/60s_surface_elev_gtif/ETOPO_2022_v1_60s_N90W180_surface.tif'
r0=rasterio.open(u); w=from_bounds(-60,22,80,82,r0.transform)
x0,y0,W,H=[int(round(v)) for v in(w.col_off,w.row_off,w.width,w.height)]
# stay on tile grid
ys=sorted({y0,y0+H,*range((y0//256+1)*256,y0+H,256)})
out=np.zeros((H,W),'i2')
def job(k):
    r=rasterio.open(u)
    a,b=ys[k],ys[k+1]
    out[a-y0:b-y0]=r.read(1,window=Window(x0,a,W,b-a))
with ThreadPoolExecutor(15) as e:list(e.map(job,range(len(ys)-1)))
np.save('dem.npy',out);print(out.shape,out.min(),out.max())
