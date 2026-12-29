"""Moves a harbour of a big table's map to a chosen sea, or adds one for a second coast.
    python3 harbour.py calm_gentle den=nth apu=ion alb=ion spa/sc=lyo ...
A fleet in <province> (or on one coast of it) then lies in <sea>, along the province's own shore, clear of stars, pieces and other harbours.
The board (board.js) takes `spa/sc` for a fleet on that coast and `spa` for any other. Writes `docks` in ../<map>.json; run names.py afterwards."""
import json, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
name, *asks = sys.argv[1:]; path = f'../{name}.json'; m = json.load(open(path)); I = np.array(Image.open(f'../{name}_data.png'))[..., 0].astype(int); H, W = I.shape; ix = {p['c']: i for i, p in enumerate(m['prov'], 1)}; by = {p['c']: p for p in m['prov']}
k = m.get('piece', 1.45 if m['name'] == 'europe' else 1.18) / 3.4 * W; aa, bb = .0591 * k, .0277 * k   # half a ship
sea = np.zeros(256, bool); sea[[ix[p['c']] for p in m['prov'] if p['sea']]] = True; R = int(aa * 1.7) + 4; g = np.mgrid[-R:R + 1, -R:R + 1]
def ship(t, a, b): al = g[1] * -np.sin(t) + g[0] * np.cos(t); ac = g[1] * np.cos(t) + g[0] * np.sin(t); return (al / a) ** 2 + (ac / b) ** 2 < 1, al, ac
for ask in asks:
    who, where = ask.split('='); c = who.split('/')[0]; mine = I == ix[c]; d, (iy, jx) = nd.distance_transform_edt(~mine, return_indices=True); busy = np.zeros((H, W), np.float32)
    def mark(x, y, t, a, b, v):
        y, x = int(y * H), int(x * W); w = slice(max(0, y - R), y + R + 1), slice(max(0, x - R), x + R + 1); s = ship(t, a, b)[0][max(0, R - y):, max(0, R - x):]; o = busy[w]; s = s[:o.shape[0], :o.shape[1]]; o[s] = np.maximum(o[s], v)
    for p in m['prov']:
        if 's' in p: mark(*p['s'], 0, .05 / 3.4 * W, .05 / 3.4 * W, 1)
        if p['c'] != c: mark(*p['u'], 0, bb * 1.2, aa, .8)
        if 'a' in p and p['sea']: mark(*p['a'][:2], 0, bb, p['a'][2] * W * 1.2, .5)
    for q, (x, y, t) in m['docks'].items():
        if q != who: mark(x, y, t, aa * 1.15, bb * 1.4, 1)
    best = None
    for y, x in np.argwhere((I == ix[where]) & (d > bb * .9) & (d < bb * 2)):
        if not (R < x < W - R - 1 and R < y < H - R - 1) or np.hypot(x / W - by[c]['u'][0], y / H - by[c]['u'][1]) > .3: continue   # not in one of the map's enlarged windows
        n = np.arctan2(iy[y, x] - y, jx[y, x] - x); w = slice(y - R, y + R + 1), slice(x - R, x + R + 1); land = ~sea[I[w]]
        for da in np.radians([-30, -15, 0, 15, 30]):
            e, al, ac = ship(n + da, aa, bb); shore = (abs(al) < aa * .6) & (ac > bb) & (ac < bb + 5)
            v = .03 * max(0, d[y, x] - bb * 1.15) + 4 * land[e].mean() + 3 * busy[w][e].mean() + .8 * (I[w] != ix[where])[e].mean() - 2 * mine[w][shore].mean() + .1 * abs(da)
            if best is None or v < best[0]: best = (v, x, y, n + da)
    v, x, y, t = best; m['docks'][who] = [round((x + .5) / W, 4), round((y + .5) / H, 4), round(float(t), 3)]; print(who, 'in', where, m['docks'][who], 'cost', round(v, 2))
json.dump(m, open(path, 'w'), separators=(',', ':'), ensure_ascii=False)
