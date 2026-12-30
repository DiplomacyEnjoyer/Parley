"""Where the full names lie on the floor board (calm_floor, made by gentle.py floor), which one walks on.

    python3 floor_names.py            (from this folder; half a minute)

On a table everybody reads from one of its sides; on a floor one stands in the middle of it, so every name turns by itself to whoever
looks (house_floor.js, Core.floorNames). For each of eight directions the reader may stand in, a name gets a few places, the best first:
inside its own space (the smallest may reach a little over their own shore), clear of the star, and clear of the pieces that can stand there
and of what those hide behind them. With each place goes the list of pieces that would still cover it; the page takes the first one that is free.

Reads ../calm_floor.json, _data.png and widths_full.json. Writes ../calm_floor_names.json: {floor: 1, words: [[text, land?, province], ...],
stands: ["A ber", "F ber", "F spa/sc", ...], places: [[[word, u, v, size, [stand, ...]], ...] x 8, ...] for every space}. Direction 0: the reader stands south of
it, then counterclockwise seen from above (east, north, west). Sizes are parts of the board's width."""
import json, re, numpy as np
from multiprocessing import Pool
from PIL import Image
WIDE = 9.03                                                   # the board's width in the villa, metres (house_floor.js)
STRETCH, LINE = 1.3, 1.0                                      # letters are drawn out along the line of sight, as on a road; from line to line, in letters
MOST, LEAST, FINE, ENOUGH = .0185, .0062, .0100, .0078                       # letters, in board widths: the largest, the smallest, and good enough to stop looking
FOOT = dict(A=(.0385, .0262), F=(.0500, .0220)); TALL, EYE = .13, 1.66; STAR = .0118; AIR = .0016
m = json.load(open('../calm_floor.json')); I = np.array(Image.open('../calm_floor_data.png'))[..., 0].astype(int)[::4, ::4]; H, W = I.shape; P = m['prov']; FULL = json.load(open('widths_full.json')); D = m['h'] / m['w']
sea = np.array([1] + [p['sea'] for p in P] + [0] * (255 - len(P)), bool); X, Y = np.meshgrid((np.arange(W) + .5) / W - .5, ((np.arange(H) + .5) / H - .5) * D)
stands = [(('F ' if p['sea'] else 'A ') + p['c'], (p['u'][0] - .5, (p['u'][1] - .5) * D), p.get('f', .35) if p['sea'] else -.35) for p in P] + [('F ' + c, (x - .5, (y - .5) * D), np.pi / 2 - t) for c, (x, y, t) in m['docks'].items()]

def boxes(s, back):   # everything that can stand on the board, with what it hides from a reader at `s`: a long box away from him
    away = np.array([-np.sin(s * np.pi / 4), -np.cos(s * np.pi / 4)]); o = []
    for n, c, t in stands: w, d = FOOT[n[0]]; o.append((np.array(c), np.array([np.cos(t), -np.sin(t)]), w / 2 + AIR, d / 2 + AIR, away * back))
    return o
def under(b, pts):    # which points lie on (or behind) a piece
    c, e, w, d, back = b; hit = np.zeros(pts.shape[:-1], bool)
    for g in np.linspace(0, 1, 4) if back.any() else (0,): q = pts - c - back * g; hit |= (abs(q @ e) < w) & (abs(q @ np.array([-e[1], e[0]])) < d)
    return hit

KEEP = np.zeros(I.shape, bool)                                # where the seas' names lie: a land's name that reaches over its shore stays off these

def one(i):
    p = P[i]; mine = I == i + 1; ys, xs = np.nonzero(mine); mid = np.array([X[0, xs].mean(), Y[ys, 0].mean()]); near = [j for j, b in enumerate(boxes(0, 0)) if np.hypot(*(b[0] - mid)) < .16]; big = min(1.45, max(1, (mine.mean() * len(P)) ** .3)); out = []
    step = max(1, int((len(ys) / 700) ** .5)); C = np.stack([X[0, xs], Y[ys, 0]], -1)[(ys % step == 0) & (xs % step == 0)]; star = np.array([p['s'][0] - .5, (p['s'][1] - .5) * D]) if 's' in p else None
    for s in range(8):
        r = np.array([np.cos(s * np.pi / 4), -np.sin(s * np.pi / 4)]); f = np.array([-np.sin(s * np.pi / 4), -np.cos(s * np.pi / 4)]); solid, shade = boxes(s, 0.), boxes(s, TALL / (EYE - TALL) * 2.6 / WIDE); found = []
        own = [j for j in near if stands[j][0][2:].split('/')[0] == p['c']]
        def look(avoid, soft, reach, least=LEAST):   # the largest letters that find room; among those the best place
            for e in MOST * .93 ** np.arange(0, 21):
                if e < least: return None
                if e > .0128 * big: continue
                best = None
                for k, (t, w, n) in enumerate(FULL[p['c']]):
                    a, b = np.linspace(-.5, .5, 15), np.linspace(-.5, .5, 5 if n < 2 else 8); ww, hh = w * e + AIR, (.80 + (n - 1) * LINE) * e * STRETCH + AIR; G = (a[:, None, None] * ww * r + b[None, :, None] * hh * f).reshape(-1, 2); Q = C[:, None] + G
                    x, y = (Q[..., 0] + .5) * W, (Q[..., 1] / D + .5) * H; ok = (x > 5) & (x < W - 5) & (y > 5) & (y < H - 5); ids = I[np.clip(y.astype(int), 0, H - 1), np.clip(x.astype(int), 0, W - 1)]; inn = (ids == i + 1).mean(1); home = ((ids == i + 1) | (sea[ids] & ~KEEP[np.clip(y.astype(int), 0, H - 1), np.clip(x.astype(int), 0, W - 1)] & (reach < .9) & (not p['sea']))).mean(1); good = ok.all(1) & (inn >= reach) & (KEEP[np.clip(y.astype(int), 0, H - 1), np.clip(x.astype(int), 0, W - 1)].sum(1) == 0 if not p['sea'] else True) & (home >= .93 if reach > .4 else home >= .8)
                    if star is not None: q = star - C; good &= np.hypot(np.maximum(0, abs(q @ r) - ww / 2), np.maximum(0, abs(q @ f) - hh / 2)) > STAR
                    if not good.any(): continue
                    idx = np.flatnonzero(good); bad = np.zeros(len(idx), bool); half = np.zeros(len(idx))
                    for j in avoid: bad |= under(solid[j], Q[idx]).any(1)
                    for j in soft: half += under(shade[j], Q[idx]).mean(1)
                    idx, half = idx[~bad & (half < .06)], half[~bad & (half < .06)]
                    if not len(idx): continue
                    v = inn[idx] * .02 - np.hypot(*(C[idx] - mid).T) * .35 - half * .05 - .002 * (n - 1); j = v.argmax()
                    if best is None or v[j] > best[0]: best = (v[j], k, C[idx[j]], e, Q[idx[j]])
                if best: return best
        for avoid, soft, reach in ((near, near, .97), (near, own, .97), (near, [], .97), (own, own, .97), (near, near, .6), (near, [], .5), (own, [], .5), ([], [], .5)):   # from the place that is always free to ones that are free most of the time
            g = look(avoid, soft, reach)
            if g and (not found or g[3] > max(q[3] for q in found) * 1.12): found.append((g[1], *g[2], g[3], [j for j in near if under(solid[j], g[4]).any()]))
            if found and max(q[3] for q in found) >= (ENOUGH if reach < .9 or avoid is own else FINE): break
            if reach > .9 and avoid is own and found and max(q[3] for q in found) >= ENOUGH: break
        # no piece may ever cover a name: play through what can stand here together (one piece in each space) and find a place for whatever is not solved yet
        by = {}; [by.setdefault(stands[j][0][2:].split('/')[0], []).append(j) for j in near]; rng = np.random.default_rng(7)
        for _ in range(160):
            on = [int(rng.choice(L)) for L in by.values() if rng.random() < (.3, .6)[_ % 2]]
            if any(not set(on) & set(q[4]) for q in found): continue
            g = look(on, [], .97, .0066) or look(on, [], .6) or look(on, [], .3, .0044) or look(on, [], .0, .0044)
            if g: found.append((g[1], *g[2], g[3], [j for j in near if under(solid[j], g[4]).any()]))
        found.sort(key=lambda q: -q[3]); out.append(found)
    return out

if __name__ == '__main__':
    seas = [i for i, p in enumerate(P) if p['sea']]; got = [None] * len(P)
    with Pool(4) as pool:
        for i, g in zip(seas, pool.map(one, seas, 1)): got[i] = g
    for i in seas:
        for s, L in enumerate(got[i]):
            r, f = np.array([np.cos(s * np.pi / 4), -np.sin(s * np.pi / 4)]), np.array([-np.sin(s * np.pi / 4), -np.cos(s * np.pi / 4)])
            for k, c, d, e, _ in L[:2]: q = np.stack([X - c, Y - d], -1); _, w, n = FULL[P[i]['c']][k]; KEEP |= (abs(q @ r) < w * e / 2) & (abs(q @ f) < (.8 + (n - 1) * LINE) * e * STRETCH / 2)
    lands = [i for i, p in enumerate(P) if not p['sea']]
    with Pool(4) as pool:
        for i, g in zip(lands, pool.map(one, lands, 1)): got[i] = g
    words, places = [], []
    for i, (p, sides) in enumerate(zip(P, got)):
        used = sorted({q[0] for L in sides for q in L}); first = len(words); words += [[FULL[p['c']][k][0], 0 if p['sea'] else 1, i] for k in used]
        places.append([[[first + used.index(k), round(float(x) + .5, 4), round(float(y) / D + .5, 4), round(float(e), 5), hard] for k, x, y, e, hard in L] for L in sides])
    json.dump(dict(floor=1, words=words, stands=[s[0] for s in stands], stretch=STRETCH, places=places), open('../calm_floor_names.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    sure = sorted((min(max((q[3] for q in L if not q[4]), default=0) for L in s) * WIDE * 100, min(max((q[3] for q in L), default=0) for L in s) * WIDE * 100, p['c']) for p, s in zip(P, got))
    print(len(words), 'names; smallest letters in cm with every piece on the board, and as a rule:', ' '.join(f'{c} {a:.1f}/{b:.1f}' for a, b, c in sure[:26])); print('no room:', [p['c'] for p, s in zip(P, got) if any(not L for L in s)])
