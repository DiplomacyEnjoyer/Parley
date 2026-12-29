# Repairs dark crumbs along edges in baked light: texels cut by the edge of a face were lit from inside a wall.
# They (and the empty margin round every island) take the light of the nearest whole texel. python3 bleed.py <worlds folder>
import base64, json, struct, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
D = sys.argv[1] + '/'; raw = base64.b64decode(json.load(open(D + 'house_model.json'))['glb'])
n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + n]); B = raw[28 + n:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0) or c * t().itemsize
    x = np.ndarray((a['count'], c), t, B, o, (s, t().itemsize)).astype(np.float64); return x / np.iinfo(t).max if a.get('normalized') else x
where = lambda p: 'room' if p in ('inside', 'door', 'cover', 'bar') else 'grounds' if p in ('grounds', 'ribs', 'gate') else 'grotto' if p == 'grotto' else 'light'
tri = {}
def walk(i, top):
    o = J['nodes'][i]
    if 'mesh' in o:
        for p in J['meshes'][o['mesh']]['primitives']:
            if 'TEXCOORD_1' in p['attributes']: u = acc(p['attributes']['TEXCOORD_1']); tri.setdefault(where(top), []).append(u[acc(p['indices']).astype(int).ravel()].reshape(-1, 3, 2))
    for c in o.get('children', []): walk(c, top)
for r in J['scenes'][J.get('scene', 0)]['nodes']: walk(r, J['nodes'][r].get('name'))
for k in sys.argv[2:] or ['room', 'light', 'grounds']:
    im = Image.open(D + f'house_{k}.png').convert('RGB'); a = np.array(im); H, W = a.shape[:2]; S = 4
    m = Image.new('L', (W * S, H * S)); d = ImageDraw.Draw(m); t = np.concatenate(tri[k]) * [W * S, H * S]
    for q in t: d.polygon([tuple(v) for v in q], fill=255)
    c = np.array(m).reshape(H, S, W, S).mean((1, 3)) / 255
    whole = c > .97; l = a.astype(np.float32).mean(-1); near = nd.maximum_filter(np.where(whole, l, 0), 5)
    # in the small room some edges lay against the closed door frame while the light was computed: a band up to 11 texels wide is black there
    deep = nd.distance_transform_edt(whole); med = nd.percentile_filter(np.where(whole, l, 0), 75, 31) if k == 'room' else l * 0
    black = nd.binary_dilation(whole & (deep < 12) & (l < med * .62), iterations=2) if k == 'room' else whole & False
    bad = ~whole | black; ix = nd.distance_transform_edt(bad, return_distances=False, return_indices=True); dist = nd.distance_transform_edt(bad)
    use = bad & (dist < (22 if k == 'room' else 7)) & (black | (c == 0) | (l < near * .8)); b = np.where(use[..., None], a[ix[0], ix[1]], a)
    if k == 'light': # the shadow of the shack's bolt, which only shows when it is locked, but was baked beside the door for good
        L, R = b[334:354, 1287].astype(float), b[334:354, 1297].astype(float)
        for i in range(1288, 1297): b[334:354, i] = L + (R - L) * (i - 1287) / 10
    print(k, a.shape, 'covered', round(float((c > 0).mean()), 3), 'whole', round(float(whole.mean()), 3), 'cut', int(((c > 0) & ~whole).sum()), 'mended', int((use & (c > 0)).sum())); Image.fromarray(b).save(D + f'house_{k}.png', optimize=True)
