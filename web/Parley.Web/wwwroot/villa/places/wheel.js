// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The Iron Wheel: a turning iron ship of 1901 above Europe at war (docs/world-contract.md).
// Its model, light and scripts are in mockups/worlds (wheel_world.js, hotel-source).
// Places are written as in the scripts that build it: [x, y], y towards the Earth; `along(s, t)` follows the rim.
import { arc, between, box, track, tub } from '../walk.js';
import { folderFonts } from '../folder.js';

/* The great war table with its new map, the large live map on the back wall and the clocks of falling cards (wheel_war.js, flipclock.js). For the ship with its first table
   and clock write false here, or open /villa/?w=wheel&table=first: that is the only switch, everything that differs is marked GRAND. */
const opened = performance.getEntriesByType('navigation')[0]; // the address as it was typed: the page soon writes a shorter one
const GRAND = !/[?&]table=first\b/.test(opened ? opened.name : location.href);

/* The lookout that casts off, with a telescope that works (wheel_adrift.js, telescope.js). For the ship with its first lookout write false here, or open /villa/?w=wheel&lookout=first. Everything that differs is marked ADRIFT. */
const ADRIFT = !/[?&]lookout=first\b/.test(opened ? opened.name : location.href);

/* The night pool under the front of the hall (wheel_pool.js): a stair at the front left, a round door that locks. For the ship without it write false here, or open /villa/?w=wheel&pool=first. Everything that differs is marked NIGHT. */
const NIGHT = !/[?&]pool=first\b/.test(opened ? opened.name : location.href);

/* The way outside (wheel_out.js, villa/space.js): the shell stands behind the gallery and is an airlock, with a ring of brass to float at behind the ship. For the ship with its shell at the end of the wing write false here, or open /villa/?w=wheel&out=first. Everything that differs is marked OUT. */
const OUT = ADRIFT && !/[?&]out=first\b/.test(opened ? opened.name : location.href), LOCK = [-2.45, 13.6], RING = [-2.45, 40], HELD = { y: 11.28, r: 2.34, wide: .28 }; // the middle of the shell and of the ring (x, z; as in Core.wheelOutPlan), and where one floats round it

const along = (s, t) => { const a = s / 119, r = 119 - t; return [r * Math.sin(a), 118 - r * Math.cos(a)]; };
const BATH = along(-24, 0), SHELL = along(23.2, 0), BALL = along(-13.6, 8.6), PIT = along(13.6, -1.35), VAULT = [-3.8, -12.9], EYE = 1.66, UP = 3.3, rad = Math.PI / 180;
const flat = ([x, y]) => [x, -y], at = ([x, y], h) => [x, h, -y], far = (p, c) => Math.hypot(p.x - c[0], p.z + c[1]), round = (c, r, az) => [c[0] + r * Math.sin(az * rad), c[1] + r * Math.cos(az * rad)]; // az: degrees from the Earth's side, to the right
const down = p => p.y < 3, rim = p => ({ s: Math.atan2(p.x, 118 + p.z) * 119, t: 119 - Math.hypot(p.x, 118 + p.z) });

/* The four places with a door. `ground` is the floor inside, or null where you cannot stand. */
const rooms = {
  bath: { door: [along(-18.65, 0)[0], 0, -along(-18.65, 0)[1]], inside: p => down(p) && rim(p).s < -18.65, name: 'the bathhouse', shut: 'The bathhouse is bolted. Look through the porthole in the door to see who is inside.', swim: true, y: 0,
    out: flat(along(-17.7, .1)), exit: at(along(-20.4, 0), 1.5), via: at(along(-19.1, 0), EYE), look: at(round(BATH, 2.5, -40), 1.1), back: at(along(-11, .2), 1.4),
    ground: p => { const s = Math.atan2(p.x, 118 + p.z) * 119, t = 119 - Math.hypot(p.x, 118 + p.z), r = far(p, BATH), a = (Math.atan2(p.x - BATH[0], -p.z - BATH[1]) / rad + 360) % 360, bench = a > 172 && a < 360; return s > -20.8 && s < -19.5 && Math.abs(t) < .5 || r < (bench ? 2.6 : 3.5) && far(p, along(-24.2, .1)) > 1.9 && far(p, [-22.5, -1.52]) > .5 ? 0 : null; },
    spots: [100, 78, 122, 55, 32, 10, 146, 348, 196, 325].map(a => flat(round(BATH, a > 172 ? 2.4 : 2.85, a))), seen: h => h.x < -11.5 && h.y < 3.2, light: [[.42, .32, .22], [1.05, .74, .46], [.1, .95, .15]] },
  shell: OUT ? { door: [LOCK[0], UP, LOCK[1] - 2.2], inside: p => p.y > 3.4 && p.z > LOCK[1] - 2.2, name: 'the shell', shut: 'The round door is screwed shut. The small lamps beside it show how many are outside.', y: UP,
    out: [LOCK[0], 8.9], outY: UP, exit: [LOCK[0], UP + 1.75, LOCK[1] - 1.75], via: [LOCK[0], UP + 1.5, LOCK[1] - 2.1], look: [LOCK[0], UP + 1.4, LOCK[1] + 2.4], back: [LOCK[0], UP + 1.3, 0],
    ground: p => p.y > 3.4 ? lockFloor(p) : null, spots: [[0, -.95], [.85, -.5], [-.85, -.5], [.95, .4], [-.95, .4], [.45, .75], [-.45, .75]].map(([x, z]) => [LOCK[0] + x, LOCK[1] + z]), seen: h => h.y > -1, light: [[.36, .26, .16], [1.0, .68, .38], [0, 1, 0]] } : { door: [along(20.7, 0)[0], 0, -along(20.7, 0)[1]], inside: p => down(p) && rim(p).s > 20.7, name: 'the shell', shut: 'The hatch is screwed shut. Look through its porthole to see who is inside.', y: 0,
    out: flat(along(18.2, 0)), exit: at(round(SHELL, 1.75, -88), 1.75), via: at(along(20.8, 0), 1.5), look: at(round(SHELL, 2.3, 0), 1.55), back: at(along(12, 0), 1.3),
    ground: p => { const r = far(p, SHELL); return r > .62 && r < 1.5 ? 0 : null; }, spots: [-90, -38, 14, 66, 118, 170, 222].map(a => flat(round(SHELL, 1.18, a))), seen: h => h.x > 13 && h.y < 3.2, light: [[.36, .26, .16], [1.0, .68, .38], [0, 1, 0]] },
  vault: { door: [-3.75, 0, 9.55], inside: p => down(p) && p.z > 9.55 && p.x < -1.2, name: 'the treaty vault', shut: 'The vault is locked. Look through the glass in the door to see who is inside.', y: 0,
    out: [-3.3, 8.3], exit: [-3.7, 1.6, 10.55], via: [-3.7, 1.5, 9.9], look: [-3.8, 1.5, 15.2], back: [-1, 1.4, 4],
    ground: p => { const r = far(p, VAULT), x = p.x, y = -p.z; return x > -6.25 && x < -1.35 && y > -15 && y < -10.45 && r > 1.22 && ![15, 87, 159, 231, 303].some(a => Math.hypot(x - VAULT[0] - 1.55 * Math.sin(a * rad), y - VAULT[1] + 1.55 * Math.cos(a * rad)) < .43) ? 0 : null; },
    spots: [[-3.75, -10.75], [-4.6, -10.75], [-2.2, -10.95], [-1.65, -11.6], [-5.95, -10.9], [-6.0, -12.9], [-5.9, -14.7], [-1.7, -14.4], [-4.5, -14.75], [-2.5, -14.75]].map(flat), seen: h => h.z > 4 && h.y < 3.2, light: [[.34, .25, .16], [1.0, .68, .40], [.05, 1, -.1]] },
  ball: { door: [along(-13.6, 5.2)[0], 0, -along(-13.6, 5.2)[1]], inside: p => { const q = rim(p); return down(p) && q.t > 5.2 && Math.abs(q.s + 13.6) < 5; }, name: 'the bathing ball', shut: 'The gate is closed. Everyone can see who is in there, but not hear them.', y: -.42, swim: true, bell: true,
    out: flat(along(-13.6, 4.5)), exit: at(round(BALL, 1.95, 184), 1.0), via: at(along(-13.6, 6), 1.5), look: at(round(BALL, 6, 0), 1.6), back: at(along(-11, -1), 1.3),
    ground: p => far(p, BALL) < 1.35 ? -.42 : null, spots: [180, 0, 90, 270, 45, 315, 135, 225].map(a => flat(round(BALL, a === 180 ? .6 : 1.1, a))), seen: () => true, light: [[.36, .34, .36], [.95, .62, .36], [-.9, .3, -.15]] },
  ...(ADRIFT ? { lookout: { door: [0, 0, -12], inside: p => down(p) && p.z < -13.9 && Math.abs(p.x) < 3.2, name: 'the lookout', gate: 'gate', shut: 'The lookout has cast off. Everyone can see who is out there, but not hear them.', y: 0, bell: true,
    out: [0, -11.2], exit: [0, 1.5, -14.3], via: [0, EYE, -13], look: [0, 1.35, -19], back: [0, 1.2, 0], ground: p => Math.hypot(p.x, p.z + 16.6) < 2.7 ? 0 : null,
    spots: [[-1.45, -16.1], [1.45, -16.3], [-1.75, -17.2], [-1.2, -15.1], [1.35, -15.2], [-.3, -15.6], [.5, -15.3], [0, -14.5]], seen: () => true, light: [[.33, .29, .27], [.85, .62, .42], [-.6, .5, .2]] } } : {}),
  ...(NIGHT ? { pool: { door: [1, -3.9, 5.05], inside: p => p.y < -1.3 && p.z < 4.98, name: 'the pool', shut: 'The round door is bolted. Look through its glass to see who is inside.', swim: true, y: -3.9,
    out: [1, 6.1], outY: -3.9, exit: [2.45, -2.3, 4.9], via: [1, -3.9 + EYE, 5.0], look: [.9, -2.65, -8], back: [-3, -1.4, 5.7], ground: p => { const h = lower(p); return h === undefined || p.z > 4.98 ? null : h; },
    spots: [[1, -3.3], [-.3, -3.2], [2.4, -3.3], [-1.6, -2.7], [3.7, -2.9], [-2.6, -1.8], [4.9, -2.2], [-3.9, -2.9], [5.2, 9.6], [-3.9, 9.6]].map(flat), seen: h => h.y < -.8 && h.z > 4.9, light: [[.10, .15, .22], [.42, .34, .28], [.3, .9, .2]] } } : {})
};

/* The shell behind the gallery: the passage, its round floor, and the place at the ring where one floats. */
function lockFloor(p) {
  const at = p.y - EYE, x = p.x - LOCK[0], z = p.z - LOCK[1], q = Math.hypot(p.x - RING[0], p.z - RING[1]);
  if (Math.abs(at - HELD.y) < 1) return Math.abs(q - HELD.r) < HELD.wide ? HELD.y : null;
  return Math.abs(at - UP) < .6 && (Math.abs(x) < .44 && z > -4.1 && z < -1 || Math.hypot(x, z) < 1.42 && Math.hypot(x, z) > .5 && z < 1.0) ? UP : null;
}

/* The stair and the pool hall below (hotel-source/wheelpool.py): the height of the floor, null where there is none, undefined above and beside them. */
const DIP = { zone: 'pool', at: [1.3, -4.0], r: 3.75, y: -4.06, rim: -3.855, wide: .34, climb: .3, floor: -3.9 };
function lower(p) {
  const x = p.x, y = -p.z, at = p.y - EYE, LOW = -3.9;
  if (at > 2) return undefined;
  const beside = Math.max(5.15 - p.z, p.z - 6.19), from = x + 5.85; // how far beside the stair, and how far down; its rails begin as a wedge, so that nobody is caught on their ends
  if (beside < Math.max(0, .14 - from) && from > 0 && x < -.5) { const h = LOW * Math.min(1, (x + 5.85) / 5.3); if (Math.abs(h - at) < .7) return h; if (at < -1.2) return null; }
  if (at > -1.2) return x < -2.15 && from > 0 && beside < Math.min(.28, .14 + from) ? null : undefined; // its handrail
  if (p.z > 4.75) return p.z < 5.2 ? Math.abs(x - 1) < .6 ? LOW : null : x > -.56 && x < 2.02 && p.z < 6.87 && (p.z < 6.19 || x > -.42) ? LOW : null; // the round door, and the landing behind it
  const bow = y < 9.6 ? 6.95 : y < 11.9 ? 6.95 * Math.pow(Math.sqrt(1 - ((y - 9.6) / 2.31) ** 2 || 0), .55) : 0; if (!bow || Math.abs(x) > bow) return null;
  if (x < -5.35 && y > 3.1 || x < -3.1 && y > -1.3 && y < 3.5) return null; // the wall on the left, and the niche with the shower
  return tub(Math.hypot(x - DIP.at[0], p.z - DIP.at[1]), DIP) ?? LOW;
}

/* The war table one may walk on (wheel_war.js): its size once the board of the game is laid on it, its height, and how high one stands at a place on it or on its steps (null: beside it).
   From the floor its edge is too high to step on, and from the top too high to step off: the way up and down are the two flights, a gentle slope for the feet. */
const TOP = { at: [0, 0], w: 6.2, d: 4.96, y: .54 }, HEART = { at: [0, 0], w: 6.6, d: 5.4, r: .4, y: -.73 }, steps = { run: .9, wide: 1.0, corner: 1.0 }; // y of its heart: it turns those aside who stand on the floor, and nobody who is on the steps or above
const onTable = (x, z) => { const X = TOP.w / 2 + .31, Z = TOP.d / 2 + .31, a = Math.abs(x); if (a < X && Math.abs(z) < Z) return TOP.y; return a < X + steps.run && Math.abs(z + Math.sign(x) * (Z - steps.corner)) < steps.wide / 2 ? TOP.y * Math.min(1, (X + steps.run - a) / (steps.run - .12)) : null; };

/* The floor under a place, or null where there is none: no furniture (that is in `cores`), only what must stop you (docs/world-contract.md). p.y is eye height, which tells the gallery from the hall below it. */
const pools = [{ zone: 'bath', at: [-23.93, -1.52], r: 1.42, y: .34, rim: .44, wide: .33, climb: .5, floor: 0 }, { zone: 'ball', at: flat(BALL), r: 1.62, y: .44, rim: .57, wide: .3, climb: .5, floor: 0 }, ...(NIGHT ? [DIP] : [])];
const BROOK = [[-15.55, -4], [-15.2, -2.4], [-15.35, -1], [-15.9, .1], [-16.2, 1.6], [-16, 2.6], [-15.7, 4.2]]; // x, z
const STAIR = [5.4, -5.05], floor = p => {
  if (NIGHT) { const h = lower(p); if (h !== undefined) return h; }
  if (GRAND && p.y - EYE < 2) { const h = onTable(p.x, p.z); if (h !== null) return h; }
  if (OUT && p.y > 3.4 && p.z > 9.6) return lockFloor(p);
  const x = p.x, y = -p.z, at = p.y - EYE, { s, t } = rim(p), w = Math.abs(s), H = [], turn = Math.hypot(x - STAIR[0], y - STAIR[1]);
  if (turn < 1.25) { const g = (Math.atan2(y - STAIR[1], x - STAIR[0]) / rad + 820) % 360; if (g < 336) H.push(UP * Math.min(1, (g + 8) / 330)); } // the spiral stair: all the way up in 330 degrees
  if (box(x, y, -7.2, 7.2, -9.7, -6.4) || box(x, y, 4.2, 6.6, -6.6, -5.9) && at > 2.6 || Math.hypot(x / 3, (y + 6.4) / .9) < 1 && y > -6.6) H.push(UP); // the gallery
  const pool = far(p, BATH), hall = box(x, y, -7.2, 7.2, -9.5, 9.75) || w > 6.9 && w < 18.6 && Math.abs(t) < 3.75 || box(x, y, ADRIFT ? -.84 : -1, ADRIFT ? .84 : 1, 9.2, 14.4) || Math.hypot(x, y - 16.6) < 2.7;
  if (hall && turn > 1.15) H.push(s < -14.5 && s > -16.7 && Math.abs(t - .9 * Math.sin(5.02)) < .72 ? .1 + .3 * Math.sin(Math.PI * Math.min(1, Math.max(0, (s + 16.6) / 2))) : 0); // the hall, its two wings with the bridge over the pond, the lookout
  if (s < -18.6 && s > -21.2 && Math.abs(t) < .55 || pool < 3.55 || !OUT && (w > 18.6 && s > 0 && s < 22 && Math.abs(t) < .55 || far(p, SHELL) < 1.75) || box(x, y, -4.3, -3.2, -10.8, -9.3) || box(x, y, -6.2, -1.4, -15, -10.45)) H.push(0); // the bathhouse, the shell, the vault
  if (s > -14.25 && s < -12.95 && t > 3.4 && t < 7 || far(p, BALL) < 2.6) H.push(0); // the bathing ball
  if (at < 2 && far(p, BALL) > 1.98 && far(p, BALL) < 3 && !(s > -14.25 && s < -12.95 && t < 6.9)) return null; // the ribs of the glass ball are at head height there
  if (at < 2) for (const q of pools) if (q !== DIP /* a storey below, see lower */) { const h = tub(Math.hypot(x - q.at[0], p.z - q.at[1]), q); if (h !== null) return h; } // over the rim and down into the water
  if (at < 1 && s < -14 && s > -17 && Math.abs(t) < 3.75 && H[0] === 0) { const q = track(x, p.z, BROOK).off; if (q < .4) return -.14 * (1 - between(.25, .4, q)); } // ankle-deep through the brook
  let best = null; for (const h of H) if (Math.abs(h - at) < .55 && (best === null || Math.abs(h - at) < Math.abs(best - at))) best = h; return best;
};

/* What furniture leaves you of the floor (walk.js): the hearts of the large pieces, smaller than what one sees. Chairs, plants, posts and lamps stop nobody. */
const cores = [
  GRAND ? HEART : { at: [0, 0], w: 3.4, d: 2.9, r: .6 }, // the war table
  ...(GRAND ? [{ line: [[-2.1, 9.35], [1.12, 9.42], [2.3, 9.75]], r: .4 }] : [{ at: [1.12, 9.35], r: .26 }]), // the large map, and beside it the gramophone: one smooth edge, so that nobody is caught between the two
  { at: flat(PIT), r: .36 }, { line: arc(flat(PIT), 2.05, 58, 302), r: .16 }, // the fire and its sofa, open towards the war
  { line: [9.6, 12, 14.4, 16.9].map(s => flat(along(s, 2.5))), r: .12 }, // the long table
  ...(NIGHT ? [{ at: [6.55, 1.0], w: .5, d: 1.7, r: .2, y: -3.9 }, { at: [6.55, -5.0], w: .5, d: 1.7, r: .2, y: -3.9 }, { at: [4.8, 4.6], w: 1.4, d: .3, r: .1, y: -3.9 }] /* by the pool: two loungers, a bench */ : [{ at: [-6.35, -7.3], w: 1.7, d: 3.5, r: .3 }]), { at: [6.1, -7.3], w: 1.5, d: 3.5, r: .3 }, // the two flower beds in the hall
  { line: [[-12.5, 2.75], [-10.6, 3.15]], r: .6 }, { line: [[-11.7, -1.95], [-9.8, -1.65]], r: .1 }, // in the garden: the pond and the red bench
  { line: [[1.6, 9.75], [6.6, 9.75]], r: .16 }, { at: [-5.2, 8.6], r: .45 }, // under the gallery: the bottles, and the open door of the vault
  OUT ? { at: LOCK, r: .3, y: UP } : { at: flat(SHELL), r: .3 }, { at: flat(VAULT), r: .85 },
  ...(ADRIFT ? [{ line: [[-.72, -16.83], [.02, -16.75]], r: .30 }, { at: [.5, -18.05], r: .28 }, { at: [1.5, -17.95], r: .26 }] : []) // on the lookout: the desk with the map, the glass, the telescope
];

/* Where one can sit. `up`: where one stands after getting up. */
const seat = (zone, p, y, floor, look, up) => ({ zone, x: p[0], y, z: -p[1], yaw: Math.atan2(look[0] - p[0], -(look[1] - p[1])), look: at(look, look[2]), out: [up[0], floor, -up[1]] });
const ring = (zone, c, r, up, y, floor, look, degs) => degs.map(a => seat(zone, round(c, r, a), y, floor, [...c, look], round(c, up, a)));
const seats = [
  ...[0, 1, 2, 3, 4, 5, 6].map(i => { const s = 10 + 1.2 * i; return seat('', along(s, 1.85), .47, 0, [...along(s, 6), 1.1], along(s, 1.0)); }), // the long table, with the war in front
  ...ring('', PIT, 2.02, 1.22, .45, 0, .8, [70, 105, 140, 180, 220, 255, 290]), // round the fire
  ...(GRAND ? [] /* the large map hangs in front of it */ : [-1.15, -.5, .15]).map(x => seat('', [x, -9.45], .46, 0, [0, 0, 1], [x, -8.7])), // the bench under the gallery
  ...[[-5.6, 150], [-3.9, 195], [-1.0, 172]].map(([x, a]) => { const d = [Math.sin(a * rad), -Math.cos(a * rad)]; return seat('', [x, -8.3], UP + .48, UP, [x + d[0] * 6, -8.3 + d[1] * 6, UP], [x + d[0] * .85, -8.3 + d[1] * .85]); }), // up on the gallery
  ...ring('bath', BATH, 3.3, 2.3, .46, 0, .9, [350, 333, 291, 249, 224, 184]),
  ...(OUT ? ring('shell', flat(LOCK), 1.88, 1.2, UP + .46, UP, UP + 1.15, [42, 73, 104, 134, 226, 256, 287, 318]) : ring('shell', SHELL, 1.88, 1.2, .46, 0, 1.15, [-45, -15, 15, 45, 135, 165, 195, 225])),
  ...[15, 87, 159, 231, 303].map(a => { const q = (r, b) => [VAULT[0] + r * Math.sin(b * rad), VAULT[1] - r * Math.cos(b * rad)]; return seat('vault', q(1.55, a), .49, 0, [...VAULT, 1.0], q(1.6, a + 36)); })
];

const wall = (c, r, az, h, w, light, more) => ({ at: at(round(c, r, az), h), w, yaw: -az * rad, lean: 0, light, ...more });
const walls = {
  ...(NIGHT && GRAND ? {} : { '': { at: [-5.74, 1.62, -4.244], w: 1.92, yaw: 62 * rad, lean: 0, light: '#d8c3a0' } }), // the easel in the hall, for whoever would rather not look down
  bath: wall(BATH, 3.72, 48, 1.62, 1.5, '#dcc8a8'), shell: OUT ? wall(flat(LOCK), 2.16, 270, UP + 1.62, 1.2, '#d9b98c') : wall(SHELL, 2.16, 90, 1.62, 1.2, '#d9b98c'), vault: { at: [-3.8, 1.66, 15.17], w: 1.75, yaw: Math.PI, lean: 0, light: '#dcbd90' }, ball: wall(BALL, 2.02, 90, 1.24, .95, '#cfc6bd', { lean: -.10, legs: .26 }), ...(GRAND ? { large: { at: [-.75, 1.80, 9.02], w: 2.85, yaw: Math.PI, lean: 0, light: '#d0bc98', bare: true } } : {}),
  ...(ADRIFT ? { lookout: { at: [-.35, 1.002, -16.75], w: 1.16, yaw: .10, lean: -(Math.PI / 2 - .30), light: '#c4b294', bare: true } } : {}), ...(NIGHT ? { pool: { at: [-1.4, -2.3, 4.96], w: 1.9, yaw: Math.PI, lean: 0, light: '#a8937a' } } : {}) }; // `large`: Core.wheelWar.map

export default {
  floor, cores, pools,
  ...(NIGHT ? { below: p => { const h = lower(p); return h !== undefined && h !== null && rooms.pool.inside(p) ? null : h; } } : {}), // the stair and the landing before the round door, for the demo's simulated players; into the room they go by its door
  span: 32, // how far from the door the simulated players of the demo may walk: to the bathhouse, the shell and the pool below
  id: 'wheel', name: 'the Iron Wheel', scripts: ['/world/pieces.js', '/world/purses.js', '/world/men.js', ...(GRAND ? ['/world/house_floor.js', '/world/wheel_war.js', '/world/flipclock.js'] : []), ...(ADRIFT ? ['/world/telescope.js', '/world/wheel_adrift.js'] : []), ...(OUT ? ['/world/wheel_out.js'] : []), ...(NIGHT ? ['/world/wheel_pool.js'] : []), '/world/wheel_world.js'], ...(GRAND ? { files: { europe: 'calm_floor' } } : {}),
  load: async (Core, THREE, addons, game, step) => (await Promise.all([Core.wheelLoad(step), GRAND && folderFonts()]))[0], once: true,
  build: (Core, K, kit, A, font) => { const S = Core.wheel(K, kit, A, font, GRAND); if (GRAND) { const { W, D } = S.board; Object.assign(TOP, { w: W, d: D, y: Core.wheelWar.y }); Object.assign(HEART, { w: W + .4, d: D + .4 }); } return S; },
  arrive: [[-.2, 3.5], [-1.9, 3.5], [1.6, 3.5], [-2.9, 3.4], [2.6, 3.4], [.7, 3.9], [-1.0, 3.9], [-2.4, 4.4], [1.6, 4.6], [-.2, 4.7], [-1.4, 4.9], [2.6, 4.5]], face: [0, 1.35, -3],
  ...(ADRIFT ? { drift: { room: 'lookout', part: p => p.y < 3 && Math.abs(p.x) < 3.2 ? p.z < -13.9 ? 'room' : p.z < -12 && Math.abs(p.x) < 1.2 ? 'bell' : '' : '' }, scope: { zone: 'lookout', at: [-.35, 1, -16.75] } } : {}),
  ...(NIGHT ? { water: { at: [-4.35, -2.9, -1.75], room: 'pool', bolt: true } } : {}), // one hears the shower, and a real bolt
  ...(OUT ? { space: { room: 'shell', at: LOCK, up: UP, ring: [...RING, HELD.y, HELD.r] } } : {}),
  rooms, seats, walls, light: [[.40, .33, .27], [.98, .72, .46], [-.55, .75, .15]], table: GRAND ? 3.4 : 2.15, ...(GRAND ? { top: TOP } : {}), test: 'bath', music: { at: [1.12, 0, 9.35], yaw: Math.PI }, // the gramophone, between the sofa and the bar under the gallery
  largest: { far: 3072, clear: 2560, ring: 1024, H: 2048, P: 1536, G: 1536, D: 1536, R: 1536, K: 1024 }, // the sizes of its pictures in the lighter look
  lighten: (K, S) => K.scene.traverse(o => { const m = o.material; if (m && m.uniforms) for (const u of Object.values(m.uniforms)) if (u.value && u.value.isTexture && u.value.anisotropy > 2) { u.value.anisotropy = 2; u.value.needsUpdate = true; } })
};
