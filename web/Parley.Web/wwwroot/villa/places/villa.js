// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The mountain villa: what the game needs to know about this one world (docs/world-contract.md).
// Its model, light and scripts are in mockups/worlds (house.js, house_rooms.js).
import { lighten } from '../lighter.js';
import { inWater } from '../seats.js';

const arrive = [[1.4, 5], [-1.6, 5], [2.6, 4.2], [-2.6, 4.2], [0, 5.2], [3.6, 3.2], [-3.6, 3.2], [.7, 4.6], [-.8, 4.6], [4.2, 1.9], [-4.2, 1.9]]; // where people appear, round the back of the table

/* Where people stand in each talking room. `ground` is the floor there, or null where you cannot stand. */
const J = [10.05, 1.55, -12.8], ring = (c, y, a, b, spots) => ({ ground: p => { const d = Math.hypot(p.x - c[0], p.z - c[1]); return d >= a && d <= b ? y : null; }, look: [c[0], y + (a ? 1.2 : 1.55), c[1]], spots: spots.map(t => [c[0] + (a ? (a + b) / 2 : b * .85) * Math.sin(t), c[1] + (a ? (a + b) / 2 : b * .85) * Math.cos(t)]), y });
// the grotto: the first ledge round the pool, a step up from the way in, but not where the man under the spout stands
const ledge = p => { const x = p.x - 24.9, z = Math.abs(p.z - 1.3), q = Math.hypot(x, p.z - 1.3), way = p.x > 19.4 && p.x < 22.15 && z < .85, k = Math.min(1, Math.max(0, (z - .85) / .75));
  return !way && (q < 2.85 || q > 3.35 || Math.hypot(p.x - 22.73, p.z + 1.12) < .5) ? null : .22 * (x < -1 ? k * k * (3 - 2 * k) : 1); };
const rooms = {
  shack: { name: 'the planning shack', near: p => p.y < 3 && Math.hypot(p.x - 3.6, p.z - 9.9) < 1.6, out: [3.5, 9.6], exit: [4.55, 1.5, 11.95], shut: 'The bar is across the door. Look through the slats to see who is inside.', go: 'Go in', via: [4.35, 1.64, 11.9], look: [3.05, 1.1, 12.9], back: [0, 1.3, 0], y: 0, seen: h => h.z > 5.5 && h.y < 3, light: [[.34, .25, .17], [1.15, .72, .42], [.1, .9, .2]],
    ground: p => p.x > 2 && p.x < 5 && p.z > 11.75 && p.z < 14 && !(Math.abs(p.x - 3.05) < .62 && Math.abs(p.z - 12.9) < .55) ? 0 : null, spots: [[4.45, 13.5], [2.25, 13.45], [2.3, 12.1], [3.3, 13.75], [4.3, 12.7], [3.2, 12.1]] },
  grotto: { ...ring([24.9, 1.3], .22, 2.85, 3.35, [4.3, 5.1, .35, 2.95, 1.76, 5.7, .75, 3.35]), ground: ledge, name: 'the grotto', near: p => p.x > 15.9 && p.x < 18 && Math.abs(p.z - 1.2) < 1, out: [16.7, 1.2], exit: [21.7, 1.55, 1.3], shut: 'The water has closed. Look through the gap to see who is inside.', go: 'Step through the water', via: [19.1, 1.66, 1.3], back: [9, 1.4, .8], seen: h => h.x > 12, swim: true, light: [[.46, .29, .17], [.62, .36, .17], [.25, .35, .9]] },
  sky: { ...ring([J[0], J[2]], J[1] - .50, 0, 1, [0, 3.15, 1.6, 4.7, .8, 3.9]), name: 'the sky jacuzzi', near: p => Math.hypot(p.x - 12.2, p.z + 1.3) < 1.5 && p.y < 3, out: [12.2, -1.1], exit: [J[0] + .4, J[1] + 1.05, J[2] + 1.25], shut: 'The ring of ribs is up. Everyone can see who is in there, but not hear them.', go: 'Go up', via: [12.3, 3.6, -5.9], back: [6, 1.4, 1], seen: () => true, swim: true, bell: true, sits: true, wet: true, light: [[.60, .66, .72], [.95, .74, .52], [-.72, .45, -.52]] }
};

/* Where one can sit: the stools round the table, the fire pit, the benches, the shack and the sky jacuzzi.
   Places and heights follow the model (mockups/worlds/house-source/near.py). */
const at = (c, r, deg) => { const a = deg * Math.PI / 180; return [c[0] + r * Math.sin(a), c[1] - r * Math.cos(a)]; };
// `r`: how far the seats are from the middle everyone faces, `up`: how far from it one stands again after getting up
const circle = (zone, c, r, up, y, floor, look, degs) => degs.map(d => { const [x, z] = at(c, r, d), [ox, oz] = at(c, up, d); return { zone, x, y, z, yaw: Math.atan2(c[0] - x, c[1] - z), look: [c[0], look, c[1]], out: [ox, floor, oz] }; });

const seats = [
  ...circle('', [0, 0], 2.62, 3.1, .45, 0, .9, [29, 101, 149, 221, 269, 341]),
  ...circle('', [0, -6.05], 1.74, 1.15, -.23, -.72, -.1, [-128, -92, -56, -20, 20, 56, 92, 128]), // the fire pit, two steps down
  ...circle('', [0, 0], 9.02, 8.2, .48, 0, 1.2, [212, 222, 232, 242]), // the long bench along the open side
  ...circle('', [13.6, 3.4], 1.66, 1, .49, 0, .6, [130, 160, 190, 220, 250]), // the fire bowl in the garden
  ...circle('shack', [3.05, 12.9], .92, .92, .46, 0, 1.05, [-90, 90]),
  ...circle('sky', [10.05, -12.8], .98, .85, 1.47, 1.05, 2.2, [0, 51, 103, 154, 206, 257, 309]).map(s => inWater(s, .52, .51)) // no floor to be seen under the water
];

// middle of the map, its width in metres, which way it faces, how far the top leans towards you, how long its legs are if there is no wall, and how brightly the room lights it
const walls = {
  shack: { at: [3.455, 1.545, 13.86], w: 1.31, yaw: Math.PI, lean: 0, light: '#e9d8bd' },
  grotto: { at: [24.9, 1.66, 5.85], w: 1.7, yaw: Math.PI, lean: .2, light: '#d9b489' },
  sky: { at: [10.05, 2.5, -14.35], w: .95, yaw: 0, lean: -.12, light: '#f4f0e8', legs: .4 }
};

export default {
  id: 'villa', name: 'the villa', boards: ['europe', 'italy'], scripts: ['/world/house.js', '/world/house_rooms.js'],
  load: (Core, THREE, addons, game, step) => Core.houseLoad(THREE, addons, step), once: true, // the same files for both boards
  build: (Core, K, kit, A, font) => { Core.cast = () => { }; return Core.house(K, kit, A, font); }, // the mockup's own cast stays at home: here the players are the characters
  arrive, face: [0, 1.3, -2], rooms, seats, walls, light: [[.60, .64, .70], [.95, .74, .52], [-.72, .45, -.52]], table: 2.15, test: 'grotto', lighten,
  largest: { front: 2048, back: 1024, light: 1536, grounds: 1536, grotto: 1536, oak: 512, plaster: 512, stone: 512 } // the sizes of its pictures in the lighter look
};
