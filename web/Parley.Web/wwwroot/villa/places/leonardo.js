// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The flying ship after Leonardo da Vinci: what the game needs to know about this world (docs/world-contract.md).
// Its model, light and scripts are in mockups/worlds (leonardo.js, airship.js, airship-source/leonardo.py). x is to starboard, the bow points to -z.
import { along, between } from '../walk.js';

const BASKET = [10.4, -8.6], CART = [-11.2, 11.8], BATH = [0, 32.4], TUB = [0, 32.7];
const len = Math.hypot(5.4, 4.1), D = [5.4 / len, -4.1 / len], DIR = Math.atan2(D[0], D[1]), deg = Math.PI / 180; // from the hall out to the basket
const polar = (c, r, a) => [c[0] + r * Math.sin(a), c[1] + r * Math.cos(a)], dist = (p, c) => Math.hypot(p.x - c[0], p.z - c[1]);

const rooms = {
  basket: { door: [BASKET[0] - D[0] * 3.2, 0, BASKET[1] - D[1] * 3.2], inside: p => p.y < 2.6 && dist(p, BASKET) < 3.2, name: 'the basket', shut: 'The bridge is folded up. Everyone can see who is out there, but not hear them.', bell: true,
    out: [5.0, -4.5], exit: [BASKET[0] - D[0] * 1.5, 1.5, BASKET[1] - D[1] * 1.5], via: [7.4, 1.66, -6.32], look: [0, 1.1, 0], back: [0, 1.1, 0],
    y: 0, ground: p => dist(p, BASKET) < 1.12 ? 0 : null, spots: [180, 135, 225, 90, 270, 45, 315, 0].map(a => polar(BASKET, .96, DIR + a * deg)), seen: () => true, light: [[.60, .60, .60], [.95, .80, .58], [-.62, .60, -.30]] },
  cart: { door: [-8.05, 0, 11.8], inside: p => p.y < 3 && p.x < -8.05, name: 'the covered cart', shut: 'The plank door is barred. Through the gun ports you can see who is inside, but not hear them.',
    out: [-6.4, 11.8], exit: [-8.7, 1.6, 11.8], via: [-7.8, 1.66, 11.8], look: [-13, 1.35, 11.8], back: [0, 1.4, 11.8],
    y: 0, ground: p => { const d = dist(p, CART); return d < 1.7 && d > 1.0 ? 0 : null; }, spots: [90, 45, 135, 0, 180, 315, 225, 270].map(a => polar(CART, 1.35, a * deg)), seen: h => h.x < -4 && h.y < 3, light: [[.46, .38, .28], [.95, .72, .44], [.3, .9, .1]] },
  bath: { door: [0, 0, 25.5], inside: p => p.y < 3 && p.z > 25.5, name: 'the bathhouse', shut: 'The bridge is pulled up. You can see who is in the bath, but not hear them.', swim: true,
    out: [0, 24.2], exit: [0, 1.6, 27.4], via: [0, 1.66, 26.2], look: [0, 1.1, 34], back: [0, 1.5, 15],
    y: 0, ground: p => { const d = dist(p, BATH), x = Math.abs(p.x); return (d < 4.45 || x < .5 && p.z > 27.2 && p.z < 29) && dist(p, TUB) > 2.55 && Math.hypot(x - 3.35, p.z - 35.15) > 1.25 && !(x < .85 && p.z > 29.05 && p.z < 33) ? 0 : null; },
    spots: [[0, 28.3], [1.1, 28.4], [-1.1, 28.4], [2.2, 29.2], [-2.2, 29.2], [3.0, 30.3], [-3.0, 30.3], [3.4, 31.6], [-3.4, 31.6]], seen: h => h.z > 12 && h.y < 4, light: [[.60, .53, .43], [.80, .66, .48], [-.62, .5, -.42]] }
};

/* The floor under a place, or null where there is none: no furniture, only what must stop you (docs/world-contract.md). p.y is eye height; here y points to the bow. */
const UP = 3.1, floor = p => {
  const x = p.x, y = -p.z, at = p.y - 1.66, ax = Math.abs(x);
  if (x < -4.47 && x > -5.98 && y < 1.35 && y >= -4.12) { const h = UP * Math.min(1, Math.max(0, (1.3 - y) / 5.4)); if (Math.abs(h - at) < 1) return h; if (at < 1.6) return h > .5 ? null : h; } // the stair, solid underneath
  if (at > 1.6) return y > (ax < 1.6 ? -5.9 : -6.35) && y <= -4.05 && ax < 5.95 ? UP : null; // the balcony, as far as the hanging map
  if (dist(p, BASKET) < 1.35 || along(x, p.z, [BASKET[0] - D[0] * (len + .7), BASKET[1] - D[1] * (len + .7)], BASKET, .6) !== null) return 0;
  if (dist(p, CART) < 1.8 || x < -4.6 && x > -9.6 && Math.abs(p.z - CART[1]) < (x > -7.9 ? .58 : .46)) return 0;
  if (p.z > 28.9) { // the great tub: three steps up, the rim, and down into the water
    const d = dist(p, TUB); if (d < 2.5) return 1 - 1.25 * between(.3, .95, 2.5 - d); if (ax < .78 && p.z > 29.2 && p.z < 30.4) return p.z < 29.52 ? .26 : p.z < 29.82 ? .52 : p.z < 30.12 ? .78 : 1; }
  if (p.z > 23.35) return Math.hypot(ax - 3.35, p.z - 35.15) < 1.3 ? null : /* the hot and the cold tub */ ax < .63 && p.z < 28.4 || dist(p, BATH) < 4.75 ? 0 : null; // the bridge to the bathhouse
  if (Math.hypot(x, y + 11.8) < 1.34 || Math.hypot(x, y + 21.2) < 1.1) return null; // the opening in the floor, and the great fire
  return y > 0 ? Math.hypot(x / 6.05, y / 7.1) < 1 ? 0 : null : ax < 6.1 - 2.4 * between(0, 26, -y) ? 0 : null;
};

/* Seats: x, height, z, the way one faces (degrees, 0 is aft, 90 starboard), how far in front one stands up. */
const seat = (zone, x, y, z, a, up, floor, extra = {}) => { const f = [Math.sin(a * deg), Math.cos(a * deg)]; return { zone, x, y, z, yaw: a * deg, look: [x + f[0] * 2.4, y + .45, z + f[1] * 2.4], out: [x + f[0] * up, floor, z + f[1] * up], ...extra }; };
const ring = (zone, c, r, y, up, list) => list.map(a => { const [x, z] = polar(c, r, a * deg); return seat(zone, x, y, z, a + 180, up, 0); }); // benches in a circle, all facing its middle
const seats = [
  ...ring('', [0, 11.8], 2.86, .48, .82, [50, 77, 103, 130, 230, 257, 283, 310]), // round the opening in the lounge
  ...ring('basket', BASKET, 1.41, .39, .5, [50, 95, 135, 225, 265, 310].map(a => DIR / deg + a)),
  ...ring('cart', CART, 2.22, .48, .72, [-52, -28, -4, 20, 44, 136, 160, 184, 208, 232].map(a => a + 180)),
  ...ring('bath', BATH, 4.85, .45, .75, [112, 95, 28, -112, -98, -28])
];

const walls = { // the live flat maps
  hall: { at: [0, 4.55, 6.316], w: 2.4, yaw: Math.PI, lean: 0, light: '#eedfc4', bare: true }, // the big one, on the balcony
  basket: { at: [BASKET[0] + D[0] * 1.5, 1.55, BASKET[1] + D[1] * 1.5], w: 1.12, yaw: DIR + Math.PI, lean: 0, light: '#f4ead8' },
  cart: { at: [-13.0, 1.36, 11.8], w: 1.12, yaw: Math.PI / 2, lean: .28, light: '#e9cfa4', legs: .8 },
  bath: { at: [0, 1.74, 37.2], w: 1.3, yaw: Math.PI, lean: .05, light: '#f0e0c4', legs: 1.1 }
};

/* What one is led round: the heart of each large piece, well inside its outline (docs/world-contract.md). Everything small lets one through. */
const cores = [
  { at: [0, 0], w: 3.7, d: 3.45, yaw: 0, r: .3 }, // the war table
  ...[-1, 1].flatMap(s => [-42, -31.5, -21, -10.5, 0, 10.5, 21, 31.5, 42].map(a => ({ at: polar([0, 11.8], 2.92, (90 * s + a) * deg), r: .27 }))), // the round benches
  { at: [-3.1, 19], r: .25 }, { at: [3.1, 19], r: .25 }, // the capstans
  { line: [[-3, 21.5], [-3, 23]], r: .16 }, { line: [[3, 21.5], [3, 23]], r: .16 }, // the great wheels that turn the sails
  { at: CART, r: .55 }, // the table in the cart
  { at: [3.95, 5.42], w: 1.75, d: .55, yaw: 0, r: .15 }, // the viola organista
  { at: [-3.35, 5.3], r: .58 }, // the water clock
  { at: [5.35, 1.5], w: .6, d: .7, yaw: 60 * deg, r: .2 }, // the drum cart
  { at: [-2.75, 8.35], w: .25, d: .95, yaw: -42 * deg, r: .1 }, // the lion
  { at: [2.0, 6.75], r: .2 }, { at: [-2.0, 6.75], r: .2 } // the knights
];

export default {
  floor, cores, pools: [{ zone: 'bath', at: TUB, r: 2.3, y: .85 }],
  id: 'leonardo', name: 'the flying ship', scripts: ['/world/pieces.js', '/world/men.js', '/world/airship.js', '/world/leonardo_inventions.js', '/world/leonardo.js'],
  load: (Core, THREE, addons, game, step) => Core.leonardoLoad(game === 'italy', step),
  build: (Core, K, kit, A, font) => { Core.noCast = true; return Core.leonardo(K, kit, A, font); },
  arrive: [[-.9, 3.5], [.9, 3.5], [-1.9, 3.5], [1.9, 3.5], [-3.6, 2.8], [3.6, 2.8], [0, 5.2], [-1.3, 5.2], [1.3, 5.2], [-1.2, -3.7], [1.2, -3.7], [3.6, -2.6]], face: [0, 1.3, -2],
  piano: { at: [3.95, 0, 5.35], yaw: Math.PI, sound: 'strings', name: 'The viola organista' }, // his viola organista: keys that press strings against a moving bow
  rooms, seats, walls, light: [[.60, .56, .50], [.95, .80, .58], [-.62, .60, -.30]], table: 2.2, test: 'bath',
  largest: { land: 3584, inside: 1536, outside: 1536, far: 1400, clouds: 768, oak: 512, map: 800 }
};
