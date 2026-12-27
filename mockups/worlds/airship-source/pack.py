# Smooths the baked light and packs the ship for the page: airship_model.json (shapes, with the binary part as text) and three light pictures.
# LD_LIBRARY_PATH=<site-packages>/oidn/lib.linux.x64 python pack.py  [site folder]
import base64,ctypes,glob,json,os,sys,numpy as np,oidn
from PIL import Image
from scipy import ndimage as nd
O='/tmp/bld/out/';SITE=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
lib=ctypes.CDLL(glob.glob(os.path.dirname(oidn.__file__)+'/lib.linux.x64/libOpenImageDenoise*')[0]);lib.oidnSetFilter1b.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool]
def smooth(a):
    a=np.ascontiguousarray(a.astype(np.float32));r=np.zeros_like(a);d=oidn.NewDevice();oidn.CommitDevice(d);f=oidn.NewFilter(d,'RT');oidn.SetSharedFilterImage(f,'color',a,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);oidn.SetSharedFilterImage(f,'output',r,oidn.FORMAT_FLOAT3,a.shape[1],a.shape[0]);lib.oidnSetFilter1b(f,b'hdr',True);oidn.CommitFilter(f);oidn.ExecuteFilter(f);return r
code=lambda a:np.sqrt(np.clip(a,0,8)/8)
for n,least in(('lm_in',.004),('lm_out',.004),('lm_board',0)):
    a=np.load(O+n+'.npy')[...,:3]
    if least:i=nd.distance_transform_edt(~(a.sum(-1)>least),return_distances=False,return_indices=True);a=a[tuple(i)]  # gaps take the nearest lit neighbour
    a=smooth(a);print(n,a.shape,np.percentile(a,[5,50,95,99.9]).round(2));Image.fromarray((code(a)*255+.5).astype(np.uint8)).save(SITE+'/airship_%s.jpg'%{'lm_in':'inside','lm_out':'outside','lm_board':'table'}[n],quality=94,subsampling=0)
z=np.load(O+'ship.npz');names=[k[2:] for k in z.files if k.startswith('v|')];lo=np.min([z['v|'+n][:,:3].min(0) for n in names],0);hi=np.max([z['v|'+n][:,:3].max(0) for n in names],0);buf=bytearray();parts=[];tri=0
def add(a):
    while len(buf)%4:buf.append(0)
    at=len(buf);buf.extend(a.tobytes());return at
ax=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1)  # the page has y up and the nose towards -z
for n in names:
    v=z['v|'+n];i=z['i|'+n];part,mat,kind=n.split('|');m=len(v);mn=v[:,:3].min(0);sz=np.maximum(v[:,:3].max(0)-mn,1e-6);q=dict(part=part,mat=mat,kind=kind,n=m,t=len(i)//3,lo=[float(mn[0]),float(mn[2]),float(-mn[1]-sz[1])],size=[float(sz[0]),float(sz[2]),float(sz[1])]);p=ax(v[:,:3])
    q['p']=add(np.concatenate([np.clip((p-np.array(q['lo']))/np.array(q['size'])*65535+.5,0,65535).astype(np.uint16),np.zeros((m,1),np.uint16)],1));q['nr']=add(np.concatenate([np.clip(ax(v[:,3:6])*127,-127,127).round().astype(np.int8),np.zeros((m,1),np.int8)],1))
    if kind=='rod':q['l']=add(np.concatenate([np.clip(code(v[:,6:9])*255+.5,0,255).astype(np.uint8),np.full((m,1),255,np.uint8)],1))
    else:q['uv']=add(np.clip(np.stack([v[:,6],1-v[:,7]],1)*65535+.5,0,65535).astype(np.uint16))
    q['wide']=int(m>65535);q['i']=add(i.astype(np.uint32 if m>65535 else np.uint16));tri+=q['t'];parts.append(q)
mats=json.load(open(O+'mats.json'));used={q['mat'] for q in parts};json.dump(dict(parts=parts,mats={k:v for k,v in mats.items() if k in used},pivot=json.loads(str(z['pivot'])),bin=base64.b64encode(bytes(buf)).decode()),open(SITE+'/airship_model.json','w'));print(tri,'triangles',len(parts),'batches',os.path.getsize(SITE+'/airship_model.json')//1024,'KB')
