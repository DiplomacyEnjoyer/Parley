"""Step 1 of a new board: hands every bit of real land and water to a space, and compares who touches whom with the rules.
    python3 plan.py ancmed <folder with Natural Earth's ne_10m_land>      writes <folder>/<name>_plan.npy and a picture to look at
The definition file (ancmed.py) says which places belong to which space. Shapes are the true coasts; only the borders between spaces are ours."""
import sys, re, heapq, json, importlib, numpy as np, numba as nb
from pathlib import Path
from PIL import Image, ImageDraw
from scipy import ndimage as nd
W, H = 2048, 1872; DRY, WET = 255, 254   # the size of the picture; land and water outside the game
ROOT = Path(__file__).resolve().parents[3]

def rules(C):  # what the rules say: names, who is sea, centers, homes, who touches whom
    P, want = {}, set(); f = ROOT / C.RULES
    for l in open(f):
        t = l.split()
        if l.startswith('prov '): P[t[1]] = dict(sea=t[2] == 's', own=t[3], n=' '.join(t[4:]))
        m = re.match(r'^(army|fleet) (\w+)\S*: (.*)', l)
        if m:
            for z in m[3].split(): want.add(frozenset((m[2], z.split('/')[0])))
    return P, {w for w in want if len(w) == 2}

class Frame:  # the projection: Lambert's equal-area, so no country is blown up
    def __init__(s, C): s.f0, s.l0 = np.radians(C.CENTER); s.x0, s.x1, s.y0, s.y1 = C.BOX
    def __call__(s, lon, lat):
        f, l = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float)) - s.l0; k = 6371.007 * np.sqrt(2 / np.maximum(1e-6, 1 + np.sin(s.f0) * np.sin(f) + np.cos(s.f0) * np.cos(f) * np.cos(l)))
        x, y = k * np.cos(f) * np.sin(l), k * (np.cos(s.f0) * np.sin(f) - np.sin(s.f0) * np.cos(f) * np.cos(l)); return (x - s.x0) / (s.x1 - s.x0) * W, (s.y1 - y) / (s.y1 - s.y0) * H
    def back(s, X, Y):
        x, y = s.x0 + X / W * (s.x1 - s.x0), s.y1 - Y / H * (s.y1 - s.y0); r = np.hypot(x, y) + 1e-9; c = 2 * np.arcsin(r / 2 / 6371.007)
        f = np.arcsin(np.cos(c) * np.sin(s.f0) + y * np.sin(c) * np.cos(s.f0) / r); return np.degrees(s.l0 + np.arctan2(x * np.sin(c), r * np.cos(s.f0) * np.cos(c) - y * np.sin(s.f0) * np.sin(c))), np.degrees(f)

s_ = lambda F: '_'.join(str(round(float(v), 2)) for v in (F.f0, F.l0, F.x0, F.x1, F.y0, F.y1))
def coast(F, folder):  # True where there is land, from the real coastline
    import shapefile
    k = 2; im = Image.new('L', (W * k, H * k), 0); D = ImageDraw.Draw(im); lo, la = F.back(*np.meshgrid(np.linspace(0, W, 60), np.linspace(0, H, 60))); a, b, c, d = lo.min() - 3, lo.max() + 3, la.min() - 3, la.max() + 3
    kept = Path(folder) / f'coast_{s_(F)}.npy'
    if kept.exists(): return np.load(kept)
    r = shapefile.Reader(str(next(Path(folder).glob('**/ne_10m_land.shp'))))
    for s in r.iterShapes():
        parts = list(s.parts) + [len(s.points)]; P = np.array(s.points)
        for i, j in zip(parts, parts[1:]):
            q = P[i:j]; near = (q[:, 0] > a - 25) & (q[:, 0] < b + 25) & (q[:, 1] > c - 20) & (q[:, 1] < d + 15)
            if not ((q[:, 0] > a) & (q[:, 0] < b) & (q[:, 1] > c) & (q[:, 1] < d)).any(): continue
            q = np.where(near[:, None], q, np.clip(q, [a - 25, c - 20], [b + 25, d + 15])); area = np.sum(q[:-1, 0] * q[1:, 1] - q[1:, 0] * q[:-1, 1])
            x, y = F(q[:, 0], q[:, 1]); D.polygon(list(zip((x * k).tolist(), (y * k).tolist())), fill=0 if area > 0 else 255)  # holes run the other way round
    A = np.asarray(im.resize((W, H), Image.BOX)) > 127; np.save(kept, A); return A

@nb.njit(cache=True)
def spread(cost, ok, lab):  # every cell goes to the seed that is nearest over allowed ground
    H, W = ok.shape; dist = np.full((H, W), 1e9); pq = [(0., 0, 0)]; pq.pop()
    for i in range(H):
        for j in range(W):
            if lab[i, j]: dist[i, j] = 0.; heapq.heappush(pq, (0., i, j))
    while pq:
        d, i, j = heapq.heappop(pq)
        if d > dist[i, j]: continue
        for a in (-2, -1, 0, 1, 2):
            for b in (-2, -1, 0, 1, 2):
                s = abs(a) + abs(b)
                if s == 0 or s == 4 or (s == 2 and (a == 0 or b == 0)): continue
                y, x = i + a, j + b
                if 0 <= y < H and 0 <= x < W and ok[y, x] and (s < 3 or ok[i + int(a / 2), j + int(b / 2)]):
                    q = d + np.hypot(a, b) * cost[y, x]
                    if q < dist[y, x]: dist[y, x] = q; lab[y, x] = lab[i, j]; heapq.heappush(pq, (q, y, x))
    return dist

def touching(N):  # pairs of numbers that meet, with how many pixels of border they share
    out = {}
    for a, b in ((N[1:], N[:-1]), (N[:, 1:], N[:, :-1])):
        k = a != b; u, n = np.unique(np.sort(np.stack([a[k], b[k]], 1), 1), axis=0, return_counts=True)
        for (x, y), t in zip(u, n): out[(int(x), int(y))] = out.get((int(x), int(y)), 0) + int(t)
    return out

def compare(C, N, codes, want, least=6):  # what is missing and what is too much, once crossings and four-corner seas are allowed for
    have = {frozenset((codes[a - 1], codes[b - 1])): t for (a, b), t in touching(N).items() if 0 < a <= len(codes) and b <= len(codes)}
    link = {frozenset(l[:2]) for l in C.LINKS} | {frozenset(p) for q in C.CORNERS for p in ((q[0], q[1]), (q[2], q[3]))}
    return have, [w for w in want - link if have.get(w, 0) < least], [w for w in set(have) - want]
say = lambda l, have={}: ' '.join(sorted('-'.join(sorted(w)) + (f'({have[w]})' if w in have else '') for w in l)) or 'none'

def plan(C, folder, seed=5):
    P, want = rules(C); codes = sorted(P); ix = {c: i + 1 for i, c in enumerate(codes)}; F = Frame(C); land = coast(F, folder)
    lb, n = nd.label(land); size = nd.sum(land, lb, range(n + 1)); lb2, n2 = nd.label(~land); size2 = nd.sum(~land, lb2, range(n2 + 1))
    rng = np.random.default_rng(seed); rough = sum(nd.zoom(rng.standard_normal((H // s + 3, W // s + 3)), s, order=3)[:H, :W] * a for s, a in ((90, .30), (34, .22), (13, .10))); cost = np.exp(np.clip(rough, -1.1, 1.1)); smooth = np.ones((H, W))
    # small islands belong to nobody and are left out, lakes are filled in, unless a place of the definition lies there
    def seeds(D, ok, extra):
        lab = np.zeros((H, W), np.int64)
        for c, pts in D.items():
            for lo, la in pts:
                x, y = F(lo, la); x, y = int(x), int(y)
                if not (0 <= x < W and 0 <= y < H): continue
                if not ok[y, x]:
                    a, b, u, v = max(0, y - 60), y + 60, max(0, x - 60), x + 60; q = np.argwhere(ok[a:b, u:v])
                    if not len(q): print('no', extra, 'near', c, lo, la); continue
                    d = np.hypot(q[:, 0] + a - y, q[:, 1] + u - x); y, x = q[d.argmin()] + [a, u]
                    if d.min() > 9: print(extra, 'seed far off', c, lo, la, round(float(d.min())))
                lab[y, x] = (DRY if extra == 'land' else WET) if c == '_' else ix[c]
        return lab
    a, b = seeds(C.LAND, land, 'land'), seeds(C.SEA, ~land, 'water')
    keep = set(np.unique(lb[a > 0])); small = land & ~np.isin(lb, list(keep)); land &= ~small; keep2 = set(np.unique(lb2[b > 0])); pond = ~land & ~small & ~np.isin(lb2, list(keep2)); spread(cost, land, a); own = np.zeros((H, W), np.int64)
    for c, poly in C.WATERS.items():
        im = Image.new('L', (W, H), 0); x, y = F(*np.array(poly).T); ImageDraw.Draw(im).polygon(list(zip(x.tolist(), y.tolist())), fill=1); own[(np.asarray(im) > 0) & ~land] = ix[c]
    big = pond & np.isin(lb2, [i for i in range(1, n2 + 1) if size2[i] > 0]) & (own == 0); j = nd.distance_transform_edt(~land, return_distances=False, return_indices=True); a[big] = a[tuple(j)][big]; land = land | big
    b[own > 0] = 0; spread(smooth, ~land & (own == 0), b); N = np.where(land, a, np.where(own > 0, own, b)); un = N == 0
    if un.any(): j = nd.distance_transform_edt(un, return_distances=False, return_indices=True); N = N[tuple(j)]
    for c, pts, wide in getattr(C, 'STROKES', []):
        im = Image.new('L', (W, H), 0); x, y = F(*np.array(pts).T); ImageDraw.Draw(im).line(list(zip(x.tolist(), y.tolist())), fill=1, width=wide, joint='curve'); k = np.asarray(im) > 0; N[k] = ix[c]; land[k] = not P[c]['sea']
    return P, want, codes, F, land, N.astype(np.uint8)

if __name__ == '__main__':
    C = importlib.import_module(sys.argv[1]); out = Path(sys.argv[2]); P, want, codes, F, land, N = plan(C, out); have, miss, extra = compare(C, N, codes, want)
    print(len(codes), 'spaces,', len(want), 'pairs. MISSING', say(miss, have)); print('EXTRA', say(extra, have)); np.savez_compressed(out / f'{C.NAME}_plan.npz', N=N, land=land)
    pal = np.random.default_rng(4).integers(120, 240, (256, 3)).astype('u1'); pal[DRY] = 70; pal[WET] = (60, 80, 95)
    im = pal[N]; im[~land] = im[~land] * np.array([.25, .55, .8]); im = Image.fromarray(im.astype('u1')); d = ImageDraw.Draw(im)
    for i, c in enumerate(codes):
        e = nd.distance_transform_edt(N == i + 1); y, x = np.unravel_index(e.argmax(), e.shape); d.text((x - 9, y - 5), c, fill=(0, 0, 0) if not P[c]['sea'] else (255, 255, 255), font_size=17)
    for q in C.CITY.values(): x, y = F(*q); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(200, 0, 0))
    im.save(out / f'{C.NAME}_plan.png')
