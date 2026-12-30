// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Walking, the same in every world and with every kind of controls. A world says in `floor(p)` how high its floor is under a place
// (docs/world-contract.md): outer walls, edges one could fall off and doors that are shut end it, and along those one slides.
// Furniture is a second thing, `cores`: large pieces have a rounded heart, smaller than what one sees. Coming near it one slows down and
// slides round it. It only ever stops the keys, the stick and the tap: whoever really takes a step in a headset is never held or moved.

export const EYE = 1.66, STEP = .33; // eye height, and the highest step that is simply walked, up or down
const PART = .08, EASY = [0, .26, -.26, .52, -.52, .79, -.79], HARD = [1.05, -1.05, 1.31, -1.31], ASIDE = [.3, .6, .9, 1.2];

/** Little helpers for the shapes of floors. */
export const box = (x, z, x0, x1, z0, z1) => x >= x0 && x <= x1 && z >= z0 && z <= z1;
export const between = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); }; // 0 at a, 1 at b, soft at both ends
/** How far along the line from a to b, from 0 to its length, or null further than `half` to the side of it. */
export const along = (x, z, a, b, half) => { const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), u = ((x - a[0]) * dx + (z - a[1]) * dz) / l, v = ((x - a[0]) * dz - (z - a[1]) * dx) / l; return u >= 0 && u <= l && Math.abs(v) <= half ? u : null; };
/** The same along a line with corners: how far along it one is and how far beside it. */
export const track = (x, z, line) => { let best = { u: 0, off: Infinity }, s = 0; for (let i = 1; i < line.length; i++) { const [a, b] = [line[i - 1], line[i]], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / l / l)), off = Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t); if (off < best.off) best = { u: s + t * l, off }; s += l; } return best; };
/** Points along a part of a circle, from one angle to another (degrees, clockwise from -z), for curved sofas. */
export const arc = (c, r, a, b, n = 14) => Array.from({ length: n + 1 }, (_, i) => { const t = (a + (b - a) * i / n) * Math.PI / 180; return [c[0] + r * Math.sin(t), c[1] - r * Math.cos(t)]; });
/** How far it is from a place to the nearest piece of furniture, less than 0 inside it. A core is { at: [x, z], r }, or { at, w, d, yaw, r: of its corners }, or { line: [[x, z] ..], r: half its width }; y: the floor it stands on. */
export const mass = cores => cores && cores.length ? (x, y, z) => { let m = 9; for (const c of cores) { if (Math.abs(y - (c.y || 0)) > .9) continue; let d;
  if (c.line) d = track(x, z, c.line).off - c.r; else if (c.w) { const s = Math.sin(c.yaw || 0), k = Math.cos(c.yaw || 0), dx = x - c.at[0], dz = z - c.at[1], q = c.r || 0, a = Math.abs(dx * k - dz * s) - c.w / 2 + q, b = Math.abs(dx * s + dz * k) - c.d / 2 + q; d = Math.hypot(Math.max(0, a), Math.max(0, b)) + Math.min(0, Math.max(a, b)) - q; } else d = Math.hypot(x - c.at[0], z - c.at[1]) - c.r;
  if (d < m) m = d; } return m; } : null;
/** How deep the water is in every pool: one stands, and it reaches the chest, as if one sat in a bath at home (the owner's wish of 2026-12-29). */
export const DEEP = 1.1;
/** The floor of a pool, `q` from its middle: from `top` at its rim `r` evenly down, over `run`, until the water (at `y`) reaches the chest. */
export const wade = (q, r, top, y, run = 1.1, deep = DEEP) => { const low = y - deep; return low + (top - low) * Math.max(0, Math.min(1, (q - r + run) / run)); };
/** The same for a tub that stands on the floor: also up to its rim, `wide` across, and over it. Null when one is not at it. */
export const tub = (q, { r, y, rim, wide = .3, climb = .5, floor = 0, run = .6 }) => q > r + wide + climb ? null : q > r + wide ? rim + (floor - rim) * (q - r - wide) / climb : wade(q, r, rim, y, run);
export const THICK = .55, SLOPE = .2; // how much of one's pace is left in the water, and on the way down into it, so that nobody's view drops
/** The pool a place is in ({ at, r, y } in the world's file), if its floor is under water there; feet: how high one stands. */
export const inPool = (pools, x, z, feet) => pools.find(w => Math.hypot(x - w.at[0], z - w.at[1]) < w.r && feet < w.y - .02 && w.y - feet < 1.8);

/**
 * A step from `p` (y is eye height) by dx, dz: where one ends up, or null when there is no way at all.
 * A wall that is met at a slant turns the step along itself. Straight against a wall one stands still, but beside an opening one is led into it.
 * `solid` (from mass) is the furniture. Towards it one slows down over the last hand's breadth and turns along it; out of it one can always go.
 */
const SOFT = .22;
export function stride(ground, p, dx, dz, mind = {}, solid = null) {
  let { x, z } = p, h = ground({ x, y: p.y, z }); if (h === null) return { x: x + dx, z: z + dz, h: null }; // whoever is stuck may walk out
  const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / PART)), on = (nx, nz, from = h) => { const g = ground({ x: nx, y: from + EYE, z: nz }); return g !== null && Math.abs(g - from) <= STEP && !(solid && inside < 9 && solid(nx, g, nz) < Math.min(-.02, inside - .001)) ? g : null; }; let inside = 9, gone = false; dx /= n; dz /= n; const l = Math.hypot(dx, dz); if (l < 1e-7) return null;
  const go = (a, k) => { const c = Math.cos(a) * k, s = Math.sin(a) * k, nx = x + dx * c - dz * s, nz = z + dx * s + dz * c, g = on(nx, nz); if (g === null) return false; x = nx; z = nz; h = g; return gone = true; };
  const px = dx, pz = dz;
  for (let i = 0; i < n; i++) {
    if (solid) { dx = px; dz = pz; inside = solid(x, h, z); if (inside < SOFT) { const e = .02, gx = solid(x + e, h, z) - solid(x - e, h, z), gz = solid(x, h, z + e) - solid(x, h, z - e), q = Math.hypot(gx, gz) || 1, nx = gx / q, nz = gz / q, to = dx * nx + dz * nz;
      if (to < 0) { const k = Math.max(0, inside / SOFT), tx = dx - nx * to, tz = dz - nz * to, t = Math.hypot(tx, tz), much = t > l * .1 ? Math.max(1, (1 - k) * Math.max(t, l * .6) / t + k) : 1; dx = tx * much + nx * to * k; dz = tz * much + nz * to * k; } if (Math.hypot(dx, dz) < l * .02) break; } }
    const side = mind.side || 1, some = list => list.some(t => { const a = t * side; if (!go(a, Math.max(.3, Math.cos(a)))) return false; if (a) mind.side = Math.sign(a); return true; }); if (some(EASY)) continue;
    const m = Math.hypot(dx, dz), fx = dx / m, fz = dz / m; let led = 0; for (const d of ASIDE) { for (const s of [side, -side]) { let g = h, ok = true; for (let q = .1; ok && q <= d + .01; q += .1) { g = on(x - fz * s * q, z + fx * s * q, g); ok = g !== null; } if (ok && on(x - fz * s * d + fx * .3, z + fx * s * d + fz * .3, g) !== null) { led = s; break; } } if (led) break; }
    if (led && go(led * Math.PI / 2, .6)) mind.side = led; else if (!some(HARD)) break;
  }
  return gone ? { x, z, h } : null;
}

/** The way from one place to another, round whatever is in between: a list of corners, or null. When the goal cannot be reached it ends as near to it as one gets. */
export function route(ground, from, to, most = 6000) {
  const G = .25, key = (i, j, y) => `${i},${j},${Math.round(y / 1.2)}`, start = ground(from); if (start === null) return null;
  const on = (x, z, y) => { const g = ground({ x, y: y + EYE, z }); return g !== null && Math.abs(g - y) <= STEP ? g : null; }, left = (x, z, y) => Math.hypot(to.x - x, to.z - z) + 2 * Math.abs(to.h - y);
  const tight = (x, z, y) => [[.3, 0], [-.3, 0], [0, .3], [0, -.3]].filter(([i, j]) => on(x + i, z + j, y) === null).length; // how close to walls and edges: the way keeps to the middle where it can
  const clear = (a, b) => { const most = Math.max(a.tight, b.tight); const n = Math.ceil(Math.hypot(b.x - a.x, b.z - a.z) / .1); let y = a.y; for (let i = 1; i <= n; i++) { const g = on(a.x + (b.x - a.x) * i / n, a.z + (b.z - a.z) * i / n, y); if (g === null || tight(a.x + (b.x - a.x) * i / n, a.z + (b.z - a.z) * i / n, g) > most) return false; y = g; } return Math.abs(y - b.y) < .3; };
  const first = { tight: tight(from.x, from.z, start), i: 0, j: 0, x: from.x, z: from.z, y: start, d: 0, back: null, done: false }, seen = new Map([[key(0, 0, start), first]]); let open = [first], best = first, near = left(first.x, first.z, start), count = 0; first.f = near;
  while (open.length && count++ < most) { let at = 0; for (let k = 1; k < open.length; k++) if (open[k].f < open[at].f) at = k; const a = open[at]; open[at] = open[open.length - 1]; open.pop(); if (a.done) continue; a.done = true;
    const l = left(a.x, a.z, a.y); if (l < near) { near = l; best = a; } if (l < G) break;
    for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const x = from.x + (a.i + i) * G, z = from.z + (a.j + j) * G, y = on(x, z, a.y); if (y === null) continue; const near = tight(x, z, y), d = a.d + G * Math.hypot(i, j) * (1 + near * .6), k = key(a.i + i, a.j + j, y), old = seen.get(k); if (old && old.d <= d + 1e-6) continue; const b = { tight: near, i: a.i + i, j: a.j + j, x, z, y, d, back: a, done: false, f: d + left(x, z, y) }; seen.set(k, b); open.push(b); } }
  const line = []; for (let a = best; a; a = a.back) line.unshift(a); if (near < .4) { const g = on(to.x, to.z, best.y); if (g !== null) line.push({ x: to.x, z: to.z, y: g, tight: tight(to.x, to.z, g) }); }
  const out = []; for (let i = 0; i < line.length - 1;) { let j = Math.min(line.length - 1, i + 40); while (j > i + 1 && !clear(line[i], line[j])) j--; out.push(line[j]); i = j; } out.length && (out.far = best.d); return out.length ? out : null;
}

/** The floor without what furniture covers, for finding a way; whoever stands in the middle of a piece may leave it. */
export const around = (ground, solid, from) => { if (!solid) return ground; const stuck = solid(from.x, from.y - EYE, from.z) < .05; return p => { const g = ground(p); return g === null || solid(p.x, g, p.z) < .02 && !(stuck && Math.hypot(p.x - from.x, p.z - from.z) < 1) ? null : g; }; };

/** Where a ray meets the floor: { x, z, h }, or null. */
export function meets(ground, o, d, most = 14) {
  for (let t = .3, was = o.y; t < most; t += .06) { const x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t, g = ground({ x, y: y + EYE, z }); if (g !== null && y <= g && was > g - .02) return { x, z, h: g }; was = y; } return null;
}
