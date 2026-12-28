"""Moves the supply center markers of the big table's boards to where neither a piece nor a name covers them.
usage: python3 mockups/worlds/map-source/stars.py calm europe | calm_italy italy   (rewrites "s" in the board's .json)"""
import json, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
name, kind = sys.argv[1:3]; D = 'mockups/worlds/'; meta = json.load(open(D + name + '.json')); P = meta['prov']; IT = kind == 'italy'
ids = np.array(Image.open(D + name + '_data.png').convert('RGB'))[..., 0]; H, W = ids.shape; asp = H / W
src = open(D + 'board.js').read(); docks = {k: (float(a), float(b)) for k, a, b in re.findall(r'(\w+):\[([\d.]+),([\d.]+),', re.search(r'Core\.docks%s = \{(.*?)\};' % ('Italy' if IT else ''), src)[1])}
R = .0098; UX, UY = (.017, .014) if IT else (.021, .016)  # half sizes, as parts of the board's width: marker, piece
def label(p):  # as house.js writes them
    t, s = p['t'].split('\n'), p['l'][2]
    if IT: return t, s
    if p['sea']: return t, min(.0145, max(.0098, s * .62))
    return ([p['c']], .0104) if s < .0112 else (t, min(.0138, max(.0092, s * .78)))
def gap(cx, cy, w, h): return np.hypot(np.maximum(0, abs(X - cx) - w), np.maximum(0, abs(Y - cy) - h)) - R
done = []; moved = 0
pieces = [(p['c'], p['u'][0], p['u'][1] * asp) for p in P] + [(k, a, b * asp) for k, (a, b) in docks.items()]
words = [(p['c'], p['l'][0], p['l'][1] * asp, max(map(len, t)) * s * .34, len(t) * s * .45) for p in P for t, s in [label(p)]]
order = sorted((i for i, p in enumerate(P, 1) if p.get('s')), key=lambda i: (ids == i).sum())
for i in order:
    p = P[i - 1]; q = nd.find_objects((ids == i).astype(int))[0]; m = ids[q] == i; ys, xs = np.nonzero(m); edge = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1][m] / W; X, Y = (xs + q[1].start + .5) / W, (ys + q[0].start + .5) / W; sx, sy = p['s'][0], p['s'][1] * asp
    cost = 800 * np.maximum(0, R * 1.1 - edge) + .6 * np.hypot(X - sx, Y - sy)
    for c, x, y in pieces: cost = cost + (330 if c == p["c"] else 160) * np.maximum(0, .002 - gap(x, y, UX * .8, UY * .8))
    for c, x, y, w, h in words: cost = cost + 330 * np.maximum(0, .0015 - gap(x, y, w, h))
    for x, y in done: cost = cost + 500 * np.maximum(0, 2.2 * R - np.hypot(X - x, Y - y))
    j = cost.argmin(); x, y = float(X[j]), float(Y[j]); done.append((x, y))
    if cost[j] > .9: print('tight', p['c'], round(float(cost[j]), 2))
    if np.hypot(x - sx, y - sy) > .002: moved += 1; p['s'] = [round(x, 4), round(y / asp, 4)]
json.dump(meta, open(D + name + '.json', 'w'), separators=(',', ':'), ensure_ascii=False); print(name, 'moved', moved, 'of', len(order))
