"""Step 2 of a new board: draws the villa's calm board from plan.py's result, finds room in every space for its name, a piece and its center,
says where fleets dock, and checks on the finished picture that the spaces that touch are the neighbours in the rules.
    python3 make.py ancmed <folder with <name>_plan.npz and dem.npy>      writes mockups/worlds/calm_<name>{.json,_data.png,_shade.png,_height.png,_mesh.json}
    python3 make.py ancmed <folder> names      only the names, pieces, centers and harbours again (seconds)
The looks (tiles with rounded edges, soft light) are those of house-source/calm.py and calm_italy.py."""
import sys, json, base64, importlib, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator
import plan as R
from plan import W, H, DRY, WET, touching, say
C = importlib.import_module(sys.argv[1]); SRC = Path(sys.argv[2]); HERE = R.ROOT / 'mockups/worlds'; OUT = str(HERE / f'calm_{C.NAME}')
P, want = R.rules(C); codes = sorted(P); ix = {c: i + 1 for i, c in enumerate(codes)}; F = R.Frame(C); q = np.load(SRC / f'{C.NAME}_plan.npz'); I, dry = q['N'].astype(int), q['land']
own = {c: 200 + i for i, c in enumerate(C.WATERS)}; back = np.arange(256)   # the water that belongs to a land space counts as a space of its own until the end
for c, n in own.items(): I[(I == ix[c]) & ~dry] = n; back[n] = ix[c]
sea = np.zeros(256, bool); sea[[ix[c] for c in codes if P[c]['sea']] + list(own.values()) + [WET]] = True; ids = [int(i) for i in np.unique(I)]

def vote(I, cands, sig):  # each point goes to whoever is strongest around it, which turns every border into a slow curve
    best = np.full(I.shape, -1., np.float32); who = np.zeros(I.shape, int); box = nd.find_objects(I, 255)
    for i in cands:
        if box[i - 1] is None: continue
        p = int(sig * 4) + 2; y, x = box[i - 1]; s = slice(max(0, y.start - p), y.stop + p), slice(max(0, x.start - p), x.stop + p); g = nd.gaussian_filter((I[s] == i).astype(np.float32), sig, mode='nearest', truncate=3.2); k = g > best[s]; best[s][k] = g[k]; who[s][k] = i
    return who
def refill(N, ok):  # empty cells go to the nearest neighbour, by land over land and by water over water
    lab = np.where(ok, N, 0).astype(np.int64); R.spread(np.ones(N.shape), ok, lab); N[ok & (N == 0)] = lab[ok & (N == 0)]
def tidy(N, least=700):  # no crumbs
    N = N.copy(); land = ~sea[N]; box = nd.find_objects(N, 255)
    for i in ids:
        if box[i - 1] is None or i in (DRY, WET): continue
        lb, m = nd.label(N[box[i - 1]] == i)
        if m > 1: s = nd.sum(lb > 0, lb, range(1, m + 1)); k = np.isin(lb, 1 + np.flatnonzero((s < least * (.12 if i in own.values() or i == ix.get('bal') else 1)) & (s < s.max()) | (nd.maximum(I[box[i - 1]] == i, lb, range(1, m + 1)) == 0))); N[box[i - 1]][k] = 0  # nor a sea that has leaked across a neck of land
    for cls in (True, False):
        k = (N == 0) & (land == cls)
        if k.any(): refill(N, land == cls)
    return N
def smooth(I, coast, line, wet):
    land = nd.gaussian_filter((~sea[I]).astype(np.float32), coast, mode='nearest') > .5
    for v in (True, False):
        lb, m = nd.label(land == v); s = nd.sum(land == v, lb, range(m + 1)); small = np.isin(lb, np.flatnonzero(s < 160)) & (land == v); land[small] = not v
    A, B = vote(I, [i for i in ids if not sea[i]], line), vote(I, [i for i in ids if sea[i]], wet); N = np.where(land, A, B)
    for cls in (True, False):
        k = (N == 0) & (land == cls)
        if k.any(): refill(N, land == cls)
    return N
check = lambda N, least=12: R.compare(C, back[N], codes, want, least)
def seam(N, a, b, r): N = back[N]; return (nd.distance_transform_edt(N != a) < r) & (nd.distance_transform_edt(N != b) < r)
WINS, FRAME = [], 5  # (what: left, top, right, bottom; where on the table), in pixels
for o in getattr(C, 'FLAT', {}).get('windows', []): a0, b0, a1, b1 = o['of']; f = o['at'][2] / (a1 - a0); x0, y0 = round(o['at'][0] * W), round(o['at'][1] * W); WINS.append(((a0 * W, b0 * H, a1 * W, b1 * H), (x0, y0, x0 + round(o['at'][2] * W), y0 + round((b1 - b0) * H * f))))
if 'names' in sys.argv: D = np.array(Image.open(OUT + '_data.png')); T = np.asarray(Image.open(OUT + '_shade.png')) / 255.  # only place names, pieces and harbours again
else:
    exact = tidy(I); fine = tidy(smooth(exact, 1.8, 2., 2.)); N = tidy(smooth(exact, 4., 7., 13.)); have, miss, extra = check(N); print('after smoothing: missing', say(miss, have), '| extra', say(extra, have))
    for go in range(9):  # where a slow curve closes a narrow meeting place, or opens a false one, follow the plan more closely
        if not miss and not extra: break
        for w in miss + extra: a, b = (ix[c] for c in w); src = fine if go < 5 else exact; k = seam(src if w in miss else N, a, b, 14 + 4 * go); N[k] = src[k]
        N = tidy(N); have, miss, extra = check(N); print('repair', go + 1, 'missing', say(miss, have), '| extra', say(extra, have))
    for w in extra: y, x = np.argwhere(seam(N, *(ix[c] for c in w), 1.6))[0]; print('false meeting', say([w]), 'at', *np.round(F.back(x, y), 2))
    assert not miss and not extra, 'move some places in the definition'

    # ---- the finished picture, at twice the size
    big = N.repeat(2, 0).repeat(2, 1); land = nd.gaussian_filter((~sea[big]).astype(np.float32), 2.6) > .5; N4 = np.where(land, vote(big, [i for i in ids if not sea[i]], 2.6), vote(big, [i for i in ids if sea[i]], 2.6)); k = N4 == 0
    if k.any(): j = nd.distance_transform_edt(k, return_distances=False, return_indices=True); N4 = N4[tuple(j)]; land = ~sea[N4]
    N4 = back[N4]; low_ = np.zeros(N4.shape, bool); bd = np.zeros(N4.shape, bool); d1 = N4[:, 1:] != N4[:, :-1]; d0 = N4[1:] != N4[:-1]; bd[:, 1:] |= d1; bd[:, :-1] |= d1; bd[1:] |= d0; bd[:-1] |= d0
    db = nd.gaussian_filter(nd.distance_transform_edt(~bd) / 2, 1.6); dc = nd.gaussian_filter(np.where(land, nd.distance_transform_edt(land), -nd.distance_transform_edt(~land)) / 2, 2.); D = np.stack([N4, np.clip(db * 5, 0, 255), np.clip(dc * 4 + 128, 0, 255)], -1).astype(np.uint8)[::2, ::2]
    Image.fromarray(D).save(OUT + '_data.png'); have, miss, extra = R.compare(C, D[..., 0], codes, want, 5); print('the saved picture:', len(want), 'pairs in the rules, missing', say(miss, have), '| extra', say(extra, have), '| narrowest', sorted((t, '-'.join(sorted(w))) for w, t in have.items())[:6]); assert not miss and not extra

    if WINS:  # the crowded parts again, larger, on empty ocean: the same places on the table as on the flat map
        Image.fromarray(D).save(OUT + '_plain.png')
        for (a0, b0, a1, b1), (x0, y0, x1, y1) in WINS:
            f = (x1 - x0) / (a1 - a0); w2 = slice(y0 * 2, y1 * 2), slice(x0 * 2, x1 * 2); yy, xx = np.mgrid[0:(y1 - y0) * 2, 0:(x1 - x0) * 2] / f; at_ = np.minimum((yy + b0 * 2).astype(int), H * 2 - 1), np.minimum((xx + a0 * 2).astype(int), W * 2 - 1)
            M = N4[at_]; M = np.where(land[at_], vote(M, [i for i in ids if not sea[i]], 2.6 * f), vote(M, [i for i in ids if sea[i]], 2.6 * f)); e = FRAME * 2; M[:e] = M[-e:] = DRY; M[:, :e] = M[:, -e:] = DRY; N4[w2] = M; land[w2] = ~sea[M]; low_[w2] = True
        bd[:] = False; d1 = N4[:, 1:] != N4[:, :-1]; d0 = N4[1:] != N4[:-1]; bd[:, 1:] |= d1; bd[:, :-1] |= d1; bd[1:] |= d0; bd[:-1] |= d0
        db = nd.gaussian_filter(nd.distance_transform_edt(~bd) / 2, 1.6); dc = nd.gaussian_filter(np.where(land, nd.distance_transform_edt(land), -nd.distance_transform_edt(~land)) / 2, 2.); D = np.stack([N4, np.clip(db * 5, 0, 255), np.clip(dc * 4 + 128, 0, 255)], -1).astype(np.uint8)[::2, ::2]; Image.fromarray(D).save(OUT + '_data.png')

    TOP, _, LEFT, _ = getattr(C, 'DEM', (82, 5, -60, 80))  # the piece of the world in dem.npy
    lo, la = F.back(*np.meshgrid(np.arange(W // 2) * 2 + 1., np.arange(H // 2) * 2 + 1.)); E = nd.map_coordinates(np.asarray(np.load(SRC / 'dem.npy', mmap_mode='r'), 'f4'), [(TOP - la) * 60 - .5, (lo - LEFT) * 60 - .5], order=1, mode='nearest')
    h = np.clip(nd.gaussian_filter(np.maximum(E, 0), 1.5) / 3400, 0, 1.25) ** .72; h = np.array(Image.fromarray(nd.gaussian_filter(h, 4.5).astype(np.float32)).resize((W * 2, H * 2), Image.BICUBIC)); h /= np.percentile(h[::4, ::4][land[::4, ::4]], 99.5); h[low_] *= 0  # the windows are flat, like a drawing laid on the sea
    def rnd(x, w): t = np.clip(x / w, 0, 1); return np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
    z = np.where(land, rnd(dc, 9.) * 15 - (1 - rnd(db, 6.)) * 5.5 * (dc > 5) + np.clip(h, 0, 1.3) * 20 * rnd(dc, 60.), rnd(db, 3.) - 1); z = nd.gaussian_filter(z.astype(np.float32), 1.6)
    gy, gx = np.gradient(z, .5); L = np.array([-.72, -.50, .62]); L /= np.linalg.norm(L); sh = np.clip((-gx * L[0] - gy * L[1] + 1.35 * L[2]) / np.sqrt(gx * gx + gy * gy + 1.35 ** 2), 0, None) / L[2]
    occ = np.clip((nd.zoom(nd.gaussian_filter(z[::4, ::4], 8), 4, order=1) - z) / 17., 0, 1) * .42 + np.clip((nd.gaussian_filter(z, 10, truncate=3) - z) / 8., 0, 1) * .25; T = np.clip((.42 + .58 * sh) * (1 - occ), 0, 1.6) / 1.6
    Image.fromarray((T * 255).astype(np.uint8)).save(OUT + '_shade.png'); hm = Image.fromarray((np.clip(z, 0, 60) / 60 * 255).astype(np.uint8)).resize((512, 512 * H // W), Image.LANCZOS); hm.save(OUT + '_height.png')

    # ---- the surface as few triangles: a fine grid, thinned out where the tiles are flat
    import fast_simplification as fs
    f = (np.asarray(hm) / 255.) ** 2; hh, hw = f.shape
    for _ in range(2): G = np.pad(f, 1, mode='edge'); g = nd.convolve(G, np.outer([1, 2, 1], [1, 2, 1]) / 16.)[1:-1, 1:-1]; g[[0, -1]] = f[[0, -1]]; g[:, [0, -1]] = f[:, [0, -1]]; f = g
    nx = 300; nz = nx * hh // hw; u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1)); hv = nd.map_coordinates(f, [np.clip(v * hh - .5, 0, hh - 1), np.clip(u * hw - .5, 0, hw - 1)], order=1); a = np.arange((nx + 1) * nz).reshape(nz, nx + 1)[:, :-1].ravel()
    V = np.stack([u.ravel(), v.ravel() * hh / hw, hv.ravel() * .042 / 3.4], -1).astype(np.float32); Q = np.concatenate([np.stack([a, a + nx + 1, a + 1], -1), np.stack([a + 1, a + nx + 1, a + nx + 2], -1)]); V, Q = fs.simplify(V, Q.astype(np.int32), 1 - 14000 / len(Q))
    V = np.stack([V[:, 0], V[:, 1] * hw / hh, V[:, 2] * 3.4 / .042], -1); c = V[Q]; up = (c[:, 1, 0] - c[:, 0, 0]) * (c[:, 2, 1] - c[:, 0, 1]) - (c[:, 2, 0] - c[:, 0, 0]) * (c[:, 1, 1] - c[:, 0, 1]); Q[up > 0] = Q[up > 0][:, ::-1]; k = max(1., float(V[:, 2].max())); print('surface:', len(Q), 'triangles, edges', V.min(0).round(4), V.max(0).round(4))
    json.dump({'k': k, 'v': base64.b64encode(np.clip(V * [1, 1, 1 / k] * 65535 + .5, 0, 65535).astype('<u2').tobytes()).decode(), 'i': base64.b64encode(Q.astype('<u2').tobytes()).decode()}, open(OUT + '_mesh.json', 'w'))

# ---- room for a name, a piece and a center: three boxes that do not touch each other. Units: board widths.
# They may reach out over open water, as on any printed map, but never over a neighbour, and a piece and a center stand on their own land.
PIECE, MARK = getattr(C, 'PIECE', 1.45), getattr(C, 'MARK', 1); G = D[::4, ::4, 0]; wet = D[::4, ::4, 2] < 128; gh, gw = G.shape; plain = np.array(Image.open(OUT + '_plain.png'))[::4, ::4, 0] if WINS else G; only = {}  # only: the spaces written in a window, and where
for (a0, b0, a1, b1), (x0, y0, x1, y1) in WINS:
    a = plain[int(b0 / 4):round(b1 / 4), int(a0 / 4):round(a1 / 4)]; only |= {i: (slice(y0 // 4 + 2, y1 // 4 - 1), slice(x0 // 4 + 2, x1 // 4 - 1)) for i in range(1, len(codes) + 1) if (a == i).sum() > .62 * (plain == i).sum()}
AREA = np.ones(G.shape, bool)
for _, (x0, y0, x1, y1) in WINS: AREA[y0 // 4 - 3:y1 // 4 + 4, x0 // 4 - 3:x1 // 4 + 4] = False
def spot_(i):  # where this space may have its name, piece and center: in its window, or anywhere but in the windows
    if i not in only: return AREA
    m = np.zeros(G.shape, bool); m[only[i]] = True; return m
rng = np.random.default_rng(3); prov = {}; low = []; taken = np.zeros(G.shape, bool); count = lambda m: np.pad(np.cumsum(np.cumsum(m, 0), 1), ((1, 0), (1, 0))); QW, QH, QC = .026 * PIECE + .006, .0165 * PIECE + .005, .0204 * MARK
def there(i, x, y):  # the same place in the window
    for (a0, b0, a1, b1), (x0, y0, x1, y1) in WINS:
        if i in only and only[i][0].start == y0 // 4 + 2 and only[i][1].start == x0 // 4 + 2: f = (x1 - x0) / (a1 - a0); return x0 + (x - a0) * f, y0 + (y - b0) * f
    return x, y
def boxes(mask, w, h):  # how full every box of this size is, by its centre
    I = count(mask.astype(np.int32)); a, b = max(1, round(h * gw / 2)), max(1, round(w * gw / 2)); y, x = np.mgrid[0:gh, 0:gw]; y0, y1, x0, x1 = np.maximum(y - a, 0), np.minimum(y + a + 1, gh), np.maximum(x - b, 0), np.minimum(x + b + 1, gw); return (I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0]) / ((2 * a + 1) * (2 * b + 1))
some = lambda p, k: p if len(p) <= k else p[rng.choice(len(p), k, replace=False)]
apart = lambda a, wa, ha, b, wb, hb: np.maximum(abs(a[..., 1] - b[..., 1]) - (wa + wb) / 2, abs(a[..., 0] - b[..., 0]) - (ha + hb) / 2)
order = sorted(range(len(codes)), key=lambda i: (not P[codes[i]]['sea'], int(((G == i + 1) & spot_(i + 1)).sum())))  # the seas choose first, far from their shores, then the lands, small ones before large ones
PUT = getattr(C, 'PUT', {})  # spaces placed by hand
for c, q_ in PUT.items():
    i = ix[c]; at_ = lambda k: [round(v / n, 4) for v, n in zip(there(i, *F(*q_[k][:2])), (W, H))]; e = prov[c] = dict(c=c, n=P[c]['n'], sea=int(P[c]['sea']), l=at_('l') + [q_['l'][2]], t=q_.get('t', c.upper()), u=at_('u'), **{k: q_[k] for k in 'fz' if k in q_})
    if 's' in q_: e.update(s=at_('s'), o='' if P[c]['own'] in '*-' else P[c]['own'])
    for (x, y, *_), w_, h_ in ((e['l'], 3 * .66 * e['l'][2], e['l'][2]), (e['u'], QW * q_.get('z', 1), QH * q_.get('z', 1))): taken[int((y * gh) - h_ / 2 * gw):int(y * gh + h_ / 2 * gw) + 1, int((x - w_ / 2) * gw):int((x + w_ / 2) * gw) + 1] = True
for i in order:
    if codes[i] in PUT: continue
    c = codes[i]; here = spot_(i + 1); mask = (G == i + 1) & here; s = P[c]['sea']; home = mask if s else mask & ~wet; free = (mask if s else mask | wet & here) & ~taken; full = P[c]['n']; t = C.SHOW.get(c) or (full.replace(' ', '\n', 1) if s else full); need = c in C.CITY; d = nd.distance_transform_edt(np.pad(home, 1))[1:-1, 1:-1] / gw; mid = np.array(nd.center_of_mass(home)) / gw; near = nd.distance_transform_edt(~home) / gw; best = None
    names = [(x, z_, n * .5) for n, z_ in enumerate((.0150, .0132, .0115, .0100, .0088) if s else (.0128, .0118, .0108, .0098, .0090)) for x in ([t.replace('\n', ' '), t] if s and mask.sum() > 6000 else [t])] + ([(x, z_, n) for z_, n in ((.0078, 2.6), (.0070, 3.4)) for x in (t.replace('\n', ' ') if '-\n' not in t else t, t)] if len(codes) > 100 else []) + ([] if s else [(c.upper(), .0104, 5), (c.upper(), .0092, 5.5), *([(c.upper(), .0078, 7), (c.upper(), .0066, 9)] if len(codes) > 100 else [])])
    for _, sh, tx, z_ in sorted(((cs + cn, sh, tx, z_) for sh, cs in ((1., 0), (.85, 1.5), (.72, 3.5), (.6, 7), (.45, 12)) for tx, z_, cn in names), key=lambda q: q[0]):
        ls = tx.split('\n'); wd = max(map(len, ls)) * z_ * (.60 if s else .66) + z_ * .2; hg = len(ls) * z_ * 1.02; pw, ph, cw = QW * sh, QH * sh, QC * max(.85, sh); fr, own_ = {}, {}
        for k, w_, h_ in (('l', wd, hg), ('p', pw, ph), ('c', cw, cw)): fr[k] = boxes(free, w_, h_) > .985; own_[k] = boxes(home, w_, h_)
        lt = some(np.argwhere(fr['l'] & (own_['l'] > (0. if c in own else .05 if len(tx) > 3 else .3)) if not s else fr['l']), 500); pt = some(np.argwhere(fr['p'] & home & (own_['p'] > (.08 if c in own else .4))), 400); ct = some(np.argwhere(fr['c'] & home & (own_['c'] > (.1 if c in own else .45))), 200) if need else np.zeros((1, 2), int)
        if not len(lt) or not len(pt) or not len(ct): continue
        a, b = lt[:, None] / gw, pt[None] / gw; gap = apart(a, wd, hg, b, pw, ph); ok = np.argwhere(gap > .0004)
        if not len(ok): continue
        ok = some(ok, 5000); L_, B_ = lt[ok[:, 0]], pt[ok[:, 1]]; la_, pb = L_ / gw, B_ / gw; sc = np.minimum(gap[ok[:, 0], ok[:, 1]], .006) * 1.2 + .4 * np.minimum(d[tuple(L_.T)], .03) + .5 * np.minimum(d[tuple(B_.T)], .03) - .12 * np.hypot(*(la_ - pb).T) - .05 * np.hypot(*(la_ - mid).T) - (0 if s else .1) * near[tuple(L_.T)] + .010 * own_['l'][tuple(L_.T)] - .010 * (np.abs(own_['l'][tuple(L_.T)] - .5) < .35) + .03 * own_['p'][tuple(B_.T)]
        if need:
            true = np.array(there(i + 1, *F(*C.CITY[c])))[::-1] / W; cc = ct[None] / gw; g = np.minimum(apart(cc, cw, cw, la_[:, None], wd, hg), apart(cc, cw, cw, pb[:, None], pw, ph)); tot = np.where(g > .0002, sc[:, None] + np.minimum(g, .004) + .02 * own_['c'][tuple(ct.T)][None] - .25 * np.hypot(*(cc - true).transpose(2, 0, 1)), -9); j, e = np.unravel_index(tot.argmax(), tot.shape)
            if tot[j, e] < -8: continue
            best = (tx, z_, la_[j], pb[j], ct[e] / gw)
        else: j = sc.argmax(); best = (tx, z_, la_[j], pb[j], None)
        break
    if not best: print('no room in', c); y, x = np.unravel_index(d.argmax(), d.shape); p = np.array([y, x]) / gw; sh = 0; tx, z_, wd, hg, pw, ph, cw = c.upper(), .0092, .02, .0092, QW, QH, QC; best = (tx, z_, p + [.013, 0], p - [.004, 0], p + [0, .018] if need else None)
    pos = lambda p: [round(float(p[1]), 4), round(float(p[0] * gw / gh), 4)]; tx, z_, l_, p_, c_ = best; e = prov[c] = dict(c=c, n=full.replace('\n', ' '), sea=int(s), l=pos(l_) + [z_], t=tx, u=pos(p_)); low += [f'{c} {sh}'] if sh < .85 else []
    if need: e.update(s=pos(c_), o='' if P[c]['own'] in '*-' else P[c]['own'])
    for q_, w_, h_ in ((l_, wd, hg), (p_, QW, QH), (c_, cw, cw)):
        if q_ is not None: taken[max(0, int((q_[0] - h_ / 2) * gw) - 1):int((q_[0] + h_ / 2) * gw) + 2, max(0, int((q_[1] - w_ / 2) * gw) - 1):int((q_[1] + w_ / 2) * gw) + 2] = True
prov = [prov[c] for c in codes]; print('tight:', ', '.join(low) or 'nothing', '| short names:', ' '.join(p['c'] for p in prov if p['t'] == p['c'].upper()))

# ---- where a fleet docks when it stands in a land space: in the water along that space's own shore, clear of names and centers
fleets = {l.split()[1].split(':')[0].split('/')[0] for l in open(R.ROOT / C.RULES) if l.startswith('fleet ')} | {z.split('/')[0] for l in open(R.ROOT / C.RULES) if l.startswith('fleet ') for z in l.split()[2:]}
S = D[..., 0].copy(); water = D[..., 2] < 128; full_ = lambda m: m.repeat(4, 0).repeat(4, 1)[:H, :W]
if WINS:
    for i in range(1, len(codes) + 1): S[(S == i) & ~full_(spot_(i)) & ~water] = 0  # a fleet docks where its space is written
block = np.zeros((H, W), np.float32); used = block.copy(); a, b = .076 * PIECE / 4.6 * W, .028 * PIECE / 4.6 * W  # half length and half width of a ship's foot
for p in prov:
    x, y, s = p['l']; ls = p['t'].split('\n'); w, h_ = max(map(len, ls)) * s * .34, len(ls) * s * .55 * W / H; block[max(0, int((y - h_) * H)):int((y + h_) * H), max(0, int((x - w) * W)):int((x + w) * W)] = 1
    if 's' in p: Y, X = np.ogrid[:H, :W]; block[(X - p['s'][0] * W) ** 2 + (Y - p['s'][1] * H) ** 2 < (22 * MARK) ** 2] = 1
    if not p['sea']: x, y = int(p['u'][0] * W), int(p['u'][1] * H); w = slice(max(0, y - 13), y + 13), slice(max(0, x - 24), x + 24); block[w] = np.maximum(block[w], .7)
    if p['sea']: x, y = int(p['u'][0] * W), int(p['u'][1] * H); w = slice(max(0, y - 16), y + 16), slice(max(0, x - 30), x + 30); block[w] = np.maximum(block[w], .5)
R_ = 44; g = np.mgrid[-R_:R_ + 1, -R_:R_ + 1]; docks = {}; box = nd.find_objects(S, 255)
for i, c in sorted(((ix[c], c) for c in fleets if not P[c]['sea']), key=lambda t: (S == t[0]).sum()):
    y, x = box[i - 1]; O = max(0, y.start - 60), max(0, x.start - 60); w = slice(O[0], y.stop + 60), slice(O[1], x.stop + 60); m = (S[w] == i) & ~water[w]; d, (iy, jx) = nd.distance_transform_edt(~m, return_indices=True); near = nd.binary_dilation(m, np.ones((3, 3))); t = np.bincount(S[w][near & water[w]], minlength=256); ok = water[w] & (d > b * .9) & (d < b * 1.7) & np.isin(S[w], np.flatnonzero(t >= 10)); q = np.argwhere(ok); best = None; e = prov[i - 1]; ref = np.array(e.get('s') or e['u']) * [W, H]
    for y, x in q[::max(1, len(q) // 420)]:
        Y, X = y + O[0], x + O[1]
        if not (R_ < X < W - R_ and R_ < Y < H - R_): continue
        n = np.array([jx[y, x] - x, iy[y, x] - y], float); n /= np.hypot(*n) + 1e-6; k = slice(Y - R_, Y + R_ + 1), slice(X - R_, X + R_ + 1); M = S[k] == i; Lk = ~water[k]; Bk = block[k]; Uk = used[k]
        for da in np.radians([-30, -15, 0, 15, 30]):
            q_ = np.arctan2(n[1], n[0]) + da; ux, uy = np.cos(q_), np.sin(q_); al = g[1] * -uy + g[0] * ux; ac = g[1] * ux + g[0] * uy; e_ = (al / a) ** 2 + (ac / b) ** 2 < 1; t = (abs(al) < a * .6) & (ac > b) & (ac < b + 6)
            s = 3.2 * Lk[e_].mean() + 2.4 * Bk[e_].mean() + 5 * Uk[e_].mean() - 2. * (M & Lk)[t].mean() + 1.5 * (Lk & ~M)[t].mean() + .003 * np.hypot(X - ref[0], Y - ref[1]) + .1 * abs(da)
            if best is None or s < best[0]: best = (s, X, Y, q_)
    if best: s, X, Y, q_ = best; al = g[1] * -np.sin(q_) + g[0] * np.cos(q_); ac = g[1] * np.cos(q_) + g[0] * np.sin(q_); k = slice(Y - R_, Y + R_ + 1), slice(X - R_, X + R_ + 1); used[k] = np.maximum(used[k], (al / a / 1.1) ** 2 + (ac / b / 1.4) ** 2 < 1); docks[c] = [round(X / W, 4), round(Y / H, 4), round(float(q_), 3)]
    elif c not in C.HARBOURS: print('no harbour for', c)
for c, (q_, way) in C.HARBOURS.items(): x, y = there(ix[c], *F(*q_)); docks[c] = [round(float(x) / W, 4), round(float(y) / H, 4), dict(E=0., S=1.571, W=3.142, N=-1.571)[way]]

# ---- crossings, rivers and four-corner seas, for both maps
pt = lambda q: [round(float(v), 4) for v in (np.array(F(*q)) / [W, H])]
def curve(r): t = np.linspace(0, len(r) - 1, 5 * len(r)); q = PchipInterpolator(range(len(r)), np.array([pt(p) for p in r]))(t); return np.round(q, 4).tolist()
def copies(lines): return [[[round((x0 + (x * W - a0) * f) / W, 4), round((y0 + (y * H - b0) * f) / H, 4)] for x, y in l] for (a0, b0, a1, b1), (x0, y0, x1, y1) in WINS for f in [(x1 - x0) / (a1 - a0)] for l in lines if any(a0 < x * W < a1 and b0 < y * H < b1 for x, y in l)]  # lines again in the windows
extra = dict(links=[[pt(l[2]), pt(l[3])] for l in C.LINKS if l[2]], rivers=[curve(r) for r in C.RIVERS.values()], corners=[])
for quad in C.CORNERS:
    far = np.max([nd.distance_transform_edt(S[::2, ::2] != ix[c]) for c in quad], 0); y, x = np.unravel_index(far.argmin(), far.shape); print('corner', quad, 'spaces meet within', round(float(far.min() * 2 * (C.BOX[1] - C.BOX[0]) / W)), 'km'); extra['corners'].append([round(x * 2 / W, 4), round(y * 2 / H, 4)])
if WINS: extra['again'] = dict(links=copies(extra['links']), rivers=copies([[(x, y) for x, y in l if any(a0 <= x * W <= a1 and b0 <= y * H <= b1 for (a0, b0, a1, b1), _ in WINS)] for l in extra['rivers']]))
lines_ = [l.split() for l in open(R.ROOT / C.RULES)]; powers = {k: dict(name=n, color=c, **({'map': m[0]} if m else {}), home=[c_ for c_ in codes if P[c_]['own'] == k], start=[l[2:4] for l in lines_ if l[:2] == ['unit', k]]) for k, (n, c, *m) in C.POWERS.items()}
json.dump(dict(w=W, h=H, name=C.NAME, own=1, **({'frames': [[round(v / (H if j % 2 else W), 4) for j, v in enumerate(a)] for a, _ in WINS]} if WINS else {}), powers=powers, plan=C.PLAN, piece=PIECE, mark=MARK, docks=docks, **extra, prov=prov), open(OUT + '.json', 'w'), separators=(',', ':'), ensure_ascii=False)
im = Image.fromarray((np.clip((T[::2, ::2] * 1.6)[..., None] * np.where(water[..., None], np.array([.16, .34, .40]), np.array([.86, .80, .69])), 0, 1) * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
for p in prov:
    x, y, s = p['l']; dr.multiline_text((x * W, y * H), p['t'].upper(), fill=(190, 215, 215) if p['sea'] else (50, 38, 28), font=ImageFont.truetype(str(R.ROOT / 'web/Parley.Web/wwwroot/villa/fonts/barlow-semi-condensed-latin-600-normal.woff2'), int(s * W * 1.1)), anchor='mm', align='center'); x, y = p['u']; dr.rectangle((x * W - QW * W / 2, y * H - QH * W / 2, x * W + QW * W / 2, y * H + QH * W / 2), outline=(180, 60, 50), width=2)
    if 's' in p: x, y = p['s']; dr.ellipse((x * W - QC * W / 2, y * H - QC * W / 2, x * W + QC * W / 2, y * H + QC * W / 2), fill=(20, 18, 15), outline=(230, 220, 190), width=4)
for k_, col in (('rivers', (70, 120, 130)), ('links', (200, 30, 30))):
    for l in extra[k_] + extra.get('again', {}).get(k_, []): dr.line([(x * W, y * H) for x, y in l], fill=col, width=5)
for x, y, q_ in docks.values(): t = np.linspace(0, 6.3, 24); al, ac = a * np.cos(t), b * np.sin(t); dr.polygon(list(zip((x * W - al * np.sin(q_) + ac * np.cos(q_)).tolist(), (y * H + al * np.cos(q_) + ac * np.sin(q_)).tolist())), outline=(255, 220, 120))
im.save(SRC / f'{C.NAME}_board.png')
