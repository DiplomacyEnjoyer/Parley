"""The flat map: borders as lines, from the table board's own id picture, with a place for every name, star and
piece. Shapes are the true ones; only empty ocean at the edges is trimmed.
    python3 flat.py calm europe .068 0 1 .932         the board, the name of the result, and what to keep (left, top, right, bottom)
    python3 flat.py calm_italy italy 0 0 1 1
    python3 flat.py calm_ancmed ancmed 0 0 1 1       a board made by make.py: its own settings (FLAT, POWERS) stand in <name>.py
Writes web/Parley.Web/wwwroot/villa/flat_<name>.json. (Optional last number: how far to make crowded lands bigger, by the
flow-based cartogram of Gastner, Seguy and More, 2018. The owner chose the true shapes on 2026-12-28.)"""
import sys, json, importlib, numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd, fft
SRC, NAME, CUT = sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3:7]]; POW = float(sys.argv[7]) if len(sys.argv) > 7 else 0; ROOT = Path(__file__).resolve().parents[3]; HERE = ROOT / 'mockups/worlds'; OUT = ROOT / 'web/Parley.Web/wwwroot/villa'
meta = json.load(open(f'{HERE}/{SRC}.json')); P = meta['prov']
# What is special about a board. short: names written shorter than in the rules; coasts: for a space with two, the seas each looks on; box: the size of a center's marker
SET = {'europe': dict(short={'mao': 'Mid-Atlantic\nOcean', 'nao': 'North Atlantic\nOcean', 'eas': 'Eastern\nMediterranean', 'wes': 'Western\nMediterranean'}, coasts={'spa': {'nc': ['mao'], 'sc': ['lyo', 'wes']}, 'bul': {'ec': ['bla'], 'sc': ['aeg']}, 'stp': {'nc': ['bar'], 'sc': ['bot']}}), 'italy': dict(box=(2.6, 3.1))}
BOARD = NAME.removesuffix('_far'); FAR = NAME != BOARD  # <board>_far: the same map for a big wall map that is read from across a hall, with larger lettering
SET = SET[BOARD] if BOARD in SET else importlib.import_module(BOARD).FLAT
if FAR: SET = {**SET, 'letters': (24, 22, 20.5), 'codes': (24, 22), 'scales': (1, .88), **({'names': {'hel': (388, 411), 'kie': (424, 468), 'lvp': (243, 389), 'edi': (293, 381)}} if BOARD == 'europe' else {})}
FULL = 8 < len(sys.argv) and int(sys.argv[8]) + 1  # FULL: this run draws one of the board's windows (see `windows` below)
if FULL: WIN = SET['windows'][FULL - 1]; CUT = WIN['of']; SET = {**SET, **WIN['set']}
# a table with enlarged windows also keeps the picture without them
pic = np.array(Image.open(f'{HERE}/{SRC}_data.png')); own_ = Path(f'{HERE}/{SRC}_plain.png'); pic = np.array(Image.open(own_)) if own_.exists() else pic; ids = pic[..., 0].astype(int); OUT_SEA, pool = 254, {}  # 254 is water nobody sails on, 255 land nobody plays on
if meta.get('own'):  # water that belongs to a land space is drawn as water, so it is a shape of its own until everything has its place
    for i in np.unique(ids):
        if i <= len(P) and not P[i - 1]['sea'] and (k := (ids == i) & (pic[..., 2] < 128)).sum() > 4000: pool[200 + len(pool)] = int(i); ids[k] = 199 + len(pool)
back = np.arange(256); back[list(pool)] = list(pool.values()); step = 1 if FULL else max(1, ids.shape[1] // 1024); whole = ids[::4, ::4]; ids = ids[::step, ::step]
h, w = ids.shape; ids = ids[int(CUT[1] * h):round(CUT[3] * h), int(CUT[0] * w):round(CUT[2] * w)]; H, W = ids.shape

def tidy(a):  # drop crumbs: every space keeps its parts of a decent size, the rest goes to whoever is next to it
    bad = np.zeros(a.shape, bool)
    for i in np.unique(a):
        l, n = nd.label(a == i); s = nd.sum(a == i, l, range(1, n + 1)); bad |= np.isin(l, 1 + np.flatnonzero(s < max(60, .02 * s.max())))
    j = nd.distance_transform_edt(bad, return_distances=False, return_indices=True); return a[tuple(j)]
def blurpick(a, s):  # round the corners a little
    best = np.full(a.shape, -1.); out = a.copy()
    for i in np.unique(a):
        ys, xs = np.nonzero(a == i); y0, y1, x0, x1 = max(0, ys.min() - 12), ys.max() + 13, max(0, xs.min() - 12), xs.max() + 13
        g = nd.gaussian_filter((a[y0:y1, x0:x1] == i).astype(float), s, mode='nearest'); b = best[y0:y1, x0:x1]; m = g > b; b[m] = g[m]; out[y0:y1, x0:x1][m] = i
    return out
if FULL: q = 1000 // W + 1 if W < 700 else 1; ids = ids.repeat(q, 0).repeat(q, 1); H, W = ids.shape
# windows: a crowded part drawn again, larger, on empty ocean. `of`: which part (left, top, right, bottom, as parts of the board), `at`: left, top and width of the window on the map, `set`: settings of its own
def within(o): h, w = whole.shape; a = whole[int(o[1] * h):round(o[3] * h), int(o[0] * w):round(o[2] * w)]; return {i for i in range(1, len(P) + 1) if (a == i).sum() > .62 * (whole == i).sum() > 0}
AWAY = set().union(*[within(o['of']) for o in SET['windows']]) if SET.get('windows') and not FULL else set(range(1, len(P) + 1)) - within(CUT) if FULL else set()  # spaces whose name, piece and center are not written here
ids = tidy(ids); isl = lambda i: i == 255 or i <= len(P) and not P[i - 1]['sea']

if POW:
    area = np.bincount(ids.ravel(), minlength=256).astype(float); want = area.copy(); f = W * H
    for i in np.unique(ids):
        if i == 255: continue
        p = P[i - 1]; want[i] = (area[i] / f) ** (1 - POW) * (1.0 if p['sea'] else 1.35 if p.get('s') else 1.05)
    ln = [i for i in np.unique(ids) if i != 255 and not P[i - 1]['sea']]; low = np.median(want[ln]); want[ln] = np.maximum(want[ln], low * np.array([1.1 if P[i - 1].get('s') else .9 for i in ln]))  # nobody is left too small to touch
    lab, n = nd.label(ids == 255); part = nd.sum(ids == 255, lab, range(1, n + 1)); dead = np.zeros(n + 1); dead[1:] = [(s / f) ** (1 - POW) * .28 for s in part]
    rho = np.where(ids == 255, dead[lab] / np.r_[1, part][lab], (want / np.maximum(area, 1))[ids]); rho /= rho.mean()
    q = 4; R = nd.gaussian_filter(rho, 9, mode='nearest')[::q, ::q]; h, w = R.shape; d = R - R.mean()
    ky = 2 * np.cos(np.pi * np.arange(h) / h) - 2; kx = 2 * np.cos(np.pi * np.arange(w) / w) - 2; k = ky[:, None] + kx; k[0, 0] = 1
    phi = fft.dctn(d, type=2) / k; phi[0, 0] = 0; phi = fft.idctn(phi, type=2); gy, gx = np.gradient(phi); gx[:, [0, -1]] = 0; gy[[0, -1]] = 0  # flux out of the dense places
    Y, X = np.mgrid[0:h, 0:w].astype(float); y, x = Y.copy(), X.copy(); N = 80  # where each point of the old map goes
    at = lambda g, y, x: nd.map_coordinates(g, [y, x], order=1, mode='nearest')
    for s in range(N):
        def vel(y, x, t): r = (1 - t) * at(R, y, x) + t * R.mean(); return at(gy, y, x) / r, at(gx, y, x) / r
        a, b = vel(y, x, s / N); a, b = vel(y + a / N / 2, x + b / N / 2, (s + .5) / N); y = np.clip(y + a / N, 0, h - 1); x = np.clip(x + b / N, 0, w - 1)
    # the way back, for looking up the picture: scatter and interpolate
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    pts = np.c_[y.ravel(), x.ravel()]; val = np.c_[Y.ravel(), X.ravel()]; T = np.mgrid[0:h, 0:w].reshape(2, -1).T
    back = LinearNDInterpolator(pts, val)(T); hole = np.isnan(back[:, 0]); back[hole] = NearestNDInterpolator(pts, val)(T[hole]); back = back.reshape(h, w, 2)
    yy, xx = np.mgrid[0:H, 0:W] / q; by, bx = (nd.map_coordinates(back[..., i], [yy, xx], order=1, mode='nearest') * q for i in (0, 1))
    ids = tidy(ids[np.clip(by.round().astype(int), 0, H - 1), np.clip(bx.round().astype(int), 0, W - 1)])
def pairs(a):  # which spaces touch, and where
    out = {}
    for u, v, dy, dx in ((a[1:], a[:-1], 1, 0), (a[:, 1:], a[:, :-1], 0, 1)):
        for y, x in zip(*np.nonzero(u != v)): out.setdefault(frozenset((int(u[y, x]), int(v[y, x]))), []).append((y, x))
    return out
real = pairs(ids); keep = np.zeros(ids.shape, bool); soft_ids = [tidy(blurpick(ids, s)) for s in (3.2, 1.6, .8)] + [ids]; level = np.zeros(ids.shape, int)
for r in range(12):  # rounding may never make neighbours of strangers, nor part neighbours: there the corners stay as they are
    new = np.choose(level, soft_ids); now = pairs(new); wrong = [(p, (now if p in now else real)[p]) for p in set(now) ^ set(real)]
    if not wrong: break
    near = np.zeros(ids.shape, bool)
    for _, spots_ in wrong:
        for y, x in spots_: near[y, x] = True
    level[nd.binary_dilation(near, iterations=8 + 2 * r)] += 1; level = np.minimum(level, 3)
ids = new; print('rounds', r, 'neighbours still wrong', [sorted(P[back[i] - 1]['c'] if 0 < i < 254 else '-' for i in p) for p, _ in wrong])
A = np.bincount(ids.ravel(), minlength=256) / W / H * 48 * 48 * H / W
print('smallest land, square cm on a 48 cm map:', sorted((round(float(A[i + 1]), 1), p['c']) for i, p in enumerate(P) if not p['sea'])[:12]); print('smallest sea', sorted((round(float(A[i + 1]), 1), p['c']) for i, p in enumerate(P) if p['sea'])[:6], 'largest', sorted((round(float(A[i + 1]), 1), p['c']) for i, p in enumerate(P))[-5:])

# ---- borders as lines: walk along the cracks between the spaces, from one meeting point to the next
ids = np.where((ids == 0), 255, ids)
pad = np.pad(ids, 1, constant_values=0); V = {}
def link(a, b, l, r): V.setdefault(a, []).append((b, l, r)); V.setdefault(b, []).append((a, r, l))
for y, x in zip(*np.nonzero(pad[:, 1:] != pad[:, :-1])): link((x, y - 1), (x, y), int(pad[y, x]), int(pad[y, x + 1]))
for y, x in zip(*np.nonzero(pad[1:] != pad[:-1])): link((x - 1, y), (x, y), int(pad[y + 1, x]), int(pad[y, x]))
corner = {(0, 0), (W, 0), (0, H), (W, H)}; knot = {v for v, e in V.items() if len(e) != 2} | (corner & set(V)); used = set(); arcs = []
def walk(v, e):
    line = [v]; p = v; b, l, r = e
    while True:
        used.add((p, b)); used.add((b, p)); line.append(b)
        if b in knot or b == line[0]: return line, l, r
        n = next(q for q in V[b] if q[0] != p); p, (b, _, _) = b, n
for v in list(knot) + list(V):
    for e in V[v]:
        if (v, e[0]) not in used: arcs.append(walk(v, e))
def thin(p, eps):  # Douglas and Peucker
    if len(p) < 3: return p
    a, b = p[0], p[-1]; d = b - a; L = np.hypot(*d); q = p[1:-1] - a; e = np.abs(d[0] * q[:, 1] - d[1] * q[:, 0]) / L if L else np.hypot(*q.T); i = int(e.argmax()) + 1
    return np.array([a, b]) if e[i - 1] <= eps else np.vstack([thin(p[:i + 1], eps)[:-1], thin(p[i:], eps)])
def soft(p):
    p = p.astype(float); 
    if len(p) > 7: q = p.copy(); r = nd.gaussian_filter1d(p, 2.6, axis=0, mode='nearest'); q[1:-1] = r[1:-1]; p = q
    return thin(p, .35)
k = 1000 / W; lines = []
for line, l, r in arcs:
    p = np.array(line); ring = tuple(line[0]) == tuple(line[-1])
    if ring: j = len(p) // 2; p = np.vstack([soft(p[:j + 1])[:-1], soft(p[j:])])
    else: p = soft(p)
    kind = 'edge' if 0 in (l, r) else 'sea' if not isl(l) and not isl(r) else 'land' if isl(l) and isl(r) else 'coast'; lines.append((p * k, l, r, kind))
def rings(i):
    segs = [(n + 1, a) for n, (a, l, r, _) in enumerate(lines) if l == i] + [(-n - 1, a[::-1]) for n, (a, l, r, _) in enumerate(lines) if r == i]; out = []
    while segs:
        ch = [segs.pop()]
        while tuple(ch[0][1][0]) != tuple(ch[-1][1][-1]):
            e = tuple(ch[-1][1][-1]); j = next(j for j, s in enumerate(segs) if tuple(s[1][0]) == e); ch.append(segs.pop(j))
        out.append([c[0] for c in ch])
    return out

# ---- a place for everything: the piece, the center's star, the name; nothing on top of anything else
from PIL import ImageFont
SH = 1000 * H / W; PW, SR = SET.get('size', (41, 11.5)); SW, SV = (SR * v for v in SET.get('box', (2, 2))); UW, UH = PW * 1.18, PW * .92; FONT = ImageFont.truetype(str(OUT / 'fonts/barlow-semi-condensed-latin-600-normal.woff2'), 200); rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:int(SH) + 1, 0:1001]; S1 = ids[np.clip((yy / k).astype(int), 0, H - 1), np.clip((xx / k).astype(int), 0, W - 1)]
seas = np.array([1] + [0 if isl(i) else 1 for i in range(1, 256)]); wet = seas[S1] == 1; S1 = back[S1]; num = {p['c']: i for i, p in enumerate(P, 1)}; total = lambda m: np.pad(np.cumsum(np.cumsum(m, 0), 1), ((1, 0), (1, 0))); Iw = total(wet)
size = lambda t, s: (max(FONT.getlength(q) for q in t) / 200 * s + 2, len(t) * s * .92)
def cover(I, x, y, w, h):  # how much of a box lies in the space
    a = lambda v, m: np.clip(np.round(v).astype(int), 0, m); X0, X1, Y0, Y1 = a(x - w / 2, 1000), a(x + w / 2, 1000), a(y - h / 2, S1.shape[0]), a(y + h / 2, S1.shape[0]); return (I[Y1, X1] - I[Y0, X1] - I[Y1, X0] + I[Y0, X0]) / (w * h)
def lap(a, b, gap=3): return np.clip((a[2] + b[2]) / 2 + gap - np.abs(a[0] - b[0]), 0, None) * np.clip((a[3] + b[3]) / 2 + gap - np.abs(a[1] - b[1]), 0, None)
SHORT = SET.get('short', {}) | ({p['c']: p['t'] for p in P if p['sea']} if meta.get('own') else {}); SHORT = {k: v for k, v in SHORT.items() if v != k.upper()}; LETTERS, CODES = SET.get('letters', (18.5, 17, 15.5, 14.5)), SET.get('codes', (16.5, 14.5))
def names(p):
    n = SHORT.get(p['c'], p['n']); full = n.split('\n'); w = n.replace('\n', ' ').split(' '); two = [' '.join(w[:-1]), w[-1]] if len(w) > 1 else w; opts = []
    for s in LETTERS: opts += [(full, s), (two, s)]
    return [o for i, o in enumerate(opts) if o not in opts[:i]] + ([] if FAR and len(n) < 7 and not p['sea'] else [([p['c'].upper()], s) for s in CODES])
for o in SET.get('windows', []) if not FULL else []:  # nothing is put below a window
    x, y, w = o['at']; f = o['of']; hh = w * (f[3] - f[1]) / (f[2] - f[0]) * H / W * (CUT[2] - CUT[0]) / (CUT[3] - CUT[1]); o['h'] = hh; S1[max(0, int(y * 1000) - 6):int((y + hh) * 1000) + 7, max(0, int(x * 1000) - 6):int((x + w) * 1000) + 7] = 0
boxes = []; room = np.bincount(S1.ravel(), minlength=256); spots = {}; mids = {}
for i in sorted(range(1, len(P) + 1), key=lambda i: (P[i - 1]['sea'], room[i])):  # the small lands choose first, the seas last
    p = P[i - 1]; m = S1 == i
    if i in AWAY:
        ys, xs = np.nonzero(m); q = [float(xs.mean()), float(ys.mean())] if len(xs) else [-99., -99.]; mids[i] = q; spots[i] = (0, q, q if p.get('s') else None, [*q, 9., [p['c'].upper()]], 1); continue
    lb, nn = nd.label(m); m = lb == 1 + int(np.argmax(nd.sum(m, lb, range(1, nn + 1)))); I = total(m); ys, xs = np.nonzero(m); best = None; mid_ = xs.mean(), ys.mean(); star = bool(p.get('s')); sea = p['sea']; fits = I + .8 * Iw if not sea else I; tiny = p['c'] in SET.get('islands', ()); Is = I + .9 * Iw if tiny else I  # a name may run out over the water, not over a neighbour
    for z in (SET.get('scales', (1, .88, .78)) if room[i] < 9000 and not sea else (1,)):
        for rank, (t, s) in enumerate(names(p)):
            tw, th = size(t, s); M = 9000; at = None; uw, uh, sr = UW * z, UH * z, SR * max(z, .85)
            for wide in (None, 22, 8, 3):  # throw everything anywhere in the space, then settle it
                pts = [np.stack([xs[j], ys[j]], 1).astype(float) for j in rng.integers(0, len(xs), (3, M))] if at is None else [np.vstack([q, q + rng.normal(0, wide, (M // 2, 2)) * (rng.random((M // 2, 1)) < .7)]) for q in at]
                box3 = lambda q, w, h: (np.clip(q[:, 0], w / 2 + 4, 996 - w / 2), np.clip(q[:, 1], h / 2 + 4, SH - 4 - h / 2), w, h); u, l, st = box3(pts[0], uw, uh), box3(pts[1], tw, th), box3(pts[2], SW * sr / SR, SV * sr / SR)
                grow = lambda q, g: (q[0], q[1], q[2] + g, q[3] + g); out_ = lambda q, f, I=I: f * (1 - cover(I, *q)) + f * .2 * (1 - cover(I, *grow(q, 10)))
                mine = lambda q: 60 * ~m[np.clip(q[1], 0, SH - 1).astype(int), np.clip(q[0], 0, 999).astype(int)]; other = lambda q, f: sum((f * lap(q, b, 1) for b in boxes), 0)
                cost = out_(u, 90, Is) + out_(l, 150, fits) + .14 * lap(u, l) + .008 * np.hypot(u[0] - l[0], u[1] + uh - l[1]) + mine(u) * (.1 if tiny else 1) + .3 * mine(l) + 260 * np.clip(.3 - cover(I, *l), 0, 1) + other(l, .12) + other(u, .10)
                if star: cost = cost + (.15 if tiny else 2) * mine(st) + out_(st, 150, Is) + (.12 * np.hypot(st[0] - mid_[0], st[1] - mid_[1]) if tiny else 0) + .25 * lap(u, st) + .25 * lap(l, st) + .008 * np.hypot(st[0] - u[0], st[1] - u[1]) + other(st, .2)
                j = int(cost.argmin()); at = [q[j] for q in pts]
            cst = cost[j] + rank * .7 + (16 if t == [p['c'].upper()] else 0) + (1 - z) * 22
            if best is None or cst < best[0]: best = (cst, [float(u[0][j]), float(u[1][j])], [float(st[0][j]), float(st[1][j])] if star else None, [float(l[0][j]), float(l[1][j]), s, t], z)
    dt = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]; my, mx = np.unravel_index(int(dt.argmax()), dt.shape); mids[i] = [float(mx), float(my)]; spots[i] = best; boxes += [(*best[3][:2], *size(best[3][3], best[3][2])), (*best[1], UW * best[4], UH * best[4])] + ([(*best[2], SW, SV)] if star else [])
out = []
for i, p in enumerate(P, 1): b = spots[i]; out.append(dict(c=p['c'], n=p['n'], sea=int(p['sea']), u=b[1], m=mids[i], l=b[3], r=rings(i), cost=b[0], **({'away': 1} if i in AWAY else {}), **({'s': [b[2][0], b[2][1] + (SV - SR * 2) * .27]} if b[2] else {}), **({'z': b[4]} if b[4] < 1 else {}), **({'v': p['v']} if 'v' in p else {})))
# ---- fleets on a coast lie half in the water, clear of every name and star
box = []; [box.append((q['l'][0], q['l'][1], *size(q['l'][3], q['l'][2]), 1.0)) or box.append((*q['u'], UW, UH, 1.0 if q['sea'] else .5)) or ('s' in q and box.append((*q['s'], SW, SV, 1.3))) for q in out if 'away' not in q]
COAST = SET.get('coasts', {}); ports = []; place = lambda q: [(q[0] - CUT[0]) / (CUT[2] - CUT[0]) * 1000, (q[1] - CUT[1]) / (CUT[3] - CUT[1]) * SH]; mine_ = {v: n for n, v in pool.items()}
for i, q in enumerate(out, 1):
    if q['sea'] or 'away' in q: continue
    m = S1 == i; w, h = UW * q.get('z', 1), UH * q.get('z', 1); near = nd.distance_transform_edt(~m); own = np.pad(np.cumsum(np.cumsum(m, 0), 1), ((1, 0), (1, 0))); d = {}
    for co, to in COAST.get(q['c'], {'': None}).items():
        shore = (near > 0) & (near < 14) & wet & (np.isin(S1, [num[c] for c in to]) if to else True)
        if co == 'nc' and q['c'] == 'spa': shore &= yy < np.nonzero(m)[0].min() + 60
        if i in mine_: shore = m & wet
        ys, xs = np.nonzero(shore)
        if len(xs) < 6:  # no sea here: it lies on the river, where the table board has it
            if q['c'] in meta.get('docks', {}): d[co] = place(meta['docks'][q['c']]); ports.append((*d[co], w, h))
            continue
        x, y = xs.astype(float), ys.astype(float); in_ = cover(own, x, y, w, h); wt = cover(Iw, x, y, w, h); cost = 190 * np.clip(1 - in_ - wt, 0, 1) + 25 * np.abs(in_ - .35) + 40 * ((x < w / 2 + 3) | (x > 997 - w / 2) | (y < h / 2 + 3) | (y > SH - 3 - h / 2))
        for b in box: cost += b[4] * SET.get('clear', .10) * lap((x, y, w, h), b, 1)
        for b in ports: cost += .06 * lap((x, y, w, h), b, 2)
        j = int(cost.argmin()); d[co] = [float(x[j]), float(y[j])]; ports.append((x[j], y[j], w, h))
    if d: q['dock'] = d
for q in out:
    if 'away' not in q and q['c'] in SET.get('names', {}): q['l'] = [*SET['names'][q['c']], *q['l'][2:]]  # a name put by hand, in thousandths of the map's width
hid = {q['c']: sum(float(lap((*q['l'][:2], *size(q['l'][3], q['l'][2])), b, 0)) for b in stuff) / np.prod(size(q['l'][3], q['l'][2])) for q in out if 'away' not in q for stuff in [[(*o['s'], SR * 2, SR * 2) for o in out if 's' in o and 'away' not in o] + [(*d, UW * .9 * o.get('z', 1), UH * .8 * o.get('z', 1)) for o in out if 'away' not in o for d in [o['u'], *o.get('dock', {}).values()]]]}; print('names partly under a star or piece', {c: round(float(v), 2) for c, v in hid.items() if v > .08})
r1 = lambda v: {a: r1(b) for a, b in v.items()} if isinstance(v, dict) else [r1(a) for a in v] if isinstance(v, (list, tuple, np.ndarray)) else round(float(v), 1) if not isinstance(v, (str, int)) else v
bad = [(q['c'], round(q.pop('cost'), 1)) for q in out]; print('tightest', sorted(bad, key=lambda b: -b[1])[:14]); print('codes only', [q['c'] for q in out if q['l'][3] == [q['c'].upper()]])
extra = dict(colors={k: v['color'] for k, v in meta['powers'].items()}, out=rings(OUT_SEA), **{k: [[round(float(v), 1) for q in l for v in place(q)] for l in meta[k]] for k in ('links', 'rivers')}, corners=[[round(float(v), 1) for v in place(q)] for q in meta['corners']]) if meta.get('own') else {}
if not FULL and SET.get('windows'): extra['windows'] = [dict(name=o['name'], of=[round(float(v), 1) for a in ((o['of'][0], o['of'][1]), (o['of'][2], o['of'][3])) for v in place(a)], at=[round(v * 1000, 1) for v in (*o['at'], o['h'])]) for o in SET['windows']]
for n, i in pool.items(): out[i - 1]['w'] = rings(n)  # its water, below its land
json.dump(dict(name=BOARD, h=round(SH, 1), size=[PW, SR], lines=[[[round(float(v), 1) for v in a.ravel()], kd] for a, l, r, kd in lines], dead=rings(255), **extra, prov=[{a: (b if a in 'rw' else r1(b)) for a, b in q.items()} for q in out]), open(OUT / f'flat_{NAME}{"_" + WIN["name"] if FULL else ""}.json', 'w'), separators=(',', ':'))
