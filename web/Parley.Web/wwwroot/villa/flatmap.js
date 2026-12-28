// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The flat map: the whole state of the board at a glance, for the panel you carry and for the walls
// of the small rooms. Drawn with lines, so it is sharp at any size. The borders and the place of every
// name, star and piece come from flat_europe.json (made by mockups/worlds/map-source/flat.py); its
// shapes are not the table's, so ask at() and centre() here, never the table, what lies where.

// checked for red, green and blue color blindness: every pair stays apart, also from the paper
const COLORS = { austria: '#ba2802', england: '#194094', france: '#51c9f7', germany: '#312f2f', italy: '#54b062', russia: '#9b64bb', turkey: '#f1ca07' };
export const LOOKS = {
  paper: { sea: '#879ca7', land: '#f4eddc', dead: '#5f6b71', ink: '#1c1a18', seaInk: '#0f2935', seaLine: '#b3c4cc', land2: '#5d564b', coast: '#2b2a28', tint: .6, arrow: '#d4145a', halo: '#fffdf6' },
  night: { sea: '#17242e', land: '#3a444d', dead: '#22303a', ink: '#f4f1e8', seaInk: '#87a5b8', seaLine: '#34495a', land2: '#141b21', coast: '#0c1216', tint: 0, arrow: '#ffd84a', halo: '#0c1216', colors: { austria: '#f43c36', england: '#3f63ff', france: '#6fd0ff', germany: '#a3a6ad', italy: '#1fae45', russia: '#c678dd', turkey: '#ffd21f' } }
};
const mix = (a, b, k) => '#' + [1, 3, 5].map(i => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - k) + parseInt(b.slice(i, i + 2), 16) * k).toString(16).padStart(2, '0')).join('');
const deep = (c, than) => [.3, .59, .11].reduce((s, w, i) => s + w * parseInt(c.slice(1 + i * 2, 3 + i * 2), 16), 0) < than;
const FONT = '"Barlow Semi Condensed", "Roboto Condensed", Roboto, "Helvetica Neue", Arial, sans-serif';

export function createFlatMap({ data, width = 2048, look = LOOKS.paper }) {
  const canvas = document.createElement('canvas'), k = width / 1000, H = data.h, [UW, , SR] = data.size, Z = UW / 50, by = {}; canvas.width = width; canvas.height = Math.round(H * k); const g = canvas.getContext('2d');
  const trace = (path, n, first) => { const a = data.lines[Math.abs(n) - 1][0], c = a.length; for (let i = 0; i < c; i += 2) { const j = n > 0 ? i : c - 2 - i; first && !i ? path.moveTo(a[j], a[j + 1]) : path.lineTo(a[j], a[j + 1]); } };
  const shape = rings => { const p = new Path2D(); for (const r of rings) { r.forEach((n, i) => trace(p, n, !i)); p.closePath(); } return p; };
  data.prov.forEach(p => { by[p.c] = p; p.path = shape(p.r); }); const dead = shape(data.dead), lines = { sea: new Path2D(), land: new Path2D(), coast: new Path2D() }; data.lines.forEach(([, kind], i) => lines[kind] && trace(lines[kind], i + 1, true));
  let last = '', view = {}; const color = pw => { const p = view.powers[pw]; return (look.colors || COLORS)[p.id] || p.color; };

  // where a piece stands: a fleet in a land space lies at that space's own shore, on the right coast if it has two
  const spot = (type, code, coast = '') => { const p = by[code]; if (type === 'F' && p.dock) return p.dock[coast] || Object.values(p.dock)[0]; return type === 'G' && p.s || p.u; };
  const outline = {
    A: [[-25, 3], [-21, -3], [-13, -4], [-11, -15], [6, -15], [8, -11], [27, -11], [27, -5.5], [9, -5.5], [10, -3], [20, -3], [25, 3], [20, 14], [-20, 14]],
    F: [[-26, 3], [-3, 3], [-3, 0], [-19, 0], [-3, -21], [0, -21], [0, -17], [17, 0], [1, 0], [1, 3], [26, 3], [17, 15], [-17, 15]],
    G: [[-14, 15], [-14, -15], [-7, -15], [-7, -9], [-3.5, -9], [-3.5, -15], [3.5, -15], [3.5, -9], [7, -9], [7, -15], [14, -15], [14, 15]] };
  const piece = (u, lost) => { const p = by[u.at]; if (!p) return; let [x, y] = spot(u.type, u.at, u.coast); if (lost) { x += 15; y += 13; } g.save(); g.translate(x, y); g.scale(Z, Z); g.lineJoin = 'round'; const q = new Path2D(); outline[u.type].forEach(([a, b], i) => i ? q.lineTo(a, b) : q.moveTo(a, b)); q.closePath();
    const mine = u.pw === view.me; if (lost) g.setLineDash([5, 4]); for (const [w, c] of [[mine ? 13 : 8.5, look.ink === '#1c1a18' ? '#141210' : '#05080a'], [mine ? 8.5 : 4.5, '#ffffff']]) { g.lineWidth = w; g.strokeStyle = c; g.stroke(q); } g.setLineDash([]); g.fillStyle = color(u.pw); g.fill(q); g.restore(); };
  const star = (x, y, r) => { g.beginPath(); for (let i = 0; i < 10; i++) { const a = Math.PI * (i / 5 - .5), q = i % 2 ? r * .45 : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); };
  // a supply center: a star on a disc, white while nobody holds it, in the owner's color once somebody does
  const center = p => { const [x, y] = p.s, o = view.owners[p.c], on = o !== undefined && o !== null && o >= 0, c = on ? color(o) : '#ffffff'; g.beginPath(); g.arc(x, y, SR, 0, 7); g.fillStyle = c; g.fill(); g.lineWidth = 2.6 * Z; g.strokeStyle = '#141210'; g.stroke(); star(x, y + .5, SR * .78); g.fillStyle = deep(c, 140) ? '#ffffff' : '#141210'; g.fill(); };
  const name = p => { const [x, y, s, t] = p.l, o = p.sea ? -1 : view.owners[p.c] ?? -1, ground = o >= 0 && look.tint ? mix(look.land, color(o), look.tint) : look.land, light = !p.sea && deep(ground, 125); g.font = `${p.sea ? 'italic ' : ''}600 ${s}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; t.forEach((line, i) => { const yy = y + (i - (t.length - 1) / 2) * s * .92 + s * .04; if (!p.sea) { g.lineWidth = s * .26; g.strokeStyle = ground; g.strokeText(line, x, yy); } g.fillStyle = p.sea ? look.seaInk : light ? '#ffffff' : '#1c1a18'; g.fillText(line, x, yy); }); };
  // your orders: an arrow just into the space for a move, a dashed line onto the move it helps, dots for a convoy; they bend round whatever else is on the map
  const ends = a => { const u = view.units.find(u => u.at === a.from && (u.pw === view.me || view.me === undefined)) || { type: 'A' }, enemy = view.units.some(u => u.at === a.to); return { from: spot(u.type, a.from, u.coast), to: a.how === 'move' && !enemy ? spot(u.type, a.to, a.toCoast) : by[a.to].u, enemy }; };
  const bend = a => { const { from: [x, y], to: [X, Y], enemy } = ends(a), d = Math.hypot(X - x, Y - y) || 1, stand = view.units.filter(u => u.at !== a.from && u.at !== a.to).map(u => spot(u.type, u.at, u.coast)), stars = data.prov.filter(p => p.s).map(p => p.s), words = [a.from, a.to].map(c => by[c].l); let best = null;
    for (const h of [0, .16, -.16, .3, -.3, .45, -.45]) { const cx = (x + X) / 2 - (Y - y) * h, cy = (y + Y) / 2 + (X - x) * h, L = []; let cost = Math.abs(h) * 25; for (let i = 0; i <= 24; i++) { const t = i / 24, s = 1 - t, px = s * s * x + 2 * s * t * cx + t * t * X, py = s * s * y + 2 * s * t * cy + t * t * Y; L.push([px, py]); if (px < 12 || px > 988 || py < 12 || py > H - 12) cost += 20; for (const [a, b] of stand) if (Math.abs(a - px) < 32 * Z && Math.abs(b - py) < 25 * Z) cost += 8; for (const [a, b] of stars) if (Math.hypot(a - px, b - py) < SR + 7) cost += 5; for (const [a, b, s] of words) if (Math.abs(a - px) < s * 2.2 && Math.abs(b - py) < s * .9) cost += 4; } if (!best || cost < best.cost) best = { cost, L }; }
    const cut = (from, r) => { while (best.L.length > 3 && Math.hypot(best.L[0][0] - from[0], best.L[0][1] - from[1]) < r) best.L.shift(); }; cut([x, y], Math.min(27 * Z, d * .4)); best.L.reverse(); cut([X, Y], enemy ? Math.min(27 * Z, d * .4) : 2); best.L.reverse();
    const T = by[a.to].path; g.setTransform(1, 0, 0, 1, 0, 0); let run = 0, end = best.L.findIndex(([x, y]) => g.isPointInPath(T, x, y)); if (end > 0) { while (end < best.L.length - 1 && run < 54 * Z) { run += Math.hypot(best.L[end + 1][0] - best.L[end][0], best.L[end + 1][1] - best.L[end][1]); end++; } best.L.length = end + 1; } g.setTransform(k, 0, 0, k, 0, 0); const [p, q] = [best.L[0], best.L[best.L.length - 1]];
    if (Math.hypot(p[0] - q[0], p[1] - q[1]) < 26 * Z) { const [lx, ly] = by[a.to].l, r = Math.hypot(lx - x, ly - y) || 1, n = Math.min(20 * Z, r / 3); return [[x + (lx - x) * n / r, y + (ly - y) * n / r], [lx, ly]]; } return best.L; }; // two spaces too close together: point at the name
  const arrows = list => { const ok = list.filter(a => by[a.from] && by[a.to] && a.from !== a.to), moves = ok.filter(a => a.how === 'move').map(a => ({ a, L: bend(a) }));
    const rest = ok.filter(a => a.how !== 'move').map(a => { const m = moves.find(m => m.a.to === a.to && m.a.from !== a.from); if (!m) return { a, L: bend(a) }; const [x, y] = ends(a).from, [X, Y] = m.L[Math.floor(m.L.length * .4)], d = Math.hypot(X - x, Y - y), n = Math.min(26 * Z, d * .4); return { a, on: true, L: [[x + (X - x) * n / d, y + (Y - y) * n / d], [X, Y]] }; });
    for (const [w, c] of [[13, look.halo], [7, look.arrow]]) for (const { a, L, on } of [...rest, ...moves]) { const [X, Y] = L[L.length - 1], q = L[Math.max(0, L.length - 4)], t = Math.atan2(Y - q[1], X - q[0]), C = Math.cos(t), S = Math.sin(t), h = 22 * Z, b = 12.5 * Z, head = !on && a.how === 'move'; g.strokeStyle = g.fillStyle = c; g.lineWidth = w * Z; g.lineJoin = 'round'; g.lineCap = a.how === 'carry' ? 'round' : 'butt'; g.setLineDash(a.how === 'move' ? [] : a.how === 'help' ? [12 * Z, 7 * Z] : [.1, 11 * Z]);
      g.beginPath(); L.forEach(([x, y], i) => { if (head && i && Math.hypot(X - x, Y - y) < h * .8) return; i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); g.setLineDash([]); g.beginPath(); if (head) { g.moveTo(X, Y); g.lineTo(X - C * h - S * b, Y - S * h + C * b); g.lineTo(X - C * h + S * b, Y - S * h - C * b); g.closePath(); if (w > 10) { g.lineWidth = 6 * Z; g.stroke(); } g.fill(); } else { g.arc(X, Y, (w > 10 ? 11 : 8) * Z, 0, 7); g.fill(); } } };

  const paint = () => { g.setTransform(k, 0, 0, k, 0, 0); g.fillStyle = look.sea; g.fillRect(0, 0, 1000, H); const V = view;
    for (const p of data.prov) if (!p.sea) { const o = V.owners[p.c] ?? -1; g.fillStyle = o >= 0 && look.tint ? mix(look.land, color(o), look.tint) : look.land; g.fill(p.path); } g.fillStyle = look.dead; g.fill(dead);
    const lit = (c, fill, edge) => { const p = by[c]; if (!p) return; g.save(); g.clip(p.path); g.fillStyle = fill; g.fill(p.path); g.strokeStyle = edge; g.lineWidth = 11; g.stroke(p.path); g.restore(); }; g.lineJoin = 'round';
    g.lineWidth = 2; g.strokeStyle = look.seaLine; g.stroke(lines.sea); g.lineWidth = 1.7; g.strokeStyle = look.land2; g.stroke(lines.land); g.lineWidth = 2.8; g.strokeStyle = look.coast; g.stroke(lines.coast);
    (V.marks || []).forEach(c => lit(c, 'rgba(255,150,0,.30)', '#ff9500')); if (V.hover) lit(V.hover, 'rgba(255,255,255,.35)', '#ffffff'); if (V.chosen) lit(V.chosen, 'rgba(255,255,255,.45)', look.arrow);
    data.prov.forEach(name); for (const p of data.prov) if (p.s) center(p); V.units.forEach(u => piece(u)); (V.beaten || []).forEach(u => piece(u, true)); if (V.arrows && V.arrows.length) { arrows(V.arrows); for (const c of new Set(V.arrows.flatMap(a => [a.from, a.to]))) if (by[c]) name(by[c]); }
    for (const c in V.signs || {}) if (by[c]) { const [x, y] = by[c].u; g.font = `600 16px ${FONT}`; const w = g.measureText(V.signs[c]).width + 12; g.fillStyle = '#8f1f12'; g.fillRect(x - w / 2, y + 14, w, 20); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(V.signs[c], x, y + 25); } };

  const inside = (x, y) => data.prov.find(p => g.isPointInPath(p.path, x, y));
  return {
    canvas, spot,
    /** Draws the board; false if it already shows exactly this, so that nothing has to be sent to the graphics chip. */
    draw(v) { const s = JSON.stringify([v.units, v.beaten, v.owners, v.powers, v.me, v.marks, v.chosen, v.hover, v.arrows, v.signs]); if (s === last) return false; last = s; view = { owners: {}, units: [], ...v }; paint(); return true; },
    /** The space at u, v (0 to 1 from the top left). Just outside a space you may touch now, that space. */
    at(u, v, slack = 30) { g.setTransform(1, 0, 0, 1, 0, 0); const x = u * 1000, y = v * H, p = inside(x, y), ok = view.marks || []; if (p && (ok.includes(p.c) || !ok.length)) return p.c; let best = '', far = slack; for (let r = 6; r <= slack && !best; r += 6) for (let i = 0; i < 16; i++) { const q = inside(x + r * Math.cos(i * Math.PI / 8), y + r * Math.sin(i * Math.PI / 8)); if (q && ok.includes(q.c) && r <= far) { best = q.c; break; } } return best || (p ? p.c : ''); },
    centre(code) { const p = by[code]; return p && [p.u[0] / 1000, p.u[1] / H]; }
  };
}
