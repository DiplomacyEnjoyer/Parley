"""Where the letters lie on the big table: the three-letter code of every space, the same one that is used in orders.

    python3 names.py calm_gentle calm_italy calm_ancmed calm_empire    (from this folder; a few minutes a map)

One reads a board from one's own side. So each of its eight sides gets its own set of codes: turned towards it, a little larger the
farther away they lie, and a little stretched along the line of sight like letters painted on a road, because one looks
across the table at a low angle. Only a little of both: at full strength the far ones look comically large (the owner, 2026-12-29). Where the map keeps a place free for a code (`a`: [x, y, size], gentle.py), it lies there or beside it.

Nothing on the board may ever cover a code. Everything that can stand there is known: in each space an army, a fleet
at sea or in the harbour (on either coast), a garrison; and the stars. The room for all of these at once would leave
only tiny letters, but they are never all there at once. So every code gets a few places, the best first, each with the
list of the pieces that would cover it, or hide it from the reader behind them; the last one is clear of every piece there can be.
Since 2026-12-31 the table (board.js, Core.boardNames) uses only the places that are clear of every piece there can be, so that nothing on the map stirs during the game.
At the end this file plays the earlier rule through (the first place clear of what stands there now) with thousands of positions; web/e2e/codes.js checks the table as it is.

Reads ../<map>.json, ../<map>_data.png and widths.json (widths.js). Writes ../<map>_names.json:
{words: [[text, land?, province], ...], stands: ["A ber", "F ber", "F spa/sc", "G ven", ...],
 sides: [[[word, [[u, v, size, stretch, half width, half height, [stand, ...], [stand it would hide behind, ...]], ...]], ...] x 8]}; side 0 is the south,
then counterclockwise seen from above (east, north, west); all sizes are parts of the board's width, half height along the line of sight."""
import json, os, re, sys, numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
W, CELL, F = 3.4, .0075, 330            # board width in meters; grid; pixels per meter at one meter in a window 480 px high
TABLE, EYES = (3.55, 3.2), 1.0          # the table one leans over, and the eyes' height above the board
EM, GROW, LONG = .057, .72, 1.9          # the size of a letter one meter away (metres), how fast it grows with the distance (1: always looks the same), and the longest stretch; a board with many spaces gets smaller ones
# a piece as wide, as deep and as high as it is on the table, by its map's `piece`: army, fleet, garrison (metres; measured in the world)
SIZE = {True: dict(A=(.0887, .0592, .034), F=(.1182, .0555, .038)), False: dict(A=(.0976, .068, .055), F=(.1271, .0598, .055), G=(.0376, .0295, .055))}
WID = json.load(open('widths.json'))

def sat(a): return np.pad(a.astype(np.float32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
def box(S, h, w):                       # sum over every h x w window, by its top left corner
    return S[h:, w:] - S[:-h, w:] - S[h:, :-w] + S[:-h, :-w]

def board_docks(name):                  # the harbours that board.js holds
    t = open('../board.js').read(); t = t[t.index({'italy': 'Core.docksItaly = {', 'europe': 'Core.docks = {'}[name]):]; t = t[t.index('{') + 1:t.index('}')]
    return {c: [float(v) for v in q.split(',')] for c, q in re.findall(r"'?([a-z/]+)'?:\[([^\]]+)\]", t)}

HIDE, PLACES = .10, 24                  # how much of a code may lie behind a piece; how many places a code gets at most

def side_of(job):
    name, side = job; m = json.load(open(f'../{name}.json')); a = np.array(Image.open(f'../{name}_data.png'))[..., 0]; prov = m['prov']; euro = m['name'] == 'europe'
    D = W * m['h'] / m['w']; H0, W0 = a.shape; z = .74 * m.get('mark', 1); k1 = m.get('piece', 1.45 if euro else 1.18); docks = m.get('docks') or board_docks(m['name'])
    seas = np.array([1] + [p['sea'] for p in prov] + [0] * (256 - len(prov) - 1), bool); by = {p['c']: p for p in prov}
    th = side * np.pi / 4; r = np.array([np.cos(th), -np.sin(th)]); f = np.array([-np.sin(th), -np.cos(th)])   # to the reader's right, and away from him; x east, z south
    s, k = abs(np.sin(th)), abs(np.cos(th)); t = min((TABLE[0] / 2 + .1) / max(s, 1e-3), (TABLE[1] / 2 + .1) / max(k, 1e-3)) * (.93 if s * k > .1 else 1)
    n = int(np.ceil((W * k + D * s) / CELL / 2)), int(np.ceil((D * k + W * s) / CELL / 2))
    X, Y = np.meshgrid((np.arange(2 * n[0]) - n[0] + .5) * CELL, (n[1] - np.arange(2 * n[1]) - .5) * CELL)   # right, and away (row 0 is farthest)
    gx, gz = X * r[0] + Y * f[0], X * r[1] + Y * f[1]; u, v = gx / W + .5, gz / D + .5; inside = (u > .004) & (u < .996) & (v > .004) & (v < .996)
    ids = np.where(inside, a[np.clip((v * H0).astype(int), 0, H0 - 1), np.clip((u * W0).astype(int), 0, W0 - 1)], 0).astype(int); ids[~inside] = -1
    at = lambda q: (((q[0] - .5) * W * r[0] + (q[1] - .5) * D * r[1]), ((q[0] - .5) * W * f[0] + (q[1] - .5) * D * f[1]))
    dist = np.hypot(np.hypot(X, Y + t), EYES); stars = np.zeros_like(inside); water = seas[np.clip(ids, 0, 255)] & (ids > 0)
    for p in prov:
        if 's' in p: q = at(p['s']); stars |= np.hypot(X - q[0], Y - q[1]) < .050 * z
    # everything that can stand on the board: what it covers, and what it hides from the reader; each as a window of the grid
    stands, foot, shade = [], [], []
    def stand(what, q, turn, kind, z1):
        (w, d, hi), (px, py) = [x * k1 * z1 for x in SIZE[euro][kind]], at(q); ex, ey = np.cos(turn), -np.sin(turn); lx, ly = ex * r[0] + ey * r[1], ex * f[0] + ey * f[1]; back = np.hypot(px, py + t) * hi / (EYES - hi)
        x0, x1 = int((px - w) / CELL + n[0]), int((px + w) / CELL + n[0]) + 1; y0, y1 = int(n[1] - (py + w + back) / CELL), int(n[1] - (py - w) / CELL) + 1; c = slice(max(0, y0), max(0, y1)), slice(max(0, x0), max(0, x1)); dx, dy = X[c] - px, Y[c] - py; sh = None
        for g in np.linspace(0, back, max(2, int(back / .01) + 2)):
            hit = (np.abs(dx * lx + (dy - g) * ly) < w / 2 + .005) & (np.abs(-dx * ly + (dy - g) * lx) < d / 2 + .005)
            if sh is None: foot.append((c, hit)); sh = hit.copy()
            sh |= hit
        shade.append((c, sh)); stands.append(what)
    for p in prov:
        stand(('F ' if p['sea'] else 'A ') + p['c'], p['u'], p.get('f', .35) if p['sea'] else -.35, 'F' if p['sea'] else 'A', p.get('z', 1))
        if p.get('wall'): stand('G ' + p['c'], p['s'], -.35, 'G', p.get('z', 1))
    for c, q in docks.items(): stand('F ' + c, q[:2], np.pi / 2 - q[2], 'F', by[c.split('/')[0]].get('z', 1))
    def over(L, b):                      # the share of a box that lies under each of these
        y, x, ch, cw = b; o = []
        for (c, h) in L:
            y0, x0 = c[0].start, c[1].start; o.append(h[max(0, y - y0):max(0, y + ch - y0), max(0, x - x0):max(0, x + cw - x0)].sum() / (ch * cw))
        return np.array(o)

    def place(i, p, l, w1, lines, loose, block, hide):
        kept = p.get('a'); l = kept or l; pull, least = (.5, .84) if kept else (.8, .6) if loose else (.10, .6); q = at(l); c = int(q[0] / CELL + n[0]), int(n[1] - q[1] / CELL); ok = ids == i + 1
        if loose: ok = ok | (water & (np.hypot(X - q[0], Y - q[1]) < .16))
        else:
            L, cnt = nd.label(ok)
            if not cnt: return None
            g = L[np.clip(c[1], 0, ids.shape[0] - 1), np.clip(c[0], 0, ids.shape[1] - 1)]
            if not g: g = L[np.unravel_index(np.argmin(np.where(L > 0, np.hypot(X - q[0], Y - q[1]), 9)), L.shape)]
            ok = L == g
        ys, xs = np.where(ok); G0 = 16; y0, y1, x0, x1 = max(0, ys.min() - G0), min(ok.shape[0], ys.max() + 1 + G0), max(0, xs.min() - G0), min(ok.shape[1], xs.max() + 1 + G0); S = slice(y0, y1), slice(x0, x1)
        good = sat(np.where(ok[S], 1., np.where(water[S] & (not p['sea']), .5 if kept else .75, 0.))); bad = sat(block[S]); hidden = sat(hide[S]); mid = ok[S]
        my, mx = (c[1] - y0, c[0] - x0) if loose or kept else (np.average(np.arange(y1 - y0), weights=mid.sum(1)), np.average(np.arange(x1 - x0), weights=mid.sum(0)))
        d = float(np.median(dist[S][mid])); base = EM * min(1, max(.74, (78 / len(prov)) ** .5)) * d ** GROW * (.8 if p['sea'] else .6 if loose else 1); stretch = float(np.clip(.62 * d / EYES, 1, LONG)); best = None
        for size in 1.12 ** -np.arange(0, 17.):
            for sk in (1, .8, .64, .5):
                kk = max(1, stretch * sk)
                if sk < 1 and stretch * sk < 1 and stretch * sk * 1.25 <= 1: continue
                em = base * size; w, h = w1 * em * 1.04, em * kk * (.80 + (lines - 1) * .95); cw, ch = max(1, int(np.ceil(w / CELL))), max(1, int(np.ceil(h / CELL)))
                if cw >= x1 - x0 or ch >= y1 - y0: continue
                top = (size * (kk / stretch) ** .5) ** 1.1
                if best and top <= best[0]: continue
                G = box(good, ch, cw) / (cw * ch); fit = (G > least) & (box(bad, ch, cw) < .5)
                if not fit.any(): continue
                hd = box(hidden, ch, cw) / (cw * ch); yy, xx = np.mgrid[0:fit.shape[0], 0:fit.shape[1]]
                sc = np.where(fit, top * np.where(hd > HIDE, .3 * (1 - hd), 1) * (.2 + .8 * np.clip((G - .6) / .35, 0, 1)) - pull * np.hypot((yy + ch / 2 - my) * CELL, (xx + cw / 2 - mx) * CELL), -9); j = np.unravel_index(sc.argmax(), sc.shape)
                if best is None or sc[j] > best[0]: best = (float(sc[j]), em, kk, (y0 + j[0], x0 + j[1], ch, cw), em * F / d)
        return best
    def anyhow(i, p, l, w1, lines, block, hide):   # in its own land; else, for the smallest, in the water beside it
        b = place(i, p, l, w1, lines, False, block, hide)
        if (b is None or b[4] < 6.5) and not p['sea']: b2 = place(i, p, l, w1, lines, True, block, hide); b = b2 if b2 and (b is None or b2[4] > b[4] * 1.3) else b
        return b
    def layer(L, js): o = np.zeros_like(stars); [o.__setitem__(L[j][0], o[L[j][0]] | L[j][1]) for j in js]; return o

    labels = []
    for i, p in enumerate(prov):
        for l in [p['l']] + ([p['also']] if 'also' in p else []): x = p['c'].upper(); labels.append((len(labels), i, p, l, WID['l' + x]))
    # the places without anybody else on the board, but clear of the piece of the space itself; lands first, the smallest first
    room = np.bincount(ids[ids > 0], minlength=256); taken = np.zeros_like(stars); first = {}; own = lambda p: [j for j, q in enumerate(stands) if q[2:] == p['c'] and q[0] == ('F' if p['sea'] else 'A') and not (q[0] == 'F' and not p['sea'])]
    for w, i, p, l, w1 in sorted(labels, key=lambda q: (q[2]['sea'], room[q[1] + 1])):
        b = anyhow(i, p, l, w1, 1, stars | taken | layer(foot, own(p)), layer(shade, own(p))) or anyhow(i, p, l, w1, 1, stars, stars & False)
        if b: first[w] = b; y, x, ch, cw = b[3]; taken[y:y + ch, x:x + cw] = 1
    out = []
    for w, i, p, l, w1 in labels:
        if w not in first: print('  no room', name, side, p['c']); continue
        y, x, ch, cw = first[w][3]; others = taken.copy(); others[y:y + ch, x:x + cw] = 0; list_, todo, seen = [], [(first[w], frozenset(own(p)))], set()
        def lies(b): o1, o2 = over(foot, b[3]), over(shade, b[3]); return [int(j) for j in np.flatnonzero(o1 > .001)], [int(j) for j in np.flatnonzero((o2 > HIDE) & ~(o1 > .001))]
        while todo and len(list_) < PLACES - 1:
            b, no = todo.pop(0); hard, soft = lies(b)
            if b[3] not in [q[0][3] for q in list_]: list_.append((b, hard, soft))
            for j in hard + soft:
                more = no | {j}
                if j in no or more in seen or len(seen) > 2 * PLACES: continue
                seen.add(more); b2 = anyhow(i, p, l, w1, 1, stars | others | layer(foot, more), layer(shade, more)); b2 and todo.append((b2, more))
        cy, cx = y + ch // 2, x + cw // 2; every = [j for j in range(len(stands)) if abs((foot[j][0][0].start + foot[j][0][0].stop) / 2 - cy) * CELL < .6 and abs((foot[j][0][1].start + foot[j][0][1].stop) / 2 - cx) * CELL < .6]
        b = anyhow(i, p, l, w1, 1, stars | others | layer(foot, every), layer(shade, every))
        if b and b[3] not in [q[0][3] for q in list_]: list_.append((b, *lies(b)))
        near = [j for j in every if any(j in q[1] for q in list_)]
        for no in {frozenset(near), frozenset(every)}:   # if need be, with a neighbour's code in the way: that one may have moved
            if all(any(j in q[1] for j in no) for q in list_):
                b = place(i, p, l, w1, 1, not p['sea'], stars | layer(foot, no), layer(shade, no))
                if b: list_.append((b, *lies(b)))
        rank = sorted(range(len(list_)), key=lambda j: (j > 0, -list_[j][0][4]))   # the first stays first, then by size
        rows = []
        for j in rank:
            (sc, em, kk, (y, x, ch, cw), size), hard, soft = list_[j]; cx, cy = (x + cw / 2 - n[0]) * CELL, (n[1] - y - ch / 2) * CELL; bx, bz = cx * r[0] + cy * f[0], cx * r[1] + cy * f[1]
            rows.append([round(bx / W + .5, 4), round(bz / D + .5, 4), round(em / W, 5), round(kk, 2), round(cw * CELL / 2 / W, 4), round(ch * CELL / 2 / W, 4), hard, soft, round(size, 1)])
        out.append([w, rows])
    return stands, out

def lay(side, name_h, rows, on):         # as board.js does it: which place each code takes when `on` stands on the board
    th = side * np.pi / 4; done, bad = [], []; chosen = []
    P = lambda q: (((q[0] - .5) * np.cos(th) - (q[1] - .5) * name_h * np.sin(th)), (-(q[0] - .5) * np.sin(th) - (q[1] - .5) * name_h * np.cos(th)))
    for w, L in rows:
        pick = None
        for tier in (0, 1, 2):           # clear of everything; or a little behind a piece; or at least not under one
            for q in L:
                if any(j in on for j in q[6]) or tier < 1 and any(j in on for j in q[7]): continue
                x, y = P(q)
                if tier < 2 and any(abs(x - X) < q[4] + A - .0005 and abs(y - Y) < q[5] + B - .0005 for X, Y, A, B in done): continue
                pick = q; break
            if pick: break
        if not pick: pick, tier = L[-1], 3
        done.append((*P(pick), pick[4], pick[5])); chosen.append((w, pick, tier))
    return chosen

def run(name):
    m = json.load(open(f'../{name}.json')); words = [[(p['c']).upper(), 0 if p['sea'] else 1, i] for i, p in enumerate(m['prov']) for _ in range(2 if 'also' in p else 1)]
    with Pool(4) as pool: got = pool.map(side_of, [(name, s) for s in range(8)], 1)
    stands, sides = got[0][0], [g[1] for g in got]
    # play it through: many positions, each with a quarter to a half of the spaces taken
    R = np.random.default_rng(1); can = {}; [can.setdefault(q[2:].split('/')[0], []).append(j) for j, q in enumerate(stands)]; tiers, sizes, small, cases = np.zeros(4, int), [], {}, 400
    for g in range(cases):
        on = set()
        for c in can:
            if R.random() < .25 + .25 * (g % 5) / 4: on.add(int(R.choice(can[c])))
        for s in range(8):
            for w, q, t in lay(s, m['h'] / m['w'], sides[s], on):
                tiers[t] += 1; sizes.append(q[8]); small.setdefault(words[w][0], []).append((q[8], t))
    small = sorted((np.mean([v[0] for v in L]), c, sum(v[1] == 1 for v in L), sum(v[1] == 2 for v in L), sum(v[1] == 3 for v in L)) for c, L in small.items())
    print(name, cases, 'positions, 8 sides:', sum(tiers), 'codes; clear', tiers[0], '| partly behind a piece', tiers[1], '| touching another code', tiers[2], '| UNDER a piece', tiers[3], '| size median', np.median(sizes), 'lowest tenth', np.percentile(sizes, 10)); print('  smallest (size, behind, touching, under):', ' '.join(f'{c} {a:.0f} ({x},{y},{z})' for a, c, x, y, z in small[:14]))
    json.dump({'words': words, 'stands': stands, 'sides': [[[w, [q[:8] for q in L]] for w, L in s] for s in sides]}, open(f'../{name}_names.json', 'w'), separators=(',', ':'), ensure_ascii=False)
if __name__ == '__main__':
    for q in sys.argv[1:]: run(q)
