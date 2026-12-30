"""Where the names, the pieces and the stars lie on the floor board (calm_floor, made by gentle.py floor), like on a printed map.

    python3 floor_names.py [picture.png]           (from this folder; under a minute)

One rule for every space: the name lies level, north up, in the middle of its space, in one of four sizes; the piece has a spot of its own
above the name, and the star lies beside the piece. Nothing ever moves or turns, and no piece can stand on a name, whoever stands where.
Where a space is too small or too thin for that, the row of piece and star goes below or beside the name, and as a last resort the name reaches over
its own shore into the water. Names of seas keep clear of the harbours of the lands around them.

Reads ../calm_floor.json, _data.png and widths_full.json. Adds the harbours of the second coasts (docks), moves the piece (u) and star (s) of every space in ../calm_floor.json, and writes ../calm_floor_names.json:
{fixed: 1, words: [[text, land?, province], ...], at: [[u, v, size], ...], stretch}, sizes in parts of the board's width."""
import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
STRETCH, LINE, SIZES = 1.12, 1.0, [.0150, .0118, .0092, .0074]   # letters a little taller than drawn, because one looks at them aslant; the four sizes, in board widths (13.5, 10.7, 8.3 and 6.7 cm)
SCALE, MARK = .80, .84                                          # pieces and stars are smaller here than on the table, against their spaces
FOOT = dict(A=(.0445 * SCALE, .0375 * SCALE), F=(.0535 * SCALE, .0375 * SCALE)); STAR = .0222 * MARK; GAP = .0030                        # what a piece and a star take up, turned as they stand, and the air between things
m = json.load(open('../calm_floor.json')); I0 = np.array(Image.open('../calm_floor_data.png'))[..., 0].astype(int); I = I0[::2, ::2]; H, W = I.shape; P = m['prov']; FULL = json.load(open('widths_full.json')); D = H / W
sea = np.array([1] + [p['sea'] for p in P] + [0] * (255 - len(P)), bool); wet = sea[I]; rng = np.random.default_rng(3)
sums = lambda a: np.pad(np.cumsum(np.cumsum(a.astype(np.int64), 0), 1), ((1, 0), (1, 0)))
def share(T, c, w, h):                                         # how much of a box (board widths) round each point (cells y, x) is true; what lies off the board is not
    y0, y1, x0, x1 = c[:, 0] - h * W / 2, c[:, 0] + h * W / 2, c[:, 1] - w * W / 2, c[:, 1] + w * W / 2; k = lambda v, n: np.clip(np.round(v).astype(int), 0, n); a, b, l, r = k(y0, H), k(y1, H), k(x0, W), k(x1, W)
    return (T[b, r] - T[a, r] - T[b, l] + T[a, l]) / np.maximum(1, (np.round(y1) - np.round(y0)) * (np.round(x1) - np.round(x0)))
taken = np.zeros(I.shape, bool); named, shade = taken.copy(), taken.copy(); BEHIND = .026      # what is taken, where names lie, and what a piece hides behind it from somebody three metres south of it
def fill(c, w, h, m=taken): y, x = c; m[max(0, int(y - h * W / 2)):int(y + h * W / 2) + 1, max(0, int(x - w * W / 2)):int(x + w * W / 2) + 1] = True
yy, xx = np.mgrid[0:H, 0:W]
WATER = {'lon': ['nth'], 'tus': ['tys'], 'apu': ['ion'], 'bre': ['mao'], 'spa': ['mao'], 'spa/sc': ['lyo', 'wes'], 'bul': ['bla'], 'bul/sc': ['aeg'], 'stp': ['bot'], 'stp/nc': ['bar'], 'kie': ['hel', 'nth'], 'den': ['ska', 'nth', 'hel'], 'mar': ['lyo'], 'tun': ['wes', 'tys', 'ion']}   # which water, where there is a choice; the lands with two coasts have a harbour on each
ix = {p['c']: i + 1 for i, p in enumerate(P)}; LONG, BROAD = .0265 * SCALE, .0120 * SCALE
def harbours(c):                                               # along a straight piece of the land's own shore, in that water: a list of (how bad, x, y, turned, what)
    land = I == ix[c.split('/')[0]]; edge = nd.distance_transform_edt(~((I != ix[c.split('/')[0]]) & ~wet)); my, mx = np.argwhere(land).mean(0) / W; box = nd.find_objects(land.astype(int))[0]; w = tuple(slice(max(0, b.start - 40), b.stop + 40) for b in box); oy, ox = w[0].start, w[1].start; d, (ny, nx) = nd.distance_transform_edt(~land[w], return_indices=True); J = I[w]
    touch = np.unique(J[nd.binary_dilation(land[w], iterations=2) & wet[w]]); near = lambda far, more: np.argwhere(np.isin(J, [ix[a] for a in WATER[c]] if c in WATER else touch[touch > 0]) & (d > BROAD * W * 1.02) & (d < BROAD * W * far) & (d < edge[w] - more)); C = next((q for q in (near(1.9, 1), near(3, 0)) if len(q) > 3), np.argwhere(np.isin(J, [ix[a] for a in WATER.get(c, [])]) & (d < .06 * W))); narrow = not len(near(3, 0)); a, b = np.meshgrid(np.linspace(-LONG, LONG, 21), np.linspace(-BROAD, BROAD, 7)); out = []
    if c == 'spa': C = C[(oy + C[:, 0]) / H < .67]             # its north coast, not the strait
    if c == 'yor': C = C[(oy + C[:, 0]) / W < .338]            # its north, so that its name and its tank have room beside the harbour of London
    # `narrow`: at the end of a gulf that has no room along the shore (St Petersburg) a ship points at the shore
    for y, x in C[::max(1, len(C) // 700)]:
        for da in np.radians([60, 75, 90, 105, 120] if narrow else [-30, -15, 0, 15, 30]):
            q = np.arctan2(ny[y, x] - y, nx[y, x] - x) + da; at = lambda a, b: (np.round(oy + y + (a * np.cos(q) + b * np.sin(q)) * W).astype(int), np.round(ox + x + (-a * np.sin(q) + b * np.cos(q)) * W).astype(int)); Y, X = at(a, b)
            if Y.min() < 4 or X.min() < 4 or Y.max() > H - 5 or X.max() > W - 5: continue
            Q = at(a[0], np.full(21, BROAD + .009)); g = I[Q[0].clip(0, H - 1), Q[1].clip(0, W - 1)]; own = (g == ix[c.split('/')[0]]).mean(); other = (~sea[g]).mean() - own; out.append(((5 * (1 - wet[Y, X].mean()) - 2 * own + 1.5 * other if not narrow else 12 * (1 - wet[Y, X].mean()) + 90 * d[y, x] / W) + 4 * np.hypot((ox + x) / W - mx, (oy + y) / W - my), (ox + x) / W, (oy + y) / W, float(q), own))
    return sorted(out)
docks = sorted(json.load(open('../calm_gentle.json'))['docks']);   # the same lands, and coasts, as on the table
opts = {c: harbours(c) for c in docks}; assert all(opts.values()), [c for c in docks if not opts[c]]
hull = lambda o: np.array([[o[1] - t * LONG * np.sin(o[3]), o[2] + t * LONG * np.cos(o[3])] for t in (-.8, -.4, 0, .4, .8)])   # five points along a ship
hulls = {c: np.array([hull(o) for o in opts[c]]) for c in docks}; cost = {c: np.array([o[0] for o in opts[c]]) for c in docks}; pick = {c: 0 for c in docks}
def cramped(c, V): d = np.hypot(*np.moveaxis(hulls[c][:, None, :, None] - V[None, :, None], -1, 0)).min((2, 3)); return 600 * np.maximum(0, BROAD * 2 + .003 - d) + 40 * np.maximum(0, .045 - np.hypot(*np.moveaxis(hulls[c][:, None, 2] - V[None, :, 2], -1, 0)))
strait = cramped('lon', hulls['bel'])                          # London's options by Belgium's
for turn in range(12):                                         # and all of them away from each other; the two at the narrow strait are chosen together, or each would wait for the other to make room
    bad = lambda c, but: cost[c] + cramped(c, np.array([hulls[o][pick[o]] for o in docks if o not in but])).sum(1)
    for c in sorted(docks, key=lambda c: len(opts[c])):
        if c not in ('bel', 'lon'): pick[c] = int(bad(c, (c,)).argmin())
    both = bad('lon', ('lon', 'bel'))[:, None] + bad('bel', ('lon', 'bel'))[None] + strait; pick['lon'], pick['bel'] = map(int, np.unravel_index(both.argmin(), both.shape))
lie = {c: opts[c][pick[c]] for c in docks}
m['docks'] = {c: [round(float(v[1]), 4), round(float(v[2] / D), 4), round(v[3], 3), *([0] if v[4] < .2 else [])] for c, v in lie.items()}
print('least own shore beside a ship:', ' '.join(f'{c} {lie[c][4]:.2f}' for c in sorted(docks, key=lambda c: lie[c][4])[:8]), '| ships closest together:', sorted((round(float(np.hypot(*(np.array(lie[a][1:3]) - lie[b][1:3]))) * 903), a, b) for a in docks for b in docks if a < b)[:6])
for x, y, t, *_ in m['docks'].values(): X, Y = (xx / W - x), (yy / H - y) * D; a, b = -np.sin(t) * X + np.cos(t) * Y, np.cos(t) * X + np.sin(t) * Y; taken |= (abs(a) < LONG + .001) & (abs(b) < BROAD + .001)
apart = lambda A, B, w, h: np.maximum(abs(A[:, None, 1] - B[None, :, 1]) / W - w, abs(A[:, None, 0] - B[None, :, 0]) / W - h) > 0      # do boxes with these half sizes together keep off each other

def some(c, n): return c if len(c) <= n else c[rng.choice(len(c), n, replace=False)]
def place(i, reach, slack=0):
    """reach 0: all inside its own space; 1: the name may cross its own shore. slack: how much of anything may reach over the border."""
    p = P[i]; own = I == i + 1; Ts, Tn = sums(shade), sums(named); To, Tf, Tw = sums(own), sums(~taken), sums((own | wet) & ~taken); ys, xs = np.nonzero(own); C = np.stack([ys, xs], 1); far = nd.distance_transform_edt(np.pad(own, 1))[1:-1, 1:-1]; big = far.max() / W; pw, ph = FOOT['F' if p['sea'] else 'A']; best = None
    few = 1500 if len(C) < 1500 else 420; mid = np.average(C, axis=0, weights=far[ys, xs] ** 2)
    pc = some(C[(share(To, C, pw - .004, ph - .004) > .985) & (share(Tf, C, pw, ph) > .99)], few)
    if len(C) < 4500: pc = np.concatenate([pc, some(C[(share(To, C, pw, ph) > .86 - slack) & (share(Tf, C, pw, ph) > .99)], few)])   # in a small land the piece may stand a little over the border
    if not len(pc): pc = some(C[(share(To, C, pw, ph) > .80) & (share(Tf, C, pw, ph) > .99)], 300)
    if not len(pc): pc = C[np.argsort(-share(To, C, pw, ph) - share(Tf, C, pw, ph))[:80]]
    sc = some(C[(share(To, C, STAR, STAR) > .97 - slack) & (share(Tf, C, STAR, STAR) > .97)], 420) if 's' in p else None
    if sc is not None and not len(sc): sc = C[np.argsort(-share(To, C, STAR, STAR) - share(Tf, C, STAR, STAR))[:60]]
    N = C if not reach else np.argwhere(nd.binary_dilation(own, iterations=int(.05 * W)) & (own | wet))
    cls = 0 if big > .050 else 1 if big > .031 else 2           # large spaces have large names, small ones small names
    for si, e in enumerate(SIZES):
        if si < cls: continue
        for _, wd, n in FULL[p['c']]:
            w, h = wd * e * 1.03 + GAP, (.80 + (n - 1) * LINE) * e * STRETCH + GAP; ok = N[(share(To, N, w, h) > .985 - slack) & (share(Tf, N, w, h) > .985)] if not reach else N[(share(Tw, N, w, h) > .985) & (share(To, N, w, h) > .25)]
            if not len(ok): continue
            nc = some(ok, few + 80); dx, dy = (pc[None, :, 1] - nc[:, None, 1]) / W, (pc[None, :, 0] - nc[:, None, 0]) / W; free = apart(nc, pc, (w + pw) / 2, (h + ph) / 2)
            row = (pw + STAR) / 2 + GAP; shift = 0 if sc is None else .5 * (row - pw / 2 + STAR / 2) - .002
            cen = np.hypot(*(nc - mid).T / W); above = np.minimum(abs(dx + shift), abs(dx - shift)) + abs(dy + (h + ph) / 2 + .002); below = np.minimum(abs(dx + shift), abs(dx - shift)) + abs(dy - (h + ph) / 2 - .002) + .20; side = abs(dy) + abs(abs(dx) - (w + pw) / 2 - .002) + .028
            home = 1 - share(To, nc, w, h); q = cen[:, None] * .8 + np.minimum(np.minimum(above, below), side) + home[:, None] * .05 + .12 * (1 - share(To, pc, pw - .004, ph - .004))[None] + .10 * share(Ts, nc, w, h)[:, None] + .10 * share(Tn, pc - [(ph + BEHIND) / 2 * W, 0], pw, BEHIND)[None] + np.where(free, 0, 9); order = np.argsort(q, axis=None); order = order[:np.searchsorted(q.ravel()[order], 9)]; order = np.concatenate([order[:1500], order[1500::max(1, len(order) // 1500)]])
            if not len(order): continue
            a, b = np.unravel_index(order, q.shape); v = q.ravel()[order]
            if sc is None: k = 0; r = (v[0], nc[a[0]], pc[b[0]], None)
            else:
                r = None
                for lo in range(0, len(order), 100):
                    A, B, V = nc[a[lo:lo + 100]], pc[b[lo:lo + 100]], v[lo:lo + 100]; ok2 = apart(A, sc, (w + STAR) / 2, (h + STAR) / 2) & apart(B, sc, (pw + STAR) / 2, (ph + STAR) / 2); s = abs(abs(sc[None, :, 1] - B[:, None, 1]) / W - row) + abs(sc[None, :, 0] - B[:, None, 0]) / W + .3 * abs(sc[None, :, 1] + B[:, None, 1] - 2 * A[:, None, 1]) / 2 / W; t = V[:, None] + .5 * s + np.where(ok2, 0, 9); j = np.unravel_index(t.argmin(), t.shape)
                    if t[j] < 9 and (r is None or t[j] < r[0]): r = (t[j], A[j[0]], B[j[0]], sc[j[1]])
                if r is None: continue
            r = (r[0] + (n - 1) * .004 + (si - cls) * .030, *r[1:], si, n, wd, w, h)
            if best is None or r[0] < best[0]: best = r
    return best

def place(i, reach, slack=0, once=place): return min((r for r in (once(i, reach, slack) for _ in range(3 if (I == i + 1).sum() >= 1500 else 1)) if r), key=lambda r: r[0], default=None)   # the best of three draws
got = [None] * len(P); L = sorted((i for i, p in enumerate(P) if not p['sea']), key=lambda i: (I == i + 1).sum())   # the smallest first, before their neighbors take what room there is
S = [i for i, p in enumerate(P) if p['sea']]
def keep(i, r):
    got[i] = r; _, c, u, s, *_, w, h = r; fill(c, w, h); fill(c, w, h, named); fill(u - np.array([(.030 + BEHIND) / 2 * W, 0]), .034, BEHIND, shade); fill(u, *FOOT['F' if P[i]['sea'] else 'A'])
    if s is not None: fill(s, STAR, STAR)
def tight(i):                                                  # where there is little room: over the border a little, or over the shore
    r = place(i, 0) or next((x for x in (place(i, 0, k) for k in (.04, .08, .12, .16, .20, .25)) if x), None); q = place(i, 1); return min((x for x in (r, q) if x), key=lambda x: x[0] + .03 * (x is q), default=None)
hard = [i for i in L if not (r := place(i, 0)) or r[4] == 3]; print('tight:', [P[i]['c'] for i in hard])
for i in hard + [i for i in L if i not in hard]:               # those first, before their neighbors take what room there is
    r = tight(i) if i in hard else place(i, 0) or tight(i)
    if r: keep(i, r)
for i in sorted(S, key=lambda i: (I == i + 1).sum()):
    r = place(i, 0) or place(i, 1)
    if r: keep(i, r)
print('no room:', [p['c'] for p, r in zip(P, got) if r is None])
for si, e in enumerate(SIZES): print(f'{e * 903:.1f} cm:', ' '.join(p['c'] for p, r in zip(P, got) if r and r[4] == si))
words, at = [], []
for i, (p, r) in enumerate(zip(P, got)):
    if not r: continue
    _, c, u, s, si, n, wd, w, h = r; text = next(t for t, a, b in FULL[p['c']] if b == n and a == wd); words.append([text, 0 if p['sea'] else 1, i]); uv = lambda c: [round(float(c[1] + .5) / W, 4), round(float(c[0] + .5) / H, 4)]; at.append([*uv(c), SIZES[si]]); p['u'] = uv(u)
    if s is not None: p['s'] = uv(s)
m |= dict(piece=round(1.45 * SCALE, 3), mark=MARK)
if '--dry' not in sys.argv: json.dump(dict(fixed=1, words=words, at=at, stretch=STRETCH), open('../calm_floor_names.json', 'w'), separators=(',', ':'), ensure_ascii=False); json.dump(m, open('../calm_floor.json', 'w'), separators=(',', ':'), ensure_ascii=False)
pic = [a for a in sys.argv[1:] if a.endswith('.png')]
if pic:   # a flat drawing of it, with a piece in every space and a fleet in every harbour
    K = 2; rgb = np.where(wet[..., None], (120, 160, 175), (225, 210, 180)).astype(np.uint8); e = (I != np.roll(I, 1, 0)) | (I != np.roll(I, 1, 1)); rgb[e] = (90, 70, 50); im = Image.fromarray(rgb).resize((W * K, H * K)); d = ImageDraw.Draw(im); k = W * K
    def foot(x, y, t, w, h, col): c, s = np.cos(t), np.sin(t); d.polygon([(x * k + (a * c - b * s) * k, y * H * K + (a * s + b * c) * k) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], fill=col)
    for x, y, t, *_ in m['docks'].values(): foot(x, y, t - np.pi / 2, .050 * SCALE, .022 * SCALE, (60, 60, 160))
    for (text, land, i), (u, v, e) in zip(words, at):
        p = P[i]; foot(*p['u'], .35, *((.0385 * SCALE, .0262 * SCALE) if land else (.05 * SCALE, .022 * SCALE)), (170, 50, 40) if land else (60, 60, 160))
        if 's' in p: x, y = p['s'][0] * k, p['s'][1] * H * K; r = STAR / 2 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(20, 20, 20))
        F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(e * k * .86)); d.multiline_text((u * k, v * H * K), text, font=F, fill=(0, 0, 0) if land else (250, 250, 255), anchor='mm', align='center', spacing=2)
    im.save(pic[0])
