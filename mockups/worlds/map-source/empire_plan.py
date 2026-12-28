"""Step 1 for Fall of the American Empire (instead of plan.py): hands land and water to the spaces, by whole states and provinces where the game does so.
    python3 empire_plan.py <folder with Natural Earth's ne_10m_admin_1_states_provinces and ne_10m_lakes>    writes <folder>/empire_plan.npz and .png
What belongs where stands in empire.py. Two spaces touch in the result exactly when they are neighbours in the rules; where the real world
disagrees (four corners, a town on the wrong bank), the border is moved by a few pixels. Then go on with make.py."""
import sys, warnings, numpy as np, shapefile
from pathlib import Path
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import plan as R, empire as C
from plan import W, H, DRY
warnings.filterwarnings('ignore'); SRC = Path(sys.argv[1]); P, want = R.rules(C); codes = sorted(P); ix = {c: i + 1 for i, c in enumerate(codes)}; F = R.Frame(C); yy, xx = np.mgrid[0:H, 0:W]
SEA = np.zeros(256, bool); SEA[[ix[c] for c in codes if P[c]['sea']]] = True; BRIDGE = {frozenset(l[:2]) for l in C.LINKS}; LAKES = {'Lake Superior': 'lsu', 'Lake Michigan': 'lmi', 'Lake Huron': 'lhu', 'Lake Erie': 'ler', 'Lake Ontario': 'lon'}
def touch(A): return {frozenset((codes[a - 1], codes[b - 1])): n for (a, b), n in R.touching(A).items() if 0 < a <= len(codes) and b <= len(codes)}
def near(A, mask, among): j = nd.distance_transform_edt(~among, return_distances=False, return_indices=True); A[mask] = A[tuple(j)][mask]  # to whoever is nearest
def rings(s): q = np.array(s.points); e = list(s.parts) + [len(q)]; return [q[i:j] for i, j in zip(e, e[1:]) if j - i > 3]
def dense(r): return np.vstack([r[:1]] + [a + (b - a) * np.linspace(0, 1, max(1, int(np.abs(b - a).max() / .5)) + 1)[1:, None] for a, b in zip(r[:-1], r[1:])])
def layer(): im = Image.new('L', (W, H)); return im, ImageDraw.Draw(im)
def xy(r): x, y = F(*np.asarray(r, float).T); return list(zip(x.tolist(), y.tolist()))
states = list(shapefile.Reader(str(next(SRC.glob('**/ne_10m_admin_1_states_provinces.shp'))), encoding='utf8').iterShapeRecords()); own = {(a, n): c for a, d in C.STATES.items() for c, t in d.items() for n in t.split(',')}

# ---- land: whole states, then the ones the game divides
im, D = layer(); im2, D2 = layer(); cuts = list(C.CUTS); hawaii = []
for s in states:
    a3, name = key = s.record['adm0_a3'], s.record['name']; b = s.shape.bbox
    if key == ('USA', 'Hawaii'): hawaii = [r for r in rings(s.shape) if r[0, 0] > -161]; continue
    if b[0] > -20 or a3 in ('RUS', 'FJI', 'NZL', 'KIR'): continue
    v = ix[own[key]] if key in own else ix[C.COUNTRIES[a3]] if a3 in C.COUNTRIES else DRY
    for r in rings(s.shape):
        if (r[:, 0] > 0).any(): continue
        arctic = key == ('CAN', 'Northwest Territories') and (r[:, 1].min() > 74 or r[:, 1].min() > 68.4 and r[:, 0].max() > -113)  # in the game the high islands go with Nunavut
        q = xy(dense(r)); x, y = np.array(q).T
        if x.max() < 0 or x.min() > W or y.max() < 0 or y.min() > H: continue
        w = ix['nun'] if arctic else DRY if name == 'Galápagos' or key == ('COL', 'San Andrés y Providencia') else v; D.polygon(q, fill=int(w), outline=int(w))
        if key in C.CUTS: D2.polygon(q, fill=cuts.index(key) + 1, outline=cuts.index(key) + 1)
A, part = np.array(im).astype(int), np.array(im2)
for i, key in enumerate(cuts):
    m = part == i + 1; who = C.CUTS[key].split(); d = np.stack([np.min([(xx[m] - x) ** 2 + (yy[m] - y) ** 2 for x, y in xy(C.PARTS[c])], 0) if c in C.PARTS else np.full(m.sum(), 1e6) for c in who]); A[m] = np.array([ix[c] for c in who])[d.argmin(0)]
    if key[1] == 'Newfoundland and Labrador': lo, la = F.back(xx[m], yy[m]); A[m] = np.where(la < 51.7 - .55 * np.clip(-55.6 - lo, 0, 9), ix['new'], ix['lab'])
    if key[1] == 'Michigan': lo, la = F.back(xx[m], yy[m]); A[m] = np.where(la > 45.82, ix['upe'], np.where((lo < -86.3) & (la > 45), ix['upe'], ix['mic']))
im, D = layer()
for s in shapefile.Reader(str(next(SRC.glob('**/ne_10m_lakes.shp')))).iterShapeRecords():
    if s.record['name'] in LAKES:
        for i, r in enumerate(rings(s.shape)): D.polygon(xy(r), fill=0 if i and len(r) < len(s.shape.points) * .5 else ix[LAKES[s.record['name']]])
m = np.array(im); A[m > 0] = m[m > 0]
# ---- water: the nearest place, measured over water
lab = np.zeros((H, W), np.int64); ok = A == 0
for c, pts in C.SEA.items():
    for x, y in xy(pts):
        x, y = int(np.clip(x, 0, W - 1)), int(np.clip(y, 0, H - 1))
        if not ok[y, x]: q = np.argwhere(ok[max(0, y - 40):y + 40, max(0, x - 40):x + 40]); y, x = q[np.hypot(*(q - [min(y, 40), min(x, 40)]).T).argmin()] + [max(0, y - 40), max(0, x - 40)]
        lab[y, x] = ix[c]
R.spread(np.ones((H, W)), ok, lab); A[ok] = lab[ok]; near(A, A == 0, SEA[A])

def crumbs(least=45):  # every space keeps its decent pieces, a sea only its largest
    for v in np.unique(A):
        l, n = nd.label(A == v)
        if n < 2: continue
        s = nd.sum(A == v, l, range(1, n + 1)); bad = np.isin(l, 1 + np.flatnonzero((s < (260 if v == DRY else s.max() if SEA[v] else least)) & (s < s.max())))
        if bad.any(): near(A, bad, ~bad & (A != DRY) & (A > 0 if SEA[v] else SEA[A]))
def closed(m, r): d = nd.distance_transform_edt(~m) <= r; return nd.distance_transform_edt(np.pad(d, 40, mode='edge'))[40:-40, 40:-40] > r
crumbs(); m = (A == DRY) & (yy > .9 * H) & (xx < .8 * W); near(A, m, SEA[A] & ~m)
# the frozen channels between the islands of Nunavut, and those of the Alaskan panhandle, are land on the board
im, D = layer(); D.polygon(xy([(-119, 80), (-119, 67), (-95, 66.5), (-83, 66.3), (-80, 68), (-76, 66.5), (-66, 67.5), (-66, 80), (-80, 85)]), fill=1); A[closed(A == ix['nun'], 17) & (np.array(im) > 0) & SEA[A]] = ix['nun']
A[closed(A == ix['anc'], 13) & (yy > 275) & (yy < 464) & (xx > 755) & (xx < 867) & SEA[A]] = ix['anc']
# the Arctic Ocean is a strip along the top edge, from the Bering Sea to Greenland
x0, x1 = float(F(-168, 68.5)[0]), float(F(-50, 63)[0]) + 60; top = 40 + 9 * np.sin(xx / 90) + 5 * np.sin(xx / 37 + 1); A[(yy < top) & (xx > x0 + yy * 1.2) & (xx < x1 - yy * 1.6)] = ix['aro']; A[(yy < top) & (xx <= x0 + yy * 1.2) & (A == ix['anc'])] = ix['ber']
# Hawaii keeps its size but moves in from the edge, to where its four seas meet; the shallows round the islands belong to it
hx, hy = F(-157.3, 20.7); q = int(np.argmin(sum(nd.distance_transform_edt(A != ix[c]) for c in ('swp', 'mpo', 'npo', 'spo')))); cy, cx = divmod(q, W); im, D = layer()
for r in hawaii: D.polygon([(x - hx + cx, y - hy + cy) for x, y in xy(r)], fill=1)
A[nd.distance_transform_edt(np.array(im) == 0) < 11] = ix['haw']
def disc(c, lon, lat, r, among): x, y = F(lon, lat); m = np.hypot(xx - x, yy - y) < r; A[m & np.isin(A, [ix[o] for o in among.split()])] = ix[c]
disc('col', -109.2, 36.9, 5, 'uta ari nme col'); disc('nun', -102., 60., 6, 'nwt nun sas man'); crumbs()

# ---- the borders follow the rules
say = lambda l: ' '.join(sorted('-'.join(sorted(p)) for p in l)) or 'none'
for r in range(16):
    N = touch(A); bad = [p for p in N if p not in want]; miss = [p for p in want if p not in N and p not in BRIDGE]; print('round', r, 'missing', say(miss), '| extra', say(bad))
    if not bad and not miss: break
    for p in bad:  # strangers: a third space that knows both comes between them
        a, b = (ix[c] for c in p); ma, mb = A == a, A == b; l, _ = nd.label(nd.binary_dilation((nd.binary_dilation(ma) & mb) | (nd.binary_dilation(mb) & ma), np.ones((3, 3)), 2))
        for ys, xs in nd.find_objects(l):
            y, x = (ys.start + ys.stop) / 2, (xs.start + xs.stop) / 2; rad = 4 + r + max(ys.stop - ys.start, xs.stop - xs.start) / 2; w = 60; box = np.s_[max(0, int(y) - w):int(y) + w, max(0, int(x) - w):int(x) + w]; best = None
            for c in np.unique(A[box]):
                if c in (0, DRY, a, b): continue
                d = np.hypot(yy[box] - y, xx[box] - x)[A[box] == c].min() + 40 * sum(frozenset((codes[c - 1], codes[o - 1])) not in want for o in (a, b)) + 6 * (SEA[c] != (SEA[a] or SEA[b]))
                if best is None or d < best[0]: best = d, c
            if best: A[(np.hypot(yy - y, xx - x) < min(rad, 22)) & np.isin(A, (a, b))] = best[1]
    for p in miss:  # neighbours who do not meet: a narrow arm from each
        a, b = (ix[c] for c in p); da, db = nd.distance_transform_edt(A != a), nd.distance_transform_edt(A != b); s = da + db
        if s.min() > 90: print('  far apart', say([p]), round(float(s.min()))); continue
        y, x = np.unravel_index(s.argmin(), s.shape); m = nd.binary_dilation((s <= s.min() + 1.2) & (np.hypot(yy - y, xx - x) < 90), np.ones((3, 3)), 2) & ~np.isin(A, (a, b)); A[m] = np.where(da < db, a, b)[m]
    crumbs(20)
l, n = nd.label(~SEA[A]); s = nd.sum(l > 0, l, range(n + 1)); held = {int(v) for c in ('kin', 'haw') for v in np.unique(l[A == ix[c]])}; near(A, np.isin(l, [i for i in range(1, n + 1) if s[i] < 900 and i not in held]), SEA[A])  # islets would not survive the smoothing
for go in range(4):  # a border that is only just there gets a little wider
    N = touch(A); B = A.copy()
    for p in [p for p in want if N.get(p, 99) < 20]:
        a, b = (ix[c] for c in p); da, db = nd.distance_transform_edt(A != a), nd.distance_transform_edt(A != b); s = np.maximum(da, db); y, x = np.unravel_index(s.argmin(), s.shape); m = (np.hypot(yy - y, xx - x) < 8 + 2 * go) & ~np.isin(A, (a, b)); A[m] = np.where(da < db, a, b)[m]; now = touch(A)
        if set(now) - want or want - BRIDGE - set(now): A = B.copy()
        else: B = A.copy()
N = touch(A); print('in the end: missing', say(want - BRIDGE - set(N)), '| extra', say(set(N) - want), '| narrow', say(p for p in want if N.get(p, 99) < 12))
np.savez_compressed(SRC / 'empire_plan.npz', N=A.astype(np.uint8), land=~SEA[A]); pal = np.random.default_rng(4).integers(120, 240, (256, 3)).astype('u1'); pal[DRY] = 70; im = pal[A]; im[SEA[A]] = im[SEA[A]] * np.array([.25, .55, .8]); Image.fromarray(im.astype('u1')).save(SRC / 'empire_plan.png')
