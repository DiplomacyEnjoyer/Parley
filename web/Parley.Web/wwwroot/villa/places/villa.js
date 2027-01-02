// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The mountain villa: what the game needs to know about this one world (docs/world-contract.md).
// Its model, light and scripts are in mockups/worlds (house.js, house_rooms.js).
import { lighten } from '../lighter.js';
import { along, arc, between, box, track, tub, wade } from '../walk.js';

const arrive = [[1.4, 5], [-1.6, 5], [2.6, 4.2], [-2.6, 4.2], [0, 5.2], [3.6, 3.2], [-3.6, 3.2], [.7, 4.6], [-.8, 4.6], [4.2, 1.9], [-4.2, 1.9]]; // where people appear, round the back of the table

/* Where people stand in each talking room. `ground` is the floor there, or null where you cannot stand. */
const J = [10.05, 1.55, -12.8], ring = (c, y, a, b, spots) => ({ ground: p => { const d = Math.hypot(p.x - c[0], p.z - c[1]); return d >= a && d <= b ? y : null; }, look: [c[0], y + (a ? 1.2 : 1.55), c[1]], spots: spots.map(t => [c[0] + (a ? (a + b) / 2 : b * .85) * Math.sin(t), c[1] + (a ? (a + b) / 2 : b * .85) * Math.cos(t)]), y });
// the grotto: the first ledge round the pool, a step up from the way in, but not where the man under the spout stands
const ledge = p => { const x = p.x - 24.9, z = Math.abs(p.z - 1.3), q = Math.hypot(x, p.z - 1.3), way = p.x > 19.4 && p.x < 22.15 && z < .85, k = Math.min(1, Math.max(0, (z - .85) / .75));
  return !way && (q < 2.85 || q > 3.35 || Math.hypot(p.x - 22.73, p.z + 1.12) < .5) ? null : .22 * (x < -1 ? k * k * (3 - 2 * k) : 1); };
const rooms = {
  shack: { door: [4.37, 0, 10.9], inside: p => p.z > 10.9 && p.z < 15 && p.x > 1 && p.x < 6 && p.y < 3, name: 'the planning shack', out: [3.5, 9.6], exit: [4.55, 1.5, 11.95], shut: 'The bar is across the door. Look through the slats to see who is inside.', via: [4.35, 1.64, 11.9], look: [3.05, 1.1, 12.9], back: [0, 1.3, 0], y: 0, seen: h => h.z > 5.5 && h.y < 3, light: [[.34, .25, .17], [1.15, .72, .42], [.1, .9, .2]],
    ground: p => p.x > 2 && p.x < 5 && p.z > 11.75 && p.z < 14 && !(Math.abs(p.x - 3.05) < .62 && Math.abs(p.z - 12.9) < .55) ? 0 : null, spots: [[4.45, 13.5], [2.25, 13.45], [2.3, 12.1], [3.3, 13.75], [4.3, 12.7], [3.2, 12.1]] },
  grotto: { door: [18.2, 0, 1.3], inside: p => p.x > 18.2 && Math.abs(p.z - 1.3) < 5, ...ring([24.9, 1.3], .22, 2.85, 3.35, [4.3, 5.1, .35, 2.95, 1.76, 5.7, .75, 3.35]), ground: ledge, name: 'the grotto', out: [16.7, 1.2], exit: [21.7, 1.55, 1.3], shut: 'The water comes down heavy, so the grotto is locked. Step up to it to see who is inside.', via: [19.1, 1.66, 1.3], back: [9, 1.4, .8], seen: h => h.x > 12, swim: true, light: [[.46, .29, .17], [.62, .36, .17], [.25, .35, .9]] },
  sky: { door: [10.6, 1.55, -10.05], inside: p => Math.hypot(p.x - J[0], p.z - J[2]) < 2.8, ...ring([J[0], J[2]], J[1] - .50, 0, 1, [0, 3.15, 1.6, 4.7, .8, 3.9]), name: 'the sky jacuzzi', out: [12.2, -1.1], exit: [J[0] + .4, J[1] + 1.05, J[2] + 1.25], shut: 'The ring of ribs is up. Everyone can see who is in there, but not hear them.', via: [12.3, 3.6, -5.9], back: [6, 1.4, 1], seen: () => true, swim: true, bell: true, light: [[.60, .66, .72], [.95, .74, .52], [-.72, .45, -.52]] }
};

/* The floor under a place, or null where there is none: no furniture (that is in `cores`), only what must stop you (docs/world-contract.md). p.y is eye height. Angles run clockwise from the valley, in degrees. */
const BALCONY = 3.05, LOOKOUT = [12.3 * Math.sin(-66 * Math.PI / 180), -12.3 * Math.cos(-66 * Math.PI / 180)], STAND = [10.93, -8.45], STONES = [[12.1, -2.4], [12.17, -3.6], [12.08, -4.7], [11.92, -5.8], [11.55, -6.8], [11.2, -7.5], STAND];
const LONG = STONES.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - STONES[i][0], q[1] - STONES[i][1]), 0);
const STREAM = [[9.85, -97], [8.15, -84], [7.35, -66], [7.75, -48], [10, -36]].map(([r, a]) => [r * Math.sin(a * Math.PI / 180), -r * Math.cos(a * Math.PI / 180)]);
const pools = [{ zone: 'grotto', at: [24.9, 1.3], r: 2.6, y: -.13 }, { zone: 'sky', at: [J[0], J[2]], r: 1.33, y: 1.85, rim: 1.99, wide: .5, climb: .5, floor: J[1] }];
const floor = p => {
  const { x, z } = p, r = Math.hypot(x, z), a = (Math.atan2(x, -z) * 180 / Math.PI + 360) % 360, at = p.y - 1.66, j = Math.hypot(x - J[0], z - J[2]);
  if (j < 2.72) return tub(j, pools[1]) ?? J[1]; // the deck of the jacuzzi, over its rim and down into the water
  if (Math.hypot(x - STAND[0], z - STAND[1]) < .95 || along(x, z, STAND, [10.4, -10.4], .42) !== null) return J[1]; // the stone where visitors ring
  { const q = track(x, z, STONES); if (q.off < .46 && z < -2.6) return J[1] * Math.min(1, Math.max(0, (q.u - .5) / (LONG - 1.4))); } // the stepping stones up to it
  if (r > 7.95 && r < 9.4 && a > 35 && a < 86) { const h = BALCONY * Math.min(1, Math.max(0, (a - 36) / 48)); if (Math.abs(h - at) < 1) return h; if (at < 1 && h < 2.2) return null; } // the stair, solid underneath
  if (at > 2.3) return r > 6.7 && r < 9.35 && a > 83 && a < 261 ? BALCONY : null;
  { const d = Math.hypot(x, z + 6.05); if (d < 2.42) return -.72 * (1 - between(1.15, 2.35, d)); } // down to the fire
  if (r > 6.1 && r < 10.6 && Math.abs(a - 294) < 5) return .32 * Math.max(0, 1 - ((r - 7.42) / 1.3) ** 2); // the little bridge over the stream, and on to the lookout
  if (r < 10) { const q = track(x, z, STREAM).off; if (q < .75) return -.16 * (1 - between(.55, .75, q)); } // ankle-deep through the stream
  if (r < 9.25) return Math.abs(x) < 1.85 && z > 8.05 ? null : 0; // the hall, but for the hearth
  if (r < 10.6 && a > 87 && a < 107) return 0;
  if (Math.hypot(x - LOOKOUT[0], z - LOOKOUT[1]) < 2.8) return 0;
  if (box(x, z, 2.7, 4.85, 8.4, 11.05) || box(x, z, 3.95, 4.8, 10.9, 11.7) || box(x, z, 1.7, 4.9, 11.45, 13.8)) return 0; // the porch of the shack, its door, and the shack
  if (Math.abs((x - 13.15) / 3.5) ** 2.7 + Math.abs((z - 1.35) / 4) ** 2.7 < 1 || box(x, z, 15.7, 19, .45, 2.1)) return 0; // the garden, and through the fall
  { const q = Math.hypot(x - 24.9, z - 1.3), way = x > 18.9 && x < 22.6 && Math.abs(z - 1.3) < .85; if (q < 3.35) return .22 * (way ? between(.5, .85, Math.abs(z - 1.3)) * between(22.6, 22, x) : between(2.7, 2.95, q)) + wade(q, 2.7, 0, pools[0].y); return way ? 0 : null; } // the grotto: a ledge round the pool, and the pool itself
};

/* What furniture leaves you of the floor (walk.js): the hearts of the large pieces, smaller than what one sees. Stools, plants, posts and lamps stop nobody. */
const cores = [
  { at: [0, 0], w: 3.4, d: 3.0, r: .6 }, // the war table
  { at: [0, -6.05], r: .38, y: -.72 }, { line: arc([0, -6.05], 1.95, -142, 142), r: .16, y: -.4 }, // the fire pit and its sofa, open towards the table
  { line: arc([0, 0], 9.05, 208, 246), r: .14 }, { line: arc([0, 0], 8.95, 112, 145), r: .14 }, // the two long benches
  { at: [0, 6.2], w: 2.5, d: .14, r: .07 }, { at: [-5.64, 1.1], r: .3 }, { at: [-4.75, -1.15], r: .26 }, { at: [-6.9, 3.1], r: .26 }, // the hanging map, two large pots, the gramophone
  { at: [3.05, 12.9], r: .32 }, // the table in the shack
  { at: [15.05, -1.25], r: .78 }, { at: [13.6, 3.4], r: .32 }, { line: arc([13.6, 3.4], 1.68, 112, 262), r: .15 } // the garden: the tree, the fire bowl and its sofa
];

/* Where one can sit: the fire pit, the benches, the shack and the sky jacuzzi.
   Places and heights follow the model (mockups/worlds/house-source/near.py). */
const at = (c, r, deg) => { const a = deg * Math.PI / 180; return [c[0] + r * Math.sin(a), c[1] - r * Math.cos(a)]; };
// `r`: how far the seats are from the middle everyone faces, `up`: how far from it one stands again after getting up
const circle = (zone, c, r, up, y, floor, look, degs) => degs.map(d => { const [x, z] = at(c, r, d), [ox, oz] = at(c, up, d); return { zone, x, y, z, yaw: Math.atan2(c[0] - x, c[1] - z), look: [c[0], look, c[1]], out: [ox, floor, oz] }; });

const seats = [
  ...circle('', [0, -6.05], 1.74, 1.15, -.23, -.72, -.1, [-128, -92, -56, -20, 20, 56, 92, 128]), // the fire pit, two steps down
  ...circle('', [0, 0], 9.02, 8.2, .48, 0, 1.2, [212, 222, 232, 242]), // the long bench along the open side
  ...circle('', [13.6, 3.4], 1.66, 1, .49, 0, .6, [130, 160, 190, 220, 250]), // the fire bowl in the garden
  ...circle('shack', [3.05, 12.9], .92, .92, .46, 0, 1.05, [-90, 90])
];

// middle of the map, its width in metres, which way it faces, how far the top leans towards you, how long its legs are if there is no wall, and how brightly the room lights it
const walls = {
  hall: { at: [0, 1.6935, 6.225], w: 2.95, yaw: Math.PI, lean: 0, light: '#e6d4b8', bare: true }, // the big one, on the hearth
  shack: { at: [3.5, 1.565, 13.88], w: 1.45, yaw: Math.PI, lean: 0, light: '#e9d8bd' },
  grotto: { at: [24.9, 1.94, 5.82], w: 1.55, yaw: Math.PI, lean: .2, light: '#d9b489', part: 'grotto' },
  sky: { at: [10.05, 2.5, -14.35], w: .95, yaw: 0, lean: -.12, light: '#f4f0e8', legs: .4 }
};

export default {
  floor, cores, pools,
  id: 'villa', name: 'the villa', scripts: ['/world/flipclock.js', '/world/house.js', '/world/house_rooms.js'],
  load: (Core, THREE, addons, game, step) => Core.houseLoad(THREE, addons, step), once: true, // the same files for both boards
  build: (Core, K, kit, A, font) => { Core.cast = () => { }; return Core.house(K, kit, A, font); }, // the mockup's own cast stays at home: here the players are the characters
  arrive, face: [0, 1.3, -2], rooms, seats, walls, light: [[.60, .64, .70], [.95, .74, .52], [-.72, .45, -.52]], table: 2.15, test: 'grotto', music: { at: [-6.9, 0, 3.1], yaw: 1.99, hush: (x, z) => Math.hypot(x, z) > 9.5 ? .2 : 1 }, // the gramophone, at the end of the long bench under the balcony; outside the hall (garden, lookout) it is quieter
  water: { at: [18.48, 1.5, 1.3], room: 'grotto' }, lighten,
  largest: { front: 2048, back: 1024, light: 1536, grounds: 1536, grotto: 1536, oak: 512, plaster: 512, stone: 512 } // the sizes of its pictures in the lighter look
};
