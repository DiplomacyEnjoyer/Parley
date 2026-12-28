// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The flying ship after Leonardo da Vinci: what the game needs to know about this world (docs/world-contract.md).
// Its model, light and scripts are in mockups/worlds (leonardo.js, airship.js, airship-source/leonardo.py). x is to starboard, the bow points to -z.
import { inWater } from '../seats.js';

const BASKET = [10.4, -8.6], CART = [-11.2, 11.8], BATH = [0, 32.4], TUB = [0, 32.7];
const len = Math.hypot(5.4, 4.1), D = [5.4 / len, -4.1 / len], DIR = Math.atan2(D[0], D[1]), deg = Math.PI / 180; // from the hall out to the basket
const polar = (c, r, a) => [c[0] + r * Math.sin(a), c[1] + r * Math.cos(a)], dist = (p, c) => Math.hypot(p.x - c[0], p.z - c[1]);

const rooms = {
  basket: { name: 'the basket', go: 'Walk out to it', shut: 'The bridge is folded up. Everyone can see who is out there, but not hear them.', bell: true,
    near: p => p.y < 2.6 && Math.hypot(p.x - 5.6, p.z + 4.95) < 1.3, out: [5.0, -4.5], exit: [BASKET[0] - D[0] * 1.5, 1.5, BASKET[1] - D[1] * 1.5], via: [7.4, 1.66, -6.32], look: [0, 1.1, 0], back: [0, 1.1, 0],
    y: 0, ground: p => dist(p, BASKET) < 1.12 ? 0 : null, spots: [180, 135, 225, 90, 270, 45, 315, 0].map(a => polar(BASKET, .96, DIR + a * deg)), seen: () => true, light: [[.60, .60, .60], [.95, .80, .58], [-.62, .60, -.30]] },
  cart: { name: 'the covered cart', go: 'Go in', shut: 'The plank door is barred. Through the gun ports you can see who is inside, but not hear them.',
    near: p => p.y < 3 && Math.abs(p.z - 11.8) < .9 && p.x < -4.4 && p.x > -8, out: [-6.4, 11.8], exit: [-8.7, 1.6, 11.8], via: [-7.8, 1.66, 11.8], look: [-13, 1.35, 11.8], back: [0, 1.4, 11.8],
    y: 0, ground: p => { const d = dist(p, CART); return d < 1.7 && d > 1.0 ? 0 : null; }, spots: [90, 45, 135, 0, 180, 315, 225, 270].map(a => polar(CART, 1.35, a * deg)), seen: h => h.x < -4 && h.y < 3, light: [[.46, .38, .28], [.95, .72, .44], [.3, .9, .1]] },
  bath: { name: 'the bathhouse', go: 'Go over', shut: 'The bridge is pulled up. You can see who is in the bath, but not hear them.', swim: true,
    near: p => p.y < 3 && Math.abs(p.x) < 1.2 && p.z > 22.9 && p.z < 25.6, out: [0, 24.2], exit: [0, 1.6, 27.4], via: [0, 1.66, 26.2], look: [0, 1.1, 34], back: [0, 1.5, 15],
    y: 0, ground: p => { const d = dist(p, BATH), x = Math.abs(p.x); return (d < 4.45 || x < .5 && p.z > 27.2 && p.z < 29) && dist(p, TUB) > 2.55 && Math.hypot(x - 3.35, p.z - 35.15) > 1.25 && !(x < .85 && p.z > 29.05 && p.z < 33) ? 0 : null; },
    spots: [[0, 28.3], [1.1, 28.4], [-1.1, 28.4], [2.2, 29.2], [-2.2, 29.2], [3.0, 30.3], [-3.0, 30.3], [3.4, 31.6], [-3.4, 31.6]], seen: h => h.z > 12 && h.y < 4, light: [[.60, .53, .43], [.80, .66, .48], [-.62, .5, -.42]] }
};

/* Seats: x, height, z, the way one faces (degrees, 0 is aft, 90 starboard), how far in front one stands up. */
const seat = (zone, x, y, z, a, up, floor, extra = {}) => { const f = [Math.sin(a * deg), Math.cos(a * deg)]; return { zone, x, y, z, yaw: a * deg, look: [x + f[0] * 2.4, y + .45, z + f[1] * 2.4], out: [x + f[0] * up, floor, z + f[1] * up], ...extra }; };
const ring = (zone, c, r, y, up, list) => list.map(a => { const [x, z] = polar(c, r, a * deg); return seat(zone, x, y, z, a + 180, up, 0); }); // benches in a circle, all facing its middle
const seats = [
  // the seven folding chairs at the war table
  ...[[-1, -2.4, 0], [1, -2.4, 0], [-2.55, .35, -90], [2.55, -.55, 90], [2.55, .75, 90], [-.85, 2.4, 180], [.85, 2.4, 180]].map(([x, y, a]) => { const q = seat('', x, .48, -y, 180 + a, -.75, 0); q.look = [0, .9, 0]; return q; }),
  ...ring('', [0, 11.8], 2.5, .48, .82, [50, 77, 103, 130, 230, 257, 283, 310]), // round the opening in the lounge
  ...ring('basket', BASKET, 1.41, .39, .5, [50, 95, 135, 225, 265, 310].map(a => DIR / deg + a)),
  ...ring('cart', CART, 2.22, .48, .72, [-52, -28, -4, 20, 44, 136, 160, 184, 208, 232].map(a => a + 180)),
  ...ring('bath', BATH, 4.85, .45, .75, [112, 95, 28, -112, -98, -28]),
  // in the great tub, up to the chest
  ...[90, 150, 210, 270].map(a => { const [x, z] = polar(TUB, 1.5, a * deg), o = polar(TUB, 2.75, a * deg); return inWater({ zone: 'bath', x, y: .34, z, yaw: Math.atan2(TUB[0] - x, TUB[1] - z), look: [TUB[0], 1.1, TUB[1]], out: [o[0], 0, o[1]] }, .87, .47); })
];

const walls = { // the live flat maps
  basket: { at: [BASKET[0] + D[0] * 1.5, 1.55, BASKET[1] + D[1] * 1.5], w: 1.12, yaw: DIR + Math.PI, lean: 0, light: '#f4ead8' },
  cart: { at: [-13.0, 1.36, 11.8], w: 1.12, yaw: Math.PI / 2, lean: .28, light: '#e9cfa4', legs: .8 },
  bath: { at: [0, 1.74, 37.2], w: 1.3, yaw: Math.PI, lean: .05, light: '#f0e0c4', legs: 1.1 }
};

export default {
  id: 'leonardo', name: 'the flying ship', boards: ['italy', 'europe'], scripts: ['/world/pieces.js', '/world/men.js', '/world/airship.js', '/world/leonardo.js'],
  load: (Core, THREE, addons, game, step) => Core.leonardoLoad(game === 'italy', step),
  build: (Core, K, kit, A, font) => { Core.noCast = true; return Core.leonardo(K, kit, A, font); },
  arrive: [[-.9, 3.5], [.9, 3.5], [-1.9, 3.5], [1.9, 3.5], [-3.6, 2.8], [3.6, 2.8], [0, 5.2], [-1.3, 5.2], [1.3, 5.2], [-1.2, -3.7], [1.2, -3.7], [3.6, -2.6]], face: [0, 1.3, -2],
  rooms, seats, walls, light: [[.60, .56, .50], [.95, .80, .58], [-.62, .60, -.30]], table: 2.2, test: 'bath',
  largest: { land: 3584, inside: 1536, outside: 1536, far: 1400, clouds: 768, oak: 512, map: 800 }
};
