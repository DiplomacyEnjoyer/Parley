"""Keep the parts whose light was not baked again (house and shack) from an earlier model, take the rest from the new one: python graft.py old.glb new.glb out.glb grotto.glb. The cave comes from grotto.py"""
import struct,json,sys
KEEP={'house','roof','shell','inside','door','cover','bar'}
def L(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[28+n:]
(A,ab),(B,bb)=L(sys.argv[1]),L(sys.argv[2]);J={k:v for k,v in B.items() if k not in('nodes','meshes','accessors','bufferViews','buffers','materials','scenes')};J.update(nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[]);out=bytearray();mats={}
def take(S,b,nd):
    M=S['meshes'][nd['mesh']];ps=[]
    def acc(i):
        a=dict(S['accessors'][i]);v=dict(S['bufferViews'][a['bufferView']]);o=v.get('byteOffset',0);d=b[o:o+v['byteLength']];out.extend(b'\0'*(-len(out)%4));v['byteOffset']=len(out);v['buffer']=0;out.extend(d);J['bufferViews'].append(v);a['bufferView']=len(J['bufferViews'])-1;J['accessors'].append(a);return len(J['accessors'])-1
    for p in M['primitives']:
        m=S['materials'][p['material']]
        if m['name'] not in mats:mats[m['name']]=len(J['materials']);J['materials'].append(m)
        ps.append({**p,'attributes':{k:acc(i) for k,i in p['attributes'].items()},'indices':acc(p['indices']),'material':mats[m['name']]})
    J['meshes'].append({**M,'primitives':ps});J['nodes'].append({**nd,'mesh':len(J['meshes'])-1})
for nd in A['nodes']:
    if nd['name'] in KEEP:take(A,ab,nd)
for nd in B['nodes']:
    if nd['name'] not in KEEP:take(B,bb,nd)
if len(sys.argv)>4:
    X,xb=L(sys.argv[4])
    for nd in X['nodes']:take(X,xb,nd)
J['scenes']=[{**B['scenes'][0],'nodes':list(range(len(J['nodes'])))}];J['scene']=0;out.extend(b'\0'*(-len(out)%4));J['buffers']=[{'byteLength':len(out)}];j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
open(sys.argv[3],'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(out))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(out),b'BIN\0')+bytes(out));print([n['name'] for n in J['nodes']],len(out))
