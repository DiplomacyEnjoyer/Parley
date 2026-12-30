"""The classic big table with gently adjusted shapes: the crowded lands get a little more room, paid for by open ocean and North Africa.
Every land is stretched only until a bold three-letter code, a piece and its center's star lie in it beside each other, and never by
more than MOST. The outline is moved, not redrawn (the flow-based cartogram of Gastner, Seguy and More, 2018), so who touches whom
cannot change; that is checked at the end, also against the rules if they are there (scripts/fetch-reference-maps.sh).
    python3 gentle.py        reads ../calm.json and its pictures (the true shapes), writes ../calm_gentle{.json,_data.png,_shade.png,_height.png,_mesh.json}
    python3 gentle.py floor  the same for the villa's floor, which one walks on (calm_floor*): room for every full name (widths_full.json) instead of a code,
                             so the crowded lands grow more; then floor_names.py says where the names lie
Needs numpy, scipy, pillow, fast_simplification. About two minutes. In the .json, besides what calm.json has: `docks` (harbours, as Core.docks) and for
every space `a`: [x, y, size], a spot where a code with letters of that size (parts of the board's width) can lie turned to any side of the table,
or in the few smallest spaces only to the south and north."""
import json, base64, re, sys, numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd, fft
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
ROOT = Path(__file__).resolve().parents[3]; S = str(ROOT / 'mockups/worlds/calm'); FLOOR = 'floor' in sys.argv; O = S + ('_floor' if FLOOR else '_gentle')
GOOD, MOST, ROUNDS = .0180, 2.1, 7        # letters worth having, the most a land may grow, how often to look again
SIZES = [.0220, .0200, .0180, .0165, .0150, .0138, .0126, .0115, .0105, .0095]
WIDE, TALL = 2.25, 1.15                    # three bold letters, in letter sizes; tall, because letters are drawn out along the line of sight
if FLOOR: GOOD, MOST, ROUNDS = .0105, 3.6, 12; SIZES = [round(e * GOOD / .018, 5) for e in SIZES]
FULL = json.load(open(Path(__file__).with_name('widths_full.json'))) if FLOOR else {}
def letters(c):                            # how wide and tall the writing of a space is: a code, or on the floor the full name, on one line or more, whichever is more compact
    if not FLOOR: return WIDE, TALL
    return min(((w * 1.04, (.85 + (n - 1)) * 1.3) for _, w, n in FULL[c]), key=lambda q: np.hypot(*q))
FIT = GOOD / .018                          # the sizes below were found for the table's codes
PIECE, STAR = (.0385, .0265), .0215        # the foot of a piece and the ring round a star, in board widths
PAY = dict(nao=1, nwg=1, mao=1, naf=1.1, bar=.35, ion=.3, eas=.3, syr=.35, stp=.1, mos=.1); PAY_DEAD = .5
HARBOUR = {'kie': ['hel', 'nth'], 'stp': ['bot'], 'spa': ['mao'], 'bul': ['bla'], 'den': ['bal', 'ska', 'hel', 'nth']}  # which water, where there is a choice

meta = json.load(open(S + '.json')); P = meta['prov']; I = np.array(Image.open(S + '_data.png'))[..., 0].astype(int); H, W = I.shape; ix = {p['c']: i for i, p in enumerate(P, 1)}
sea = np.zeros(256, bool); sea[[ix[p['c']] for p in P if p['sea']]] = True; share = lambda A: np.bincount(A.ravel(), minlength=256) / A.size * 100; a0 = share(I); q = 4

def flow(want):  # where every point of the true map goes; on a grid of every 4th point
    R = nd.gaussian_filter((want / np.maximum(a0, 1e-9))[I], 8, mode='nearest')[::q, ::q]; R /= R.mean(); h, w = R.shape
    ky, kx = 2 * np.cos(np.pi * np.arange(h) / h) - 2, 2 * np.cos(np.pi * np.arange(w) / w) - 2; k = ky[:, None] + kx; k[0, 0] = 1; f = fft.dctn(R - 1, type=2) / k; f[0, 0] = 0; f = fft.idctn(f, type=2)
    gy, gx = np.gradient(f); gx[:, [0, -1]] = 0; gy[[0, -1]] = 0; y, x = np.mgrid[0:h, 0:w].astype(float); at = lambda g, y, x: nd.map_coordinates(g, [y, x], order=1, mode='nearest'); N = 50
    vel = lambda y, x, t: (at(gy, y, x) / ((1 - t) * at(R, y, x) + t), at(gx, y, x) / ((1 - t) * at(R, y, x) + t))
    for s in range(N): u, v = vel(y, x, s / N); u, v = vel(y + u / N / 2, x + v / N / 2, (s + .5) / N); y = np.clip(y + u / N, 0, h - 1); x = np.clip(x + v / N, 0, w - 1)
    return y * q, x * q
def back(F):  # and where every point of the new map comes from
    FY, FX = F; h, w = FY.shape; Y, X = np.mgrid[0:h, 0:w] * q; pts, val = np.c_[FY.ravel(), FX.ravel()], np.c_[Y.ravel(), X.ravel()].astype(float); T = np.c_[Y.ravel(), X.ravel()]
    B = LinearNDInterpolator(pts, val)(T); k = np.isnan(B[:, 0]); B[k] = NearestNDInterpolator(pts, val)(T[k]); return B.reshape(h, w, 2)
def carry(B, f):  # the true map looked up on a grid f times as fine
    yy, xx = (np.mgrid[0:H * f, 0:W * f] + .5) / f - .5; by, bx = (nd.map_coordinates(B[..., i], [yy / q, xx / q], order=1, mode='nearest') for i in (0, 1)); return by, bx, I[np.clip(by.round().astype(int), 0, H - 1), np.clip(bx.round().astype(int), 0, W - 1)]
to = lambda F, x, y: tuple(float(nd.map_coordinates(g, [[y * H / q], [x * W / q]], order=1, mode='nearest')[0]) for g in F[::-1])

# ---- a place for everything
def sums(m): return np.pad(np.cumsum(np.cumsum(m.astype(np.int32), 0), 1), ((1, 0), (1, 0)))
def inside(T, y, x, h, w):  # how much of a box round (y, x) is true, all in cells
    lim = lambda v, n: np.clip(np.round(v).astype(int), 0, n); y0, y1, x0, x1 = lim(y - h / 2, T.shape[0] - 1), lim(y + h / 2, T.shape[0] - 1), lim(x - w / 2, T.shape[1] - 1), lim(x + w / 2, T.shape[1] - 1); return (T[y1, x1] - T[y0, x1] - T[y1, x0] + T[y0, x0]) / np.maximum(1, h * w)
def settle(N, F, docks=None, lands={}):
    """Code, piece and star for every land (docks None) or every sea. N: spaces, 512 cells wide."""
    G = N.shape[1]; rng = np.random.default_rng(5); some = lambda a, n: a if len(a) <= n else a[rng.choice(len(a), n, replace=False)]; taken = np.zeros(N.shape, bool); out = {}; wet = sea[N]; yy, xx = np.mgrid[0:N.shape[0], 0:G]
    def fill(v, h, w): taken[max(0, int(v[0] - h / 2)):int(v[0] + h / 2) + 1, max(0, int(v[1] - w / 2)):int(v[1] + w / 2) + 1] = True
    def note(r): WIDE, TALL = letters(r['c']); e = (r['e'] or SIZES[-1]) * G; fill(r['a'] * G, TALL * e, WIDE * e); fill(r['u'] * G, PIECE[1] * G, PIECE[0] * G); r['both'] and fill(r['a'] * G, WIDE * e, TALL * e); r['s'] is not None and fill(r['s'] * G, STAR * G, STAR * G)
    for r in lands.values(): note(r)
    moored = np.zeros(N.shape, bool)
    for x, y, t in (docks or {}).values(): X, Y = xx - x * G, yy - y * N.shape[0]; al, ac = -np.sin(t) * X + np.cos(t) * Y, np.cos(t) * X + np.sin(t) * Y; moored |= (al / .025) ** 2 + (ac / .010) ** 2 < G * G
    def one(p, m, free, hard):
        WIDE, TALL = letters(p['c'])
        home = m; Th, Tf = sums(home), sums(free); ys, xs = np.nonzero(home); mid = np.array([ys.mean(), xs.mean()]); d = nd.distance_transform_edt(np.pad(home, 1))[1:-1, 1:-1]; big = np.sqrt(len(ys)); best = None
        pw, ph, st = PIECE[0] * G, PIECE[1] * G, STAR * G
        ok = lambda h, w, own, fr=.985: np.c_[ys, xs][(inside(Tf, ys, xs, h, w) > fr) & (inside(Th, ys, xs, h, w) > own)]; cy, cx = np.nonzero(nd.binary_dilation(home, iterations=14) & (home | free)) if not p['sea'] else (ys, xs)   # a code may reach out over the water
        pc = [some(c, 90) for own in ((.97, .8) if p['sea'] and hard else (.97, .85, .72, .55, .3)) if len(c := ok(ph, pw, own))][:2] or [mid[None].round().astype(int)]
        if hard and not len(ok(ph, pw, .8)): return None
        pc = np.concatenate(pc); sc = [None]
        if 's' in p:
            t = np.array(to(F, *p['s'])[::-1]) * G / W; c = next(c for own in (.95, .85, .7, .5, 0) if len(c := ok(st, st, own, .9 if own else -1))); c = c[np.argsort(np.hypot(*(c - t).T))]; near = np.hypot(*(c - t).T) < max(.022 * G, .5 * big); sc = np.concatenate([c[:1], some(c[near] if near.any() else c, 45)])
        for e, own, both in [(e, .84, 1) for e in SIZES if e > .014 * FIT] + [(e, .55, 1) for e in SIZES if e > .012 * FIT] + [(e, .5, 0) for e in SIZES if e > .012 * FIT] + [(e, .08, 1) for e in SIZES if e > .014 * FIT] + [(e, .08, 0) for e in SIZES if e > .012 * FIT] + [(e, -1, 0) for e in SIZES]:   # rather a little over the shore, or only for readers from the south and north, than tiny
            if p['sea'] and e > .018 * FIT: continue
            w, h = WIDE * e * G, TALL * e * G; W2, H2 = (w, h) if both else (h, w); k = (np.minimum(inside(Tf, cy, cx, h, w), inside(Tf, cy, cx, W2, H2)) > .985) & (np.minimum(inside(Th, cy, cx, h, w), inside(Th, cy, cx, W2, H2)) > own) & (cy > w / 2 + 6) & (cx > w / 2 + 6) & (cy < N.shape[0] - w / 2 - 6) & (cx < G - w / 2 - 6); c = some(np.c_[cy, cx][k], 260)
            if not len(c): continue
            for s_ in sc:   # two crossed boxes for the code; both must stay clear of the star and of the piece
                clear = lambda C, z, a, b: ((abs(C[:, 1] - z[1]) > (w + a) / 2) | (abs(C[:, 0] - z[0]) > (h + b) / 2)) & ((abs(C[:, 1] - z[1]) > (H2 + a) / 2) | (abs(C[:, 0] - z[0]) > (W2 + b) / 2)); C, Q = c, pc
                if s_ is not None: C = c[clear(c, s_, st, st)]; Q = pc[(abs(pc[:, 1] - s_[1]) > (pw + st) / 2) | (abs(pc[:, 0] - s_[0]) > (ph + st) / 2)]
                if not len(C) or not len(Q): continue
                for z in Q:
                    f = clear(C, z, pw, ph)
                    if not f.any(): continue
                    D = C[f]; g = np.minimum(np.hypot(*(D - z).T), .06 * G) * .35 - np.hypot(*(D - mid).T) * .25 + np.minimum(d[D[:, 0], D[:, 1]], 12) * .4; j = g.argmax(); v = g[j] + min(d[z[0], z[1]], 14) * .5 - np.hypot(*(z - mid)) * .15 + 14 * float(inside(Th, z[0], z[1], ph, pw)) - (0 if s_ is None else .35 * np.hypot(*(s_ - t)))
                    if best is None or v > best[0]: best = (v, D[j], z, s_, e, both)
            if best: break
        if not best: c = mid.round().astype(int); s_ = sc[0]; best = (0, c, pc[0], s_, 0, 0)
        _, c, z, s_, e, both = best; return dict(c=p['c'], a=c / G, u=z / G, s=None if s_ is None else s_ / G, e=e, both=both)
    for p in sorted((p for p in P if bool(p['sea']) == (docks is not None)), key=lambda p: (N == ix[p['c']]).sum()):
        m = N == ix[p['c']]; lab, n = nd.label(m)
        if n > 1: m = lab == 1 + np.argmax(nd.sum(m, lab, range(1, n + 1)))   # the largest part
        for hard, busy in ((1, taken | moored), (1, taken), (0, taken)) if p['sea'] else ((0, taken),):   # in a narrow sea a name may lie where a fleet docks now and then
            r = one(p, m, m & ~busy if p['sea'] else (m | wet) & ~busy, hard)
            if r and r['e']: break
        out[p['c']] = r; note(r)
    return out

# ---- stretch, look, stretch again
grow = np.ones(256); grow[[ix['ska'], ix['hel']]] = 1.9, 1.5  # two narrow seas
if FLOOR: grow[[ix[c] for c in ('ska', 'hel', 'adr', 'eng', 'bal', 'apu', 'alb', 'cly')]] = 2.2, 2.3, 1.8, 1.5, 1.3, 1.6, 1.5, 1.4   # full names in narrow seas, and beside them
for n in range(ROUNDS + 1):
    want = a0 * grow; pay = {ix[c]: v for c, v in PAY.items()} | {255: PAY_DEAD}; cut = (want.sum() - 100) / sum(a0[i] * v for i, v in pay.items())
    for i, v in pay.items(): want[i] = a0[i] * (1 - cut * v)
    F = flow(want); B = back(F); N = carry(B, 1)[2]; room = settle(N[::2, ::2], F); tight = [(c, r['e'] * (1 if r['both'] else .8)) for c, r in room.items() if r['e'] < GOOD or not r['both']]; print('round', n, 'ocean pays', round(cut * 100), '% | tight', len(tight), ' '.join(f'{c}{e * 1000:.0f}' for c, e in sorted(tight, key=lambda t: t[1])), flush=True)
    if n == ROUNDS or not tight: break
    for c, e in tight: i = ix[c]; grow[i] = min(MOST, grow[i] * min(1.3, max(1.06, (GOOD / max(e, .009)) ** 1.1)))

# ---- the pictures, at twice the size: borders as smooth as they were, then the same rounded tiles and light as house-source/calm.py
by, bx, N = carry(B, 2)
def vote(I, ids, s):
    best = np.full(I.shape, -1., np.float32); out = np.zeros(I.shape, int); box = nd.find_objects(I, 255); r = int(4 * s) + 1
    for i in ids:
        if box[i - 1] is None: continue
        y, x = box[i - 1]; w = slice(max(0, y.start - r), y.stop + r), slice(max(0, x.start - r), x.stop + r); g = nd.gaussian_filter((I[w] == i).astype(np.float32), s, mode='nearest'); k = g > best[w]; best[w][k] = g[k]; out[w][k] = i
    return out
ids = [int(i) for i in np.unique(N)]; land = nd.gaussian_filter((~sea[N]).astype(np.float32), 1.8) > .5; N = np.where(land, vote(N, [i for i in ids if not sea[i]], 2.), vote(N, [i for i in ids if sea[i]], 2.)); land = ~sea[N]
b = np.zeros(N.shape, bool); d1 = N[:, 1:] != N[:, :-1]; d0 = N[1:] != N[:-1]; b[:, 1:] |= d1; b[:, :-1] |= d1; b[1:] |= d0; b[:-1] |= d0
db = nd.gaussian_filter(nd.distance_transform_edt(~b) / 2, 1.6); dc = nd.gaussian_filter(np.where(land, nd.distance_transform_edt(land), -nd.distance_transform_edt(~land)) / 2, 1.4); D = np.stack([N, np.clip(db * 5, 0, 255), np.clip(dc * 4 + 128, 0, 255)], -1).astype(np.uint8)[::2, ::2]; Image.fromarray(D).save(O + '_data.png'); ID = D[..., 0].astype(int)
old = np.asarray(Image.open(S + '_height.png'), 'f4') / 255 * 60; hill = nd.gaussian_filter(np.clip((nd.map_coordinates(old, [by * old.shape[0] / H, bx * old.shape[1] / W], order=1, mode='nearest') - 11) / 22, 0, 1.3), 5); rnd = lambda x, w: np.sqrt(np.clip(1 - (1 - np.clip(x / w, 0, 1)) ** 2, 0, 1))
z = nd.gaussian_filter(np.where(land, rnd(dc, 9.) * 15 - (1 - rnd(db, 6.)) * 5.5 * (dc > 5) + hill * 20 * rnd(dc, 60.), rnd(db, 3.) - 1).astype(np.float32), 1.6); gy, gx = np.gradient(z, .5); L = np.array([-.72, -.50, .62]); L /= np.linalg.norm(L); sh = np.clip((-gx * L[0] - gy * L[1] + 1.35 * L[2]) / np.sqrt(gx * gx + gy * gy + 1.35 ** 2), 0, None) / L[2]
occ = np.clip((nd.zoom(nd.gaussian_filter(z[::4, ::4], 8), 4, order=1)[:z.shape[0], :z.shape[1]] - z) / 17., 0, 1) * .42 + np.clip((nd.gaussian_filter(z, 10, truncate=3) - z) / 8., 0, 1) * .25; Image.fromarray((np.clip((.42 + .58 * sh) * (1 - occ), 0, 1.6) / 1.6 * 255).astype(np.uint8)).save(O + '_shade.png')
hm = Image.fromarray((np.clip(z, 0, 60) / 60 * 255).astype(np.uint8)).resize((512, 512 * H // W), Image.LANCZOS); hm.save(O + '_height.png')
import fast_simplification as fs
f = (np.asarray(hm) / 255.) ** 2; hh, hw = f.shape   # the surface as few triangles, as in make.py
for _ in range(2): g = nd.convolve(np.pad(f, 1, mode='edge'), np.outer([1, 2, 1], [1, 2, 1]) / 16.)[1:-1, 1:-1]; g[[0, -1]] = f[[0, -1]]; g[:, [0, -1]] = f[:, [0, -1]]; f = g
nx = 300; nz = nx * hh // hw; u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1)); hv = nd.map_coordinates(f, [np.clip(v * hh - .5, 0, hh - 1), np.clip(u * hw - .5, 0, hw - 1)], order=1); a = np.arange((nx + 1) * nz).reshape(nz, nx + 1)[:, :-1].ravel()
V = np.stack([u.ravel(), v.ravel() * hh / hw, hv.ravel() * .042 / 3.4], -1).astype(np.float32); Q = np.concatenate([np.stack([a, a + nx + 1, a + 1], -1), np.stack([a + 1, a + nx + 1, a + nx + 2], -1)]); V, Q = fs.simplify(V, Q.astype(np.int32), 1 - 14000 / len(Q))
V = np.stack([V[:, 0], V[:, 1] * hw / hh, V[:, 2] * 3.4 / .042], -1); c = V[Q]; up = (c[:, 1, 0] - c[:, 0, 0]) * (c[:, 2, 1] - c[:, 0, 1]) - (c[:, 2, 0] - c[:, 0, 0]) * (c[:, 1, 1] - c[:, 0, 1]); Q[up > 0] = Q[up > 0][:, ::-1]; k = max(1., float(V[:, 2].max()))
json.dump({'k': k, 'v': base64.b64encode(np.clip(V * [1, 1, 1 / k] * 65535 + .5, 0, 65535).astype('<u2').tobytes()).decode(), 'i': base64.b64encode(Q.astype('<u2').tobytes()).decode()}, open(O + '_mesh.json', 'w'))

# ---- places on the finished picture: lands, then where fleets dock (as house-source/dock.py: along the land's own shore, clear of everything), then the seas
room = settle(ID[::2, ::2], F); block = np.zeros((H, W), np.float32); used = block.copy()
for c, r in room.items():
    e = (r['e'] or SIZES[-1]); WIDE, TALL = letters(c)
    for (y, x), h_, w_, v in [(r['a'], TALL * e, WIDE * e, 1), (r['a'], WIDE * e, TALL * e, 1), (r['u'], PIECE[1], PIECE[0], .8)] + ([(r['s'], STAR, STAR, 1)] if r['s'] is not None else []): w = slice(max(0, int((y - h_ / 2) * W)), int((y + h_ / 2) * W) + 1), slice(max(0, int((x - w_ / 2) * W)), int((x + w_ / 2) * W) + 1); block[w] = np.maximum(block[w], v)
aa, bb = .076 * 1.072 / 3.4 * W, .026 * 1.072 / 3.4 * W; g = np.mgrid[-26:27, -26:27]; wet = sea[ID]; docks = {}
for p in sorted((p for p in P if not p['sea']), key=lambda p: (ID == ix[p['c']]).sum()):
    m = ID == ix[p['c']]; d, (iy, jx) = nd.distance_transform_edt(~m, return_indices=True); t = np.bincount(ID[nd.binary_dilation(m, np.ones((3, 3))) & wet], minlength=256); far = p['c'] in ('kie', 'stp'); ok = wet & (d > bb * .9) & (d < (aa * 1.2 if far else bb * 1.6)) & np.isin(ID, np.flatnonzero(t >= 8))
    if p['c'] in HARBOUR: ok &= np.isin(ID, [ix[c] for c in HARBOUR[p['c']]])
    c = np.argwhere(ok); best = None; r = room[p['c']]; ref = [np.array(v)[::-1] * W for v in (r['s'], r['u']) if v is not None]
    if len(c) < 12: continue
    for y, x in c[::max(1, len(c) // 450)]:
        if not (27 < x < W - 27 and 27 < y < H - 27): continue
        n = np.array([jx[y, x] - x, iy[y, x] - y], float); n /= np.hypot(*n) + 1e-6; w = slice(y - 26, y + 27), slice(x - 26, x + 27); Lw, Mw, Bw, Uw = ~wet[w], m[w], block[w], used[w]
        for da in np.radians([-30, -15, 0, 15, 30] + ([-90, -60, 60, 90] if far else [])):
            t = np.arctan2(n[1], n[0]) + da; al = g[1] * -np.sin(t) + g[0] * np.cos(t); ac = g[1] * np.cos(t) + g[0] * np.sin(t); e = (al / aa) ** 2 + (ac / bb) ** 2 < 1; s = (abs(al) < aa * .6) & (ac > bb) & (ac < bb + 5)
            v = .02 * max(0, d[y, x] - bb * 1.15) + 3.2 * Lw[e].mean() + 2.4 * Bw[e].mean() + 5 * Uw[e].mean() - 2 * (Mw[s]).mean() + 1.5 * (Lw & ~Mw)[s].mean() + .0042 * min(np.hypot(x - R[0], y - R[1]) for R in ref) + .1 * abs(da)
            if best is None or v < best[0]: best = (v, x, y, t)
    _, x, y, t = best; w = slice(y - 26, y + 27), slice(x - 26, x + 27); al = g[1] * -np.sin(t) + g[0] * np.cos(t); ac = g[1] * np.cos(t) + g[0] * np.sin(t); used[w] = np.maximum(used[w], (al / aa / 1.1) ** 2 + (ac / bb / 1.4) ** 2 < 1); docks[p['c']] = [round(x / W, 4), round(y / H, 4), round(float(t), 3)]
room |= settle(ID[::2, ::2], F, docks, room); pos = lambda v: [round(float(v[1]), 4), round(float(v[0] * W / H), 4)]; size = np.bincount(N.ravel(), minlength=256); a1 = share(ID)
for p in P:
    r = room[p['c']]; x, y = to(F, *p['l'][:2]); p['l'][:2] = [round(x / W, 4), round(y / H, 4)]; p['u'] = pos(r['u']); p['a'] = pos(r['a']) + [r['e'] or SIZES[-1]]; p['area'] = int(size[ix[p['c']]])
    if 's' in p: p['s'] = pos(r['s'])
json.dump(meta | {'docks': docks}, open(O + '.json', 'w'), separators=(',', ':'), ensure_ascii=False)

# ---- who touches whom
def pairs(A): return {frozenset((int(i), int(j))) for u, v in ((A[1:], A[:-1]), (A[:, 1:], A[:, :-1])) for i, j in np.unique(np.c_[u[u != v], v[u != v]], axis=0) if 255 not in (i, j)}
say = lambda s: sorted('-'.join(sorted(P[i - 1]['c'] for i in w)) for w in s); A, C = pairs(I), pairs(ID); print('touching', len(C), '| lost', say(A - C), '| new', say(C - A)); rules = ROOT / 'maps-local/standard.pmap'
if rules.exists():
    want = {frozenset((ix[a], ix[t.split('/')[0]])) for l in open(rules) if re.match(r'(army|fleet) ', l) for k, *ts in [l.split()[1:]] for a in [k.strip(':').split('/')[0]] for t in ts}; print('in the rules', len(want), '| missing on the map', say(want - C), '| only on the map', say(C - want))
grown = sorted(((a1[ix[p['c']]] / a0[ix[p['c']]], p['c']) for p in P), reverse=True); print('grown:', ' '.join(f'{c}{v:.2f}' for v, c in grown)); print('letters:', ' '.join(f"{p['c']}{p['a'][2] * 1000:.1f}" for p in sorted(P, key=lambda p: p['a'][2])), '| from two sides only', [c for c, r in room.items() if r['e'] and not r['both']], '| no room', [c for c, r in room.items() if not r['e']], '| harbours', len(docks))
