"""The map of the villa's floor (calm_floor): Europe in its true shapes, on a board wider than high.
The outline is the real one of ../europe.json (Natural Earth, equal-area), only lightly smoothed. Three things give the names and pieces room, in this order:
the frame leaves out empty ocean, Africa and Russia; the whole map is drawn a little wider, as most wall maps are; and a few crowded REGIONS (not single
lands, so that their shapes stay what they are) are looked at through a soft magnifying glass.
    python3 floor_map.py     writes ../calm_floor{.json,_data.png,_shade.png,_height.png,_mesh.json}; then floor_names.py
Needs numpy, scipy, pillow, fast_simplification; about a minute."""
import json, base64, re, sys, numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd, fft
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
HERE = Path(__file__).resolve().parent; P_ = HERE.parent; OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else P_ / 'calm_floor'
FRAME = (.085, .985, .015, .925)            # left, right, top, bottom of the source picture
W, H = 1280, 1024; K = 2                   # the board's picture; worked at K times that
REGION = {1.8: 'bel hol den', 2.2: 'cly edi lvp yor wal lon', 4.2: 'tus', 2.4: 'apu', 2.1: 'rom', 1.6: 'eng ska hel', 1.7: 'ven nap alb', 1.3: 'pie tyr vie boh ruh kie par pic bre ser gre bul', 1.2: 'mun ber sil por tri bur gas mar con tun adr iri', 1.1: 'smy ank gal war pru rum'}
SOFT = 26                                  # how gradual a glass is, in points of the picture
KEEP = 380                                 # islands smaller than this many points (of the large picture) are left out

meta = json.load(open(P_ / 'calm.json')); P = meta['prov']; src = json.load(open(P_ / 'europe.json'))['prov']; assert [p['c'] for p in P] == [p['c'] for p in src]; ix = {p['c']: i for i, p in enumerate(P, 1)}
sea = np.zeros(256, bool); sea[[ix[p['c']] for p in P if p['sea']]] = True
S = np.array(Image.open(P_ / 'europe_data.png'))[..., 0].astype(int); h0, w0 = S.shape; yy, xx = np.mgrid[0:h0, 0:w0]
S[(S == 255) & (xx > .14 * w0) & (xx < .28 * w0) & (yy < .829 * h0) & (yy > .72 * h0)] = ix['spa']   # southern Spain
X0, X1, Y0, Y1 = FRAME; sx = lambda u: (X0 + (X1 - X0) * u) * w0; sy = lambda v: (Y0 + (Y1 - Y0) * v) * h0
q = 4; h, w = H // q, W // q; gy_, gx_ = np.mgrid[0:h, 0:w]; at0 = lambda y, x: S[np.clip(sy((y + .5) / H).astype(int), 0, h0 - 1), np.clip(sx((x + .5) / W).astype(int), 0, w0 - 1)]
A = at0(gy_ * q + q / 2, gx_ * q + q / 2); print('drawn wider by', round((W / ((X1 - X0) * w0)) / (H / ((Y1 - Y0) * h0)), 3))
R = np.ones(256)
for g, l in REGION.items(): R[[ix[c] for c in l.split()]] = g
R = nd.gaussian_filter(R[A], SOFT / q, mode='nearest'); R /= R.mean()
# the flow-based cartogram of Gastner, Seguy and More (2018): the outline is moved, not redrawn
ky, kx = 2 * np.cos(np.pi * np.arange(h) / h) - 2, 2 * np.cos(np.pi * np.arange(w) / w) - 2; k = ky[:, None] + kx; k[0, 0] = 1; f = fft.dctn(R - 1, type=2) / k; f[0, 0] = 0; f = fft.idctn(f, type=2)
gy, gx = np.gradient(f); gx[:, [0, -1]] = 0; gy[[0, -1]] = 0; y, x = gy_.astype(float), gx_.astype(float); at = lambda g, y, x: nd.map_coordinates(g, [y, x], order=1, mode='nearest'); N = 50
vel = lambda y, x, t: (at(gy, y, x) / ((1 - t) * at(R, y, x) + t), at(gx, y, x) / ((1 - t) * at(R, y, x) + t))
for s in range(N): u, v = vel(y, x, s / N); u, v = vel(y + u / N / 2, x + v / N / 2, (s + .5) / N); y = np.clip(y + u / N, 0, h - 1); x = np.clip(x + v / N, 0, w - 1)
pts, val, T = np.c_[y.ravel(), x.ravel()], np.c_[gy_.ravel(), gx_.ravel()].astype(float), np.c_[gy_.ravel(), gx_.ravel()]; B = LinearNDInterpolator(pts, val)(T); k = np.isnan(B[:, 0]); B[k] = NearestNDInterpolator(pts, val)(T[k]); B = B.reshape(h, w, 2)
yy, xx = (np.mgrid[0:H * K, 0:W * K] + .5) / K; by, bx = (nd.map_coordinates(B[..., i], [yy / q - .5, xx / q - .5], order=1, mode='nearest') * q + q / 2 for i in (0, 1)); I = at0(by, bx); by, bx = sy(by / H) / h0, sx(bx / W) / w0   # where in the source every point comes from

def vote(I, ids, s):
    best = np.full(I.shape, -1., np.float32); out = np.zeros(I.shape, int); box = nd.find_objects(I, 255); r = int(4 * s) + 1
    for i in ids:
        if box[i - 1] is None: continue
        a, b = box[i - 1]; z = slice(max(0, a.start - r), a.stop + r), slice(max(0, b.start - r), b.stop + r); g = nd.gaussian_filter((I[z] == i).astype(np.float32), s, mode='nearest'); k = g > best[z]; best[z][k] = g[k]; out[z][k] = i
    return out
ids = [int(i) for i in np.unique(I) if i]; land = ~sea[I]
land = nd.gaussian_filter(land.astype(np.float32), 5.5) > .47                       # coasts: fjords and splinters go, capes and bays stay
for on, least in ((True, KEEP), (False, 900)):
    lab, n = nd.label(land == on); size = nd.sum(land == on, lab, range(1, n + 1)); land[np.isin(lab, 1 + np.flatnonzero(size < least))] = not on
N = np.where(land, vote(I, [i for i in ids if not sea[i]], 6.), vote(I, [i for i in ids if sea[i]], 14.))
if (N == 0).any(): N = N[tuple(nd.distance_transform_edt(N == 0, return_distances=False, return_indices=True))]
def tidy():
    for i in ids:                                                                       # crumbs of a space inside another one, or cut off from it on the same ground
        lab, n = nd.label(N == i)
        if n > 1 and i != 255:
            size = nd.sum(N == i, lab, range(1, n + 1)); crumb = np.isin(lab, 1 + np.flatnonzero(size < size.max() * (.25 if sea[i] else .02)))
            ground = land if not sea[i] else ~land; ring = nd.binary_dilation(crumb, iterations=2) & ground & (N != i); near = nd.label(crumb)[0]
            for j in range(1, near.max() + 1):
                c = near == j; t = nd.binary_dilation(c, iterations=2) & ground & (N != i)
                if t.any(): N[c] = np.bincount(N[t]).argmax()
tidy()
def pairs(A):
    c = {}
    for a, b in ((A[1:], A[:-1]), (A[:, 1:], A[:, :-1])):
        k = (a != b) & (a != 255) & (b != 255); u, n = np.unique(np.sort(np.c_[a[k], b[k]], 1), axis=0, return_counts=True)
        for (i, j), t in zip(u, n): c[frozenset((int(i), int(j)))] = c.get(frozenset((int(i), int(j))), 0) + int(t)
    return c
want = {frozenset((ix[a], ix[t.split('/')[0]])) for l in open(HERE.parents[2] / 'maps-local/standard.pmap') if re.match(r'(army|fleet) ', l) for k, *ts in [l.split()[1:]] for a in [k.strip(':').split('/')[0]] for t in ts}
say = lambda s: ' '.join(sorted('-'.join(sorted(P[i - 1]['c'] for i in z)) for z in s))
# what the rules want and the light smoothing gets wrong
Y, X = np.mgrid[0:H * K, 0:W * K]; blob = lambda x, y, r: (X - x) ** 2 + (Y - y) ** 2 < r * r
lab, n = nd.label(N == 255); size = nd.sum(N == 255, lab, range(1, n + 1)); N[np.isin(lab, 1 + np.flatnonzero(size < KEEP))] = 0; N = N[tuple(nd.distance_transform_edt(N == 0, return_distances=False, return_indices=True))]   # Andorra and the like
def meet(a, b, r):                          # a grows a little to where b is nearest to it
    d, (iy, jx) = nd.distance_transform_edt(~(N == b), return_indices=True); d = np.where(N == a, d, 1e9); y, x = np.unravel_index(d.argmin(), d.shape); y2, x2 = iy[y, x], jx[y, x]
    for t in np.linspace(0, 1, 24): N[blob(x + (x2 - x) * t, y + (y2 - y) * t, r) & (N != b) & (N != a)] = a
    return x2, y2
den = nd.label(N == ix['den'])[0]; one = np.bincount(den[den > 0]).argsort()[::-1][:2]   # Jutland and Zealand; Funen lies between
if len(one) > 1:
    d, (iy, jx) = nd.distance_transform_edt(den != one[0], return_indices=True); d = np.where(den == one[1], d, 1e9); y, x = np.unravel_index(d.argmin(), d.shape)
    for t in np.linspace(0, 1, 24): N[blob(x + (jx[y, x] - x) * t, y + (iy[y, x] - y) * t, 13) & (N != ix['kie'])] = ix['den']
meet(ix['den'], ix['swe'], 9)               # the Sound: who sails from the Baltic to the Skagerrak goes through Denmark
sp = N == ix['spa']; af = N == ix['naf']; d, (iy, jx) = nd.distance_transform_edt(~af, return_indices=True); d = np.where(sp, d, 1e9); y, x = np.unravel_index(d.argmin(), d.shape); y, x = (y + iy[y, x]) / 2, (x + jx[y, x]) / 2   # Gibraltar stays open
for t in np.linspace(-1, 1, 30): k = blob(x + 34 * t, y - 4 * t, 10) & ~sea[N]; N[k] = ix['mao'] if t < 0 else ix['wes']
tidy(); C = pairs(N); print('missing:', say(want - set(C)), '| too many:', ' '.join(f'{say([z])}({C[z]})' for z in set(C) - want), '| thin:', ' '.join(f'{say([z])}({t})' for z, t in C.items() if t < 14 and z in want))

# ---- the pictures, at twice the size: the same rounded tiles and light as gentle.py makes for the table
land = ~sea[N]
b = np.zeros(N.shape, bool); d1 = N[:, 1:] != N[:, :-1]; d0 = N[1:] != N[:-1]; b[:, 1:] |= d1; b[:, :-1] |= d1; b[1:] |= d0; b[:-1] |= d0
db = nd.gaussian_filter(nd.distance_transform_edt(~b) / 2, 1.6); dc = nd.gaussian_filter(np.where(land, nd.distance_transform_edt(land), -nd.distance_transform_edt(~land)) / 2, 1.4); D = np.stack([N, np.clip(db * 5, 0, 255), np.clip(dc * 4 + 128, 0, 255)], -1).astype(np.uint8)[::2, ::2]; Image.fromarray(D).save(str(OUT) + '_data.png'); ID = D[..., 0].astype(int)
old = np.asarray(Image.open(P_ / 'calm_height.png'), 'f4') / 255 * 60; hill = nd.gaussian_filter(np.clip((nd.map_coordinates(old, [by * old.shape[0], bx * old.shape[1]], order=1, mode='nearest') - 11) / 22, 0, 1.3), 5); rnd = lambda x, w: np.sqrt(np.clip(1 - (1 - np.clip(x / w, 0, 1)) ** 2, 0, 1))
z = nd.gaussian_filter(np.where(land, rnd(dc, 9.) * 15 - (1 - rnd(db, 6.)) * 5.5 * (dc > 5) + hill * 20 * rnd(dc, 60.), rnd(db, 3.) - 1).astype(np.float32), 1.6); gy, gx = np.gradient(z, .5); L = np.array([-.72, -.50, .62]); L /= np.linalg.norm(L); sh = np.clip((-gx * L[0] - gy * L[1] + 1.35 * L[2]) / np.sqrt(gx * gx + gy * gy + 1.35 ** 2), 0, None) / L[2]
occ = np.clip((nd.zoom(nd.gaussian_filter(z[::4, ::4], 8), 4, order=1)[:z.shape[0], :z.shape[1]] - z) / 17., 0, 1) * .42 + np.clip((nd.gaussian_filter(z, 10, truncate=3) - z) / 8., 0, 1) * .25; Image.fromarray((np.clip((.42 + .58 * sh) * (1 - occ), 0, 1.6) / 1.6 * 255).astype(np.uint8)).save(str(OUT) + '_shade.png')
hm = Image.fromarray((np.clip(z, 0, 60) / 60 * 255).astype(np.uint8)).resize((512, 512 * H // W), Image.LANCZOS); hm.save(str(OUT) + '_height.png')
import fast_simplification as fs
f = (np.asarray(hm) / 255.) ** 2; hh, hw = f.shape   # the surface as few triangles, as in make.py
for _ in range(2): g = nd.convolve(np.pad(f, 1, mode='edge'), np.outer([1, 2, 1], [1, 2, 1]) / 16.)[1:-1, 1:-1]; g[[0, -1]] = f[[0, -1]]; g[:, [0, -1]] = f[:, [0, -1]]; f = g
nx = 300; nz = nx * hh // hw; u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1)); hv = nd.map_coordinates(f, [np.clip(v * hh - .5, 0, hh - 1), np.clip(u * hw - .5, 0, hw - 1)], order=1); a = np.arange((nx + 1) * nz).reshape(nz, nx + 1)[:, :-1].ravel()
V = np.stack([u.ravel(), v.ravel() * hh / hw, hv.ravel() * .042 / 3.4], -1).astype(np.float32); Q = np.concatenate([np.stack([a, a + nx + 1, a + 1], -1), np.stack([a + 1, a + nx + 1, a + nx + 2], -1)]); V, Q = fs.simplify(V, Q.astype(np.int32), 1 - 14000 / len(Q))
V = np.stack([V[:, 0], V[:, 1] * hw / hh, V[:, 2] * 3.4 / .042], -1); c = V[Q]; up = (c[:, 1, 0] - c[:, 0, 0]) * (c[:, 2, 1] - c[:, 0, 1]) - (c[:, 2, 0] - c[:, 0, 0]) * (c[:, 1, 1] - c[:, 0, 1]); Q[up > 0] = Q[up > 0][:, ::-1]; k = max(1., float(V[:, 2].max()))
json.dump({'k': k, 'v': base64.b64encode(np.clip(V * [1, 1, 1 / k] * 65535 + .5, 0, 65535).astype('<u2').tobytes()).decode(), 'i': base64.b64encode(Q.astype('<u2').tobytes()).decode()}, open(str(OUT) + '_mesh.json', 'w'))

# ---- a first spot for everything: floor_names.py finds the real ones
size = np.bincount(N.ravel(), minlength=256)
for p in P:
    m = np.pad(ID == ix[p['c']], 1); d = nd.distance_transform_edt(m)[1:-1, 1:-1]; y, x = np.unravel_index(d.argmax(), d.shape); p['l'][:2] = p['u'] = [round((x + .5) / W, 4), round((y + .5) / H, 4)]; p['area'] = int(size[ix[p['c']]])
    if 's' in p: p['s'] = p['u']
    p.pop('a', None)
meta |= {'w': W * K, 'h': H * K}; meta.pop('docks', None); json.dump(meta, open(str(OUT) + '.json', 'w'), separators=(',', ':'), ensure_ascii=False)
