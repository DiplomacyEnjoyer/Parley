"""Where the letters lie on the big table: the three-letter code of every space, the same one that is used in orders.

    python3 names.py calm_gentle calm_italy calm_ancmed calm_empire    (from this folder; a few seconds a map)

One reads a board from one's own side. So each of its eight sides gets its own set of codes: turned towards it, larger the
farther away they lie, and stretched along the line of sight like letters painted on a road, because one looks
across the table at a low angle. Each code goes where its space has the most room as seen from there, clear of
the star and of the pieces. Where the map keeps a place free for it (`a`: [x, y, size], gentle.py), it lies there, or a little beside it if that makes it larger.

Reads ../<map>.json, ../<map>_data.png and widths.json (widths.js). Writes ../<map>_names.json:
{words: [[text, land?, province], ...], sides: [[[word, u, v, size, stretch], ...] x 8]}; side 0 is the south, then counterclockwise
seen from above (east, north, west); size is the letter size as a part of the board's width."""
import json, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
W, CELL, F = 3.4, .0125, 330            # board width in meters; grid; pixels per meter at one meter in a window 480 px high
TABLE, EYES = (3.55, 3.2), 1.0          # the table one leans over, and the eyes' height above the board
WANT = 21                               # the letter size one should see, in those pixels
WID = json.load(open('widths.json'))

def sat(a): return np.pad(a.astype(np.float32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
def box(S, h, w):                       # sum over every h x w window, by its top left corner
    return S[h:, w:] - S[:-h, w:] - S[h:, :-w] + S[:-h, :-w]

def run(name):
    m = json.load(open(f'../{name}.json')); a = np.array(Image.open(f'../{name}_data.png'))[..., 0]
    D = W * m['h'] / m['w']; H0, W0 = a.shape; own = m.get('own'); z = .74 * m.get('mark', 1); pk = .74 * m.get('piece', 1.45 if name in ('calm', 'calm_gentle') else 1.18)
    seas = np.array([1] + [p['sea'] for p in m['prov']] + [0] * (256 - len(m['prov']) - 1), bool)
    words, sides, labels = [], [], []
    for i, p in enumerate(m['prov']):
        for l in [p['l']] + ([p['also']] if 'also' in p else []):
            alt = {p['c'].upper(): 1}
            vs = []
            for x, pref in alt.items():
                L = x.split('\n'); w = max(WID['l' + s] for s in L)
                words.append([x, 0 if p['sea'] else 1, i]); vs.append((len(words) - 1, w, len(L), pref))
            labels.append((i, p, l, vs))
    lab_px = []
    for side in range(8):
        th = side * np.pi / 4; r = np.array([np.cos(th), -np.sin(th)]); f = np.array([-np.sin(th), -np.cos(th)])   # to the reader's right, and away from him; x east, z south
        s, k = abs(np.sin(th)), abs(np.cos(th)); t = min((TABLE[0] / 2 + .1) / max(s, 1e-3), (TABLE[1] / 2 + .1) / max(k, 1e-3)) * (.93 if s * k > .1 else 1); eye = -f * t
        n = int(np.ceil((W * k + D * s) / CELL / 2)), int(np.ceil((D * k + W * s) / CELL / 2))
        X, Y = np.meshgrid((np.arange(2 * n[0]) - n[0] + .5) * CELL, (n[1] - np.arange(2 * n[1]) - .5) * CELL)   # right, and away (row 0 is farthest)
        gx, gz = X * r[0] + Y * f[0], X * r[1] + Y * f[1]; u, v = gx / W + .5, gz / D + .5; inside = (u > .004) & (u < .996) & (v > .004) & (v < .996)
        ids = np.where(inside, a[np.clip((v * H0).astype(int), 0, H0 - 1), np.clip((u * W0).astype(int), 0, W0 - 1)], 0).astype(int); ids[~inside] = -1
        at = lambda q: (((q[0] - .5) * W * r[0] + (q[1] - .5) * D * r[1]), ((q[0] - .5) * W * f[0] + (q[1] - .5) * D * f[1]))
        dist = np.hypot(np.hypot(X, Y + t), EYES)
        block = np.zeros_like(inside); far = np.hypot(X, Y + t)
        for p in m['prov']:
            if 's' in p:
                q = at(p['s']); block |= np.hypot(X - q[0], Y - q[1]) < .050 * z
        feet = np.zeros_like(X)             # where the pieces stand, whoever's they are
        for p in m['prov']:
            q = at(p['u']); feet = np.maximum(feet, (np.abs(X - q[0]) < .062 * pk * p.get('z', 1)) & (np.abs(Y - q[1]) < .05 * pk * p.get('z', 1)))
        feet = feet > 0; out, px = [], []
        def place(i, p, l, vs, loose):
            kept = p.get('a'); l = kept or l; pull, least = (.7, .84) if kept else (.10, .6)
            q = at(l); c = int((q[0]) / CELL + n[0]), int(n[1] - q[1] / CELL); ok = ids == i + 1
            if loose: ok = ok | (seas[np.clip(ids, 0, 255)] & (ids > 0) & (np.hypot(X - q[0], Y - q[1]) < .3))
            else:
                L, cnt = nd.label(ok)
                if not cnt: return None
                cc = np.clip(c[1], 0, ids.shape[0] - 1), np.clip(c[0], 0, ids.shape[1] - 1); g = L[cc]
                if not g: g = L[np.unravel_index(np.argmin(np.where(L > 0, np.hypot(X - q[0], Y - q[1]), 9)), L.shape)]
                ok = L == g
            ys, xs = np.where(ok); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; G0 = 10; y0, x0 = max(0, y0 - G0), max(0, x0 - G0); y1, x1 = min(ok.shape[0], y1 + G0), min(ok.shape[1], x1 + G0); S = slice(y0, y1), slice(x0, x1)
            good = sat(np.where(ok[S], 1., np.where(seas[np.clip(ids[S], 0, 255)] & (ids[S] > 0) & (not p['sea']), .6 if kept else .75, 0.))); bad = sat(block[S]); uq = at(p['u']); back = max(.2, np.hypot(uq[0], uq[1] + t)) * .07 * pk
            Ux, Uy = X[S] - uq[0], Y[S] - uq[1]; hid = (np.abs(Ux) < .075 * pk) & (Uy > -.05 * pk) & (Uy < .05 * pk + back); hidden = sat(hid | feet[S]); mid = ok[S]
            my, mx = np.average(np.arange(y1 - y0), weights=mid.sum(1)), np.average(np.arange(x1 - x0), weights=mid.sum(0))
            if loose or kept: my, mx = c[1] - y0, c[0] - x0
            d = float(np.median(dist[S][mid])); base = WANT * (.8 if p['sea'] or loose else 1) * d / F; stretch = float(np.clip(.85 * d / EYES, 1, 2.5)); best = None
            for wi, tw, lines, pref in vs:
                done = False
                for size in 1.12 ** -np.arange(0, 15.):
                    for sk in (1, .8, .64, .5):
                        kk = max(1, stretch * sk)
                        if sk < 1 and stretch * sk < 1 and stretch * sk * 1.25 <= 1: continue
                        em = base * size; w, h = tw * em * 1.04, em * kk * (.80 + (lines - 1) * .95); cw, ch = max(1, int(np.ceil(w / CELL))), max(1, int(np.ceil(h / CELL)))
                        if cw >= x1 - x0 or ch >= y1 - y0: continue
                        seen = size * (kk / stretch) ** .5; top = seen ** 1.1 * pref
                        if best and top <= best[0]: continue
                        G = box(good, ch, cw) / (cw * ch); fit = (G > least) & (box(bad, ch, cw) <= .02 * cw * ch)
                        if not fit.any(): continue
                        hd = box(hidden, ch, cw) / (cw * ch); yy, xx = np.mgrid[0:fit.shape[0], 0:fit.shape[1]]
                        sc = np.where(fit, top * (1 - .9 * hd) * (.2 + .8 * np.clip((G - .6) / .35, 0, 1)) - pull * np.hypot((yy + ch / 2 - my) * CELL, (xx + cw / 2 - mx) * CELL), -9); j = np.unravel_index(sc.argmax(), sc.shape)
                        if best is None or sc[j] > best[0]: best = (float(sc[j]), wi, em, kk, y0 + j[0], x0 + j[1], ch, cw, WANT * size)
            return best
        # first the lands that hold their own names, then the seas, last the small lands, whose names may lie in the water beside them
        def tell(i, p, b):
            nonlocal block
            _, wi, em, kk, y, x, ch, cw, size = b; block[y:y + ch, x:x + cw] = 1
            cx, cy = (x + cw / 2 - n[0]) * CELL, (n[1] - y - ch / 2) * CELL; bx, bz = cx * r[0] + cy * f[0], cx * r[1] + cy * f[1]
            out.append([wi, round(bx / W + .5, 4), round(bz / D + .5, 4), round(em / W, 5), round(kk, 2)]); px.append((size, words[wi][0].replace('\n', '/')))
        late = []
        for q in sorted(labels, key=lambda q: q[1]['sea']):
            i, p, l, vs = q; b = place(i, p, l, vs, False)
            if b is None or not p['sea'] and b[0] < .4: late.append(q)
            else: tell(i, p, b)
        for i, p, l, vs in late:
            b = place(i, p, l, vs, False); b2 = place(i, p, l, vs, True); b = b2 if b2 and (b is None or b2[0] > b[0] * 1.15) else b
            if b: tell(i, p, b)
            else: print('  no room', name, side, p['c'])
        sides.append(out); px.sort(); lab_px.append(np.median([q[0] for q in px])); print(name, side, 'median', round(np.median([q[0] for q in px]), 1), 'smallest', [f'{q[1]} {q[0]:.1f}' for q in px[:9]], 'codes', sum(len(q[1]) == 3 for q in px))
    used = sorted({q[0] for s in sides for q in s}); at = {w: j for j, w in enumerate(used)}
    json.dump({'words': [words[w] for w in used], 'sides': [[[at[q[0]], *q[1:]] for q in s] for s in sides]}, open(f'../{name}_names.json', 'w'), separators=(',', ':'), ensure_ascii=False)
for q in sys.argv[1:]: run(q)
