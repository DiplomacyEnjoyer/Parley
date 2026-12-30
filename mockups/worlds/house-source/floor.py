"""The light on the floor board of the villa (house_floor.js): the same house, sun and lamps as near.py, without the war table, its stools,
its round wooden floor and the plants that stood where the map lies now. Paints the light that falls on the map, and nothing else.
    python floor.py [samples]     needs bpy, oidn, numpy, pillow; reads ../house_front.jpg and _back.jpg for the sky, writes ../house_floor.jpg
About three minutes. The rectangle is that of house_floor.js (Core.floorBoard), rim included."""
import glob, sys, os, re, time, numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; SPP = int(sys.argv[1]) if len(sys.argv) > 1 else 256; X0, X1, Z0, Z1 = [float(v) for v in re.search(r'LIT = \[([^\]]+)\]', (HERE.parent / 'house_floor.js').read_text()).group(1).split(',')]
os.makedirs('/tmp/bld/out', exist_ok=True)
hdr = lambda f: (np.asarray(Image.open(HERE.parent / f).convert('RGB').resize((1024, 1024), Image.LANCZOS), 'f4') / 255) ** 2 * 4
f, b = hdr('house_front.jpg'), hdr('house_back.jpg'); np.save('/tmp/bld/out/pano_env.npy', np.concatenate([b[:, 512:], f, b[:, :512]], 1))   # as pack.py cut them
t = (HERE / 'near.py').read_text(); a, z = t.index('\nA_=finish('), t.index('# ---- light: the same sun'); end = t.index("if MODE=='view':\n    c=bpy")
cut = lambda t, start, stop: t[:t.index(start)] + t[t.index(stop, t.index(start)):]
t = t[:a] + '\n[C.objects.link(q) for d in done[:4] for q in d]\n' + t[z:end]
t = cut(t, 'arc(3.55,3.62,0,2*pi', '# ---- the balcony: a deep'); t = t.replace('def bars(', 'BW,BD=3.40,3.12\ndef bars(', 1)                          # the round floor, the table, the stools
assert "x,y=P(4.75,rad(-76));bowl(x,y,.52,.46)" in t
sys.argv = ['near.py', 'bake']; g = {'__name__': 'near'}
src = t.replace("bowl(x,y,.52,.46);", "", 1); n = src.count("x,y=P(6.0,rad(150));bowl(x,y,.36,.40);plant(x,y,.35,12,.55,.12,'leaf2',.4,5)"); assert n == 1; src = src.replace("x,y=P(6.0,rad(150));bowl(x,y,.36,.40);plant(x,y,.35,12,.55,.12,'leaf2',.4,5)", 'pass')
exec(compile(src, 'near.py', 'exec'), g); bpy, S, C, new = g['bpy'], g['S'], g['C'], g['new']
N = 1024; o = new('floor', [(X0, -Z1, .03), (X1, -Z1, .03), (X1, -Z0, .03), (X0, -Z0, .03)], [(0, 1, 2, 3)]); uv = o.data.uv_layers.new(name='u')
for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.35, .38, .38, 1); o.data.materials.append(m)
im = bpy.data.images.new('floor', N, N, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; k = m.node_tree.nodes.new('ShaderNodeTexImage'); k.image = im; m.node_tree.nodes.active = k
S.cycles.samples = SPP; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=2); print('baked', round(time.time() - t0), 's')
p = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(N, N, 4)[::-1, :, :3].copy(); np.save('/tmp/bld/out/floor.npy', p)
try:
    import ctypes; import oidn; real = ctypes.CDLL; ctypes.CDLL = lambda f, *a, **k: real(f or glob.glob(os.path.dirname(oidn.__file__) + "/lib.linux.x64/libOpenImageDenoise*")[0], *a, **k); glob.glob = (lambda g: lambda q: g(q) or [""])(glob.glob); import dn; p = dn.dn(p)
except Exception as e: print('no denoiser', e); p = nd.gaussian_filter(p, (1.5, 1.5, 0))
print('light', np.percentile(p, [5, 50, 95, 99.9])); Image.fromarray((np.clip(np.sqrt(np.clip(p, 0, 8) / 8), 0, 1) * 255 + .5).astype(np.uint8)).save(HERE.parent / 'house_floor.jpg', quality=93, subsampling=0)
