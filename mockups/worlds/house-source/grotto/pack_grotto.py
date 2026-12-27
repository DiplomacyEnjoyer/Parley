"""Turn the baked light into pictures and put the model in the page: python pack.py <site folder>. Only the grounds and the grotto change here."""
import sys,numpy as np,base64,json
from PIL import Image
from scipy import ndimage as nd
from dn import dn
S=sys.argv[1].rstrip('/')+'/';o='/tmp/bldc/out/'
for n,m,lo in(('lightx','house_grounds.png',.02),('grotto','house_grotto.png',.0004)):
    a=np.load(o+n+'.npy')[...,:3];k=a.sum(-1)>lo;a=a[tuple(nd.distance_transform_edt(~k,return_distances=False,return_indices=True))];a=dn(a);print(n,a.shape,np.percentile(a,[5,50,95,99.9]))
    Image.fromarray((np.sqrt(np.clip(a,0,8)/8)*255+.5).astype(np.uint8)).save(S+m)
json.dump({'glb':base64.b64encode(open(o+'out.glb','rb').read()).decode()},open(S+'house_model.json','w'))
