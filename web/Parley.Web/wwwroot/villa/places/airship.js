// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The airship: what the game needs to know about this world (docs/world-contract.md).
// Its model, light and scripts are in mockups/worlds (airship.js, airship-source). x is to starboard, the nose points to -z.
import { inWater } from '../seats.js';
import { along, between, box } from '../walk.js';

const UP = 3.1, ROOF = 21.22, CAR = [-10.5, 19.4], BASKET = [10.6, -8.3], TUB = [1.7, 24.95];
const len = Math.hypot(5.65, 3.85), D = [5.65 / len, -3.85 / len], DIR = Math.atan2(D[0], D[1]); // from the war room out to the basket
const polar = (c, r, a) => [c[0] + r * Math.sin(a), c[1] + r * Math.cos(a)], deg = Math.PI / 180;
const dist = (p, c) => Math.hypot(p.x - c[0], p.z - c[1]);

const rooms = {
  basket: { door: [BASKET[0] - D[0] * 3.1, -.6, BASKET[1] - D[1] * 3.1], inside: p => p.y < 2.6 && dist(p, BASKET) < 3.1, name: 'the basket', shut: 'The gangway is folded up. Everyone can see who is out there, but not hear them.', bell: true,
    out: [4.9, -4.42], outY: -.6, exit: [BASKET[0] - D[0] * 1.5, 1.0, BASKET[1] - D[1] * 1.5], via: [7.6, 1.1, -6.25], look: [0, 1.1, 0], back: [0, 1.1, 0],
    y: -.55, ground: p => dist(p, BASKET) < 1.12 ? -.55 : null, spots: [180, 135, 225, 90, 270, 45, 315, 0].map(a => polar(BASKET, .96, DIR + a * deg)), seen: () => true, light: [[.60, .64, .70], [.95, .80, .58], [-.62, .60, -.30]] },
  engine: { door: [-8.3, 0, 19.4], inside: p => p.y < 3 && p.x < -8.3, name: 'the engine car', shut: 'The green door is shut. Through its porthole you can see who is inside, but the engine covers every word.',
    out: [-7.5, 19.4], exit: [-9.0, 1.6, 19.4], via: [-8.6, 1.66, 19.4], look: [-11.6, 1.5, 19.0], back: [0, 1.4, 19.6],
    y: .05, ground: p => { const u = p.x - CAR[0], v = CAR[1] - p.z; return u > -.72 && u < (v > .9 ? .72 : 1) && v > -1.85 && v < 2.55 ? .05 : null; }, spots: [[.65, -.1], [-.2, .3], [.55, -.9], [-.35, -.6], [.45, .75], [-.3, 1.1], [-.3, -1.4], [.4, 1.55]].map(([u, v]) => [CAR[0] + u, CAR[1] - v]),
    seen: h => h.x < -5 && h.y < 3, light: [[.44, .37, .29], [.95, .72, .44], [-.75, .6, .1]] },
  bath: { door: [0, UP, 21.35], inside: p => p.y > 4 && p.y < 9 && p.z > 21.35, name: 'the ballast bath', shut: 'The wheel on the door is turned. Through the porthole you can see who is inside, but not hear them.', swim: true,
    out: [0, 20.7], outY: UP, exit: [0, UP + 1.6, 21.95], via: [0, UP + 1.66, 21.8], look: [1.7, UP + 1.0, 25], back: [0, UP + 1.5, 10],
    y: UP, ground: p => p.x > -2.75 && p.x < 3.65 && p.z > 21.95 && p.z < 26.2 && dist(p, TUB) > 2.0 && !(p.x < -.3 && p.z > 25.5) && !(p.x < -2.2 && p.z < 22.6) ? UP : null, spots: [[0, 22.3], [1.1, 22.3], [2.2, 22.3], [-1.5, 22.6], [-1.4, 23.5], [-2.3, 23.3], [-1.3, 24.5], [-2.2, 24.3], [3.3, 22.4]],
    seen: h => h.z > 12 && h.y > 4 && h.y < 7, light: [[.56, .52, .45], [.72, .62, .46], [.75, .5, -.45]] }
};

/* The floor under a place, or null where there is none: no furniture, only what must stop you (docs/world-contract.md). p.y is eye height; here y points to the nose. */
const floor = p => {
  const x = p.x, y = -p.z, at = p.y - 1.66, ax = Math.abs(x), nose = (w, l) => y < .4 ? ax < w : Math.hypot(x / w, (y - .4) / l) < 1;
  if (x < -4.9 && x > -6.42 && y < 1.35 && y >= -4.12) { const h = UP * Math.min(1, Math.max(0, (1.3 - y) / 5.4)); return Math.abs(h - at) < 1 && (x < -5.1 || h < .6 || h > 3) ? h : at < 1 && h > 2 && ax < 6.2 ? 0 : null; } // the stair: one walks under its high end, not into its low one, and its handrail keeps one from stepping off sideways
  if (at > 15) return ax < 1.95 && y > -20.1 && y < -11.7 ? ROOF : null;
  if (at > 1.6) {
    const d = dist(p, TUB), step = TUB[0] - x; // the great tub: two steps up on its port side, the rim, and down into the water
    if (d < 1.82) return UP + .72 - 1.12 * between(.25, 1, 1.82 - d); if (step > 1.5 && step < 2.5 && Math.abs(p.z - TUB[1]) < .68) return UP + (step < 1.8 ? .72 : step < 2.14 ? .48 : .24);
    return y > -6.4 && y <= -4.05 && ax < 6.25 || y <= -6.3 && y > -6.8 && x > -2.2 && x < -.92 || y <= -6.7 && y > -21.5 && x > -2.15 && x < 1.1 || y <= -21.4 && y > -22.2 && ax < .62 || box(x, y, -2.75, 3.65, -26.5, -21.95) ? UP : null; // the balcony, the way through the hull, the bath
  }
  if (y > -6.4) { // the war room, down in steps towards the bow
    if (y <= .4 && ax < 6.2 && (y > -5.95 || ax < 2.8) || y < 2.6 && nose(6.1, 5.85) || nose(4.15, 3.8)) return 0; if (nose(6.1, 5.85)) return ax > 3.6 && y < 3.4 ? y < 3 ? -.2 : -.4 : nose(4.55, 4.2) ? -.3 : -.6; }
  if (along(x, -y, [4.2, -3.95], BASKET, .6) !== null || dist(p, BASKET) < 1.3) return -.58; // the gangway and the basket
  if (y <= -6.3 && y > -6.9) return ax < 2.8 ? 0 : null;
  if (y <= -6.8 && y > -16.85) return ax < 4.45 && Math.hypot(x, y + 11.8) > 1.17 ? 0 : null; // the lounge, but for the opening in its floor
  if (y <= -16.8 && y > -17.4) return ax < 1.5 ? 0 : null;
  if (y <= -17.3 && y > -21.4 && ax < 3.4) return 0; // the open deck
  if (x <= -3.3 && x > -9.8 && Math.abs(y + 19.4) < (x > -8.2 ? .58 : .48)) return 0;
  return box(x - CAR[0], y + CAR[1], -1.15, 1, -2.3, 2.6) ? .05 : null; // the engine car
};

/* Seats: x, z, height, the way one faces (degrees, 0 is aft, 90 starboard), how far in front one stands up. */
const seat = (zone, x, y, z, a, up, floor, extra = {}) => { const f = [Math.sin(a * deg), Math.cos(a * deg)]; return { zone, x, y, z, yaw: a * deg, look: [x + f[0] * 2.4, y + .45, z + f[1] * 2.4], out: [x + f[0] * up, floor, z + f[1] * up], ...extra }; };
const seats = [
  // the seven cane chairs at the war table
  ...[[-1, -1.8, 0], [1, -1.8, 0], [-1.94, .35, -90], [1.94, -.55, 90], [1.94, .75, 90], [-.85, 1.8, 180], [.85, 1.8, 180]].map(([x, y, a]) => { const s = Math.sin(a * deg), c = Math.cos(a * deg), q = seat('', x + .52 * s, .46, -(y - .52 * c), 180 + a, -.72, 0); q.look = [0, .9, 0]; return q; }),
  // the two round sofas at the open floor in the lounge
  ...[-40, -13, 13, 40, 140, 167, 193, 220].map(a => { const [x, z] = polar([0, 11.8], 2.66, (90 + a) * deg); return seat('', x, .46, z, 270 + a, .72, 0); }),
  seat('', 2.55, .45, 16.35, 180, .75, 0), seat('', 3.55, .45, 16.35, 180, .75, 0),
  // balcony and roof
  ...[[4.25, 5.95], [5.15, 5.95], [-3.35, 5.95], [-4.15, 5.95]].map(([x, z]) => seat('', x, UP + .45, z, 180, .8, UP)),
  ...[13.45, 14.35, 16.8, 17.6].map(z => seat('', -1.45, ROOF + .45, z, 90, .72, ROOF)),
  // round the basket, but for the way in and the map
  ...[50, 95, 135, 225, 265, 310].map(a => { const [x, z] = polar(BASKET, 1.42, DIR + a * deg); return seat('basket', x, -.1, z, DIR / deg + a + 180, .5, -.55); }),
  ...[-1.3, -.5, .4, 1.3].map(v => seat('engine', CAR[0] - 1.06, .47, CAR[1] - v, 90, .62, .05)), seat('engine', CAR[0] + 1.06, .47, CAR[1] - 1.7, 270, .62, .05),
  // in the tub, up to the chest: the floor of it cannot be seen
  ...[270, 210, 155, 100].map(a => { const [x, z] = polar(TUB, 1.28, a * deg), o = polar(TUB, 2.12, { 270: 235, 210: 210, 155: 180, 100: 145 }[a] * deg); return inWater({ zone: 'bath', x, y: UP + .16, z, yaw: Math.atan2(TUB[0] - x, TUB[1] - z), look: [TUB[0], UP + .95, TUB[1]], out: [o[0], UP, o[1]] }, .45, .55); })
];

const walls = { // the live flat maps
  basket: { at: [BASKET[0] + D[0] * 1.52, 1.0, BASKET[1] + D[1] * 1.52], w: 1.12, yaw: DIR + Math.PI, lean: 0, light: '#f4ead8' },
  engine: { at: [CAR[0], 1.62, 16.64], w: 1.42, yaw: 0, lean: 0, light: '#e9d2ac' },
  bath: { at: [-2.9, UP + 1.78, 24.0], w: 1.35, yaw: Math.PI / 2, lean: .05, light: '#eadfca' }
};

/* What one is led round: the heart of each large piece, well inside its outline (docs/world-contract.md). Everything small lets one through. */
const cores = [
  { at: [0, 0], w: 3.7, d: 3.45, yaw: 0, r: .3 }, // the war table
  ...[-1, 1].flatMap(s => [-42, -31.5, -21, -10.5, 0, 10.5, 21, 31.5, 42].map(a => ({ at: polar([0, 11.8], 2.8, (90 * s + a) * deg), r: .25 }))), // the round sofas
  { at: [2.98, 8.47], w: .9, d: 1.35, yaw: 128 * deg, r: .2 }, // the piano
  { at: [-3.3, 14.97], w: 1.5, d: .15, yaw: 0, r: .05 }, { at: [-4.38, 15.8], w: .15, d: 1.5, yaw: 0, r: .05 }, { at: [3.1, 16.38], w: 1.5, d: .35, yaw: 0, r: .1 }, // the bar and the sofa beside the deck
  { at: [4.7, 5.97], w: 1.35, d: .35, yaw: 0, r: .1, y: UP }, { at: [-3.75, 5.97], w: 1.15, d: .35, yaw: 0, r: .1, y: UP }, // on the balcony
  { at: [-1.47, 13.9], w: .35, d: 1.45, yaw: 0, r: .1, y: ROOF }, { at: [-1.47, 17.2], w: .35, d: 1.25, yaw: 0, r: .1, y: ROOF } // on the roof
];

export default {
  floor, cores, pools: [{ zone: 'bath', at: TUB, r: 1.63, y: UP + .60 }],
  id: 'airship', name: 'the airship', scripts: ['/world/pieces.js', '/world/men.js', '/world/airship.js'],
  load: (Core, THREE, addons, game, step) => Core.airshipLoad(game === 'italy', step),
  build: (Core, K, kit, A, font) => { Core.noCast = true; return Core.airship(K, kit, A, font); },
  arrive: [[1.4, 4.6], [-1.6, 4.6], [2.6, 4.2], [-2.6, 4.2], [0, 5.2], [3.6, 3.2], [-3.6, 3.2], [.5, 3.7], [-.5, 6], [4.6, 2.2], [-4.6, 1.6], [.9, 6]], face: [0, 1.3, -2],
  rooms, seats, walls, light: [[.60, .63, .68], [.95, .80, .58], [-.62, .60, -.30]], table: 2.2, test: 'bath',
  trips: [{ near: p => p.y > 4 && p.y < 7 && Math.hypot(p.x - 1.0, p.z - 13.65) < 1.1, title: 'The little lift goes to the roof terrace.', go: 'Go up to the roof', to: [.9, ROOF, 13.65], look: [0, ROOF + 1.5, 0] }, { near: p => p.y > 20 && Math.hypot(p.x - 1.2, p.z - 13.65) < 1.2, title: 'The little lift goes back down.', go: 'Go down', to: [.5, UP, 13.65], look: [0, UP + 1.5, 6] }],
  largest: { land: 3584, inside: 1536, outside: 1536, far: 1400, clouds: 768, oak: 512, map: 800 }
};
