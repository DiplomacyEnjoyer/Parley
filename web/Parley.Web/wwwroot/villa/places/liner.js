// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The ocean liner airship: what the game needs to know about this world (docs/world-contract.md).
// Its model, light and scripts are in mockups/worlds (liner.js, airship.js, airship-source/plan_lux.py and lux_*.py). x is to starboard, the bow points to -z.
import { between, box, track, wade } from '../walk.js';
import { folderFonts } from '../folder.js';

const UP = 3.95, ROOF = 18.11, EYE = 1.66, deg = Math.PI / 180, SIDE = [0, 28.1], POOL = [-4.1, 20.94];
const dist = (p, c) => Math.hypot(p.x - c[0], p.z - c[1]), ring = (c, r, a) => [c[0] + r * Math.sin(a * deg), c[1] + r * Math.cos(a * deg)];
const inBath = p => p.y < 3 && p.x < -1.32 && p.x > -6 && p.z > 18.5 && p.z < 25.1, inBar = p => p.y < 3 && p.x > 1.32 && p.x < 6 && p.z > 18.5 && p.z < 25.1, inSide = p => p.y < 3 && dist(p, SIDE) < 1.5, inLoft = p => p.y > UP && p.y < UP + 2.4 && Math.abs(p.x) < 2.45 && p.z > 21.85 && p.z < 25.1;

/* The hot pool: a long round tub of cedar sunk into the floor, the rim 55 cm high, two steps up on the side towards the stern; once over it one wades in softly. */
const pool = p => { const dx = p.x - POOL[0], dz = p.z - POOL[1], q = Math.hypot(dx, dz), s = (Math.abs(dz / 1.48) ** 2.6 + Math.abs(dx / .98) ** 2.6) ** (1 / 2.6), off = q < .05 ? -.9 : q - q / s; // how far outside its inner edge
  if (dz > 1.1 && dz < 2.5 && Math.abs(p.x + 3.9) < .48) return dz > 1.76 ? .55 * between(2.44, 1.8, dz) : dz > 1.48 ? .55 : wade(off + 1.2, 1.2, .55, .38, .62); // the steps
  return off > .36 ? null : off > -.02 ? NaN : wade(off + 1.2, 1.2, .55, .38, .62); }; // NaN: its rim, where there are no steps

const rooms = {
  bath: { door: [-1.02, 0, 21.8], inside: inBath, name: 'the bath', shut: 'The bath is bolted. Look through the round window in the door to see who is inside.', swim: true,
    out: [-.1, 21.8], exit: [-1.9, 1.6, 21.8], via: [-1.5, 1.66, 21.8], look: [-5.2, 1.3, 21.2], back: [0, 1.5, 15], y: 0, ground: p => inBath(p) ? floor(p) : null,
    spots: [[-1.95, 21.7], [-2.6, 22.3], [-2.0, 22.5], [-2.8, 23.5], [-3.5, 23.9], [-2.8, 24.3], [-3.55, 24.7], [-4.9, 23.3], [-2.55, 20.9]], seen: h => h.y < 3 && h.z > 15, light: [[.52, .44, .34], [.95, .90, .82], [-.9, .35, .05]] },
  bar: { door: [1.02, 0, 21.8], inside: inBar, name: 'the bar', shut: 'The bar is bolted. Look through the round window in the door to see who is inside.',
    out: [.1, 21.8], exit: [1.9, 1.6, 21.8], via: [1.5, 1.66, 21.8], look: [4.6, 1.35, 21.6], back: [0, 1.5, 15], y: 0, ground: p => inBar(p) ? floor(p) : null,
    spots: [[2.0, 21.8], [2.8, 21.4], [2.8, 22.2], [1.9, 20.9], [2.0, 22.7], [3.4, 21.0], [3.45, 22.6], [1.7, 19.5], [1.7, 24.3], [2.7, 24.6], [2.9, 19.1]], seen: h => h.y < 3 && h.z > 15, light: [[.50, .44, .36], [.95, .88, .78], [.9, .35, .05]] },
  side: { door: [0, 0, 26.35], inside: inSide, name: 'the sidecar', shut: 'The sidecar hangs below the ship. Lean over the rail to see who is in it. Nobody can hear them.', bell: true, gate: 'gate',
    out: [0, 25.5], exit: [0, 1.0, 27.0], via: [0, 1.66, 26.8], look: [0, 1.1, 28.1], back: [0, 1.5, 15], y: 0, ground: p => dist(p, SIDE) < 1.3 ? 0 : null,
    spots: [90, 270, 0, 45, 315, 125, 235].map(a => ring(SIDE, .98, a)), seen: () => true, light: [[.56, .58, .62], [.95, .86, .70], [.1, .55, .8]] },
  loft: { door: [-.75, UP, 21.5], inside: inLoft, name: 'the loft behind the painting', shut: 'The painting does not move. Nobody can see from here who is behind it.',
    out: [-.75, 20.7], outY: UP, exit: [-.75, UP + 1.5, 22.3], via: [-.75, UP + 1.66, 21.9], look: [.9, UP + .9, 23.8], back: [0, UP + 1.5, 15], y: UP, ground: p => inLoft(p) ? floor(p) : null,
    spots: [[-.75, 22.5], [.1, 22.4], [.95, 22.5], [-.1, 23.3], [-.9, 23.3], [-1.6, 22.6], [1.8, 22.4], [-.2, 24.1], [-.9, 24.1]], seen: () => false, light: [[.40, .32, .23], [.95, .70, .42], [.2, .95, .1]] }
};

/* The stair at the stern: from the corridor behind the door CABINS down round the port side to the sidecar and the pigeon post. Its middle line, from the top (airship-source/plan_lux.py writes it). */
const STERN = [[-3.5, 24.8], [-3.5, 26.2], [-3.476, 26.838], [-3.37, 27.412], [-3.182, 27.962], [-2.917, 28.473], [-2.58, 28.934], [-2.181, 29.333], [-1.728, 29.661], [-1.424, 29.826]], LONG = STERN.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - STERN[i][0], p[1] - STERN[i][1]), 0);

/* The floor under a place, or null where there is none: no furniture, only what must stop you (docs/world-contract.md). p.y is eye height; here y points to the bow. */
function floor(p) {
  const x = p.x, z = p.z, y = -z, at = p.y - EYE, ax = Math.abs(x), nose = (w, l) => y < .4 ? ax < w : Math.hypot(x / w, (y - .4) / l) < 1;
  if (ax > 5.02 && ax < 6.42 && y < 1.55 && y >= -4.12) { const h = UP * Math.min(1, Math.max(0, (1.5 - y) / 5.45)); return Math.abs(h - at) < 1 && (ax > 5.22 || h < .6 || h > UP - .1) ? h : at < 1 && h > 2.1 && ax < 6.2 ? 0 : null; } // the two stairs to the balcony: one walks under the high end
  if (at > 15 && Math.abs(x - 1.55) < 1.0 && z > 18.95 && z < 21.45) return x > 1.2 && x < 2.05 && z < 20.8 ? ROOF : null; // up on the terrace its hood opens towards the bow
  if (at > 1.6 && x > .85 && y > -20.97 && y < -19.43 && at < 30) return x < 2.0 && y > -20.75 && y < -19.65 && (x > 1.1 || y > -20.37) ? at > 15 ? ROOF : UP : null; // the cage of the lift, open towards the middle of the ship
  if (at > 15) return (ax / 2.42) ** 2.3 + (Math.abs(z - 17.6) / 4.15) ** 2.3 < 1 ? ROOF : null; // the terrace
  { const q = track(x, z, STERN); if (q.off < .46 && q.u > 0 && z > 24.8) { const h = UP * (1 - q.u / LONG); if (Math.abs(h - at) < 1) return h; if (at < 1.6) return h > 2.1 ? 0 : h > .3 ? null : 0; } else if (at < 1.6 && q.off < .58 && q.u < LONG * .9 && UP * (1 - q.u / LONG) < 2.1) return null; }
  if (at > 1.6) {
    if (y > -4.25 && ax > 4.6 && ax < 6.25 && y <= -4.05) return UP;
    if (y > -6.55) return ax < 6.25 && y < (ax < 4.6 ? -4.28 + 1.15 * Math.sqrt(1 - (x / 4.6) ** 2) : -4.1) && y > -6.35 ? UP : ax < 1.02 && y < -6.2 ? UP : null; // the balcony of the map room
    if (y > -6.8) return ax < 1.02 ? UP : null; // the opening between the two balconies
    if (y > -18.25) return ax < 5.3 && (ax > 3.68 || (ax < 2.55 ? y > -7.95 - .30 * Math.sqrt(1 - Math.min(1, (x / 2.5) ** 2)) : y > -9.05 && Math.hypot(ax - 2.55, y + 9.05) > 1.13)) ? UP : null; // round the saloon
    if (y > -18.7) return ax > 4.2 && ax < 5.0 ? UP : null;
    if (y > -21.5) return ax < 5.35 ? UP : null; // the landing
    if (x < -2.9 && x > -4.1 && y > -25.1) return UP; // the corridor to the stern
    return y > -22.0 ? x > -1.2 && x < -.3 ? UP : null : ax < 2.25 && y > -24.9 ? UP : null; // through the painting, the loft
  }
  if (y > -6.4) { // the map room, down in steps towards the bow
    if (y <= .4 && ax < 6.2 || y < 2.6 && nose(6.1, 5.85) || nose(4.15, 3.8)) return 0; return nose(6.1, 5.85) ? ax > 3.6 && y < 3.4 ? y < 3 ? -.2 : -.4 : nose(4.55, 4.2) ? -.3 : -.6 : null; }
  if (y > -18.25) return ax < 5.25 ? 0 : null; // the saloon
  if (dist(p, SIDE) < 1.36) return 0; if (dist(p, SIDE) < 1.92) return ax < .43 && y > -28 ? 0 : null; // the sidecar, its rail and the gate
  if (y > -25.35) { if (ax < .97) return 0; if (ax < 1.5 && Math.abs(y + 21.8) < .38) return 0; if (ax < 1.42 || ax > 5.6 || y > -18.62 || y < -24.98) return null; // the passage, the two doors
    if (x < 0) { const h = pool(p); if (h !== null) return Number.isNaN(h) ? null : h; } return ax < 5.5 ? 0 : null; }
  return y > -26.4 ? ax < 5.3 ? 0 : null : Math.hypot(x / 5.25, (y + 26.4) / 4.3) < 1 ? 0 : null; // the stern
}

/* Seats: x, height, z, the way one faces (degrees, 0 is aft, 90 starboard), how far in front one stands up (less than 0: behind, because the table is in front). */
const seat = (zone, x, y, z, a, up, floor, extra = {}) => { const f = [Math.sin(a * deg), Math.cos(a * deg)]; return { zone, x, y, z, yaw: a * deg, look: [x + f[0] * 2.4, y + .45, z + f[1] * 2.4], out: [x + f[0] * up, floor, z + f[1] * up], ...extra }; };
const seats = [
  ...[0, 1, 2, 3, 4, 5, 6, 7].map(i => seat('', -3.90, .46, 17.5 - 8.9 * (i + .5) / 8, 270, -.75, 0)), // dinner over the war
  seat('', 4.72, .44, 12.45, -70, .8, 0), seat('', 4.72, .44, 13.65, -110, .8, 0), // the two armchairs by the piano
  seat('loft', .1, UP + .44, 24.6, 220, .8, UP)
];

const FLAT = -Math.PI / 2, walls = { // the live flat maps
  hall: { at: [0, 4.795, 18.15], w: 4.17, yaw: Math.PI, lean: 0, light: '#eadfca', bare: true, far: true }, // the tapestry in the saloon
  '': { at: [-2.55, UP + 1.024, 4.20], w: .86, yaw: 8 * deg, lean: FLAT + .30, light: '#e6e0d2', bare: true }, // on the telescope's desk
  bath: { at: [-3.15, 1.81, 18.60], w: 1.10, yaw: 0, lean: 0, light: '#dfd0b4' }, bar: { at: [1.30, 1.85, 23.95], w: 1.45, yaw: Math.PI / 2, lean: 0, light: '#e2d4ba' },
  side: { at: [0, .954, 28.1], w: 1.02, yaw: 0, lean: FLAT, light: '#e6e0d2', bare: true }, loft: { at: [.9, UP + .768, 23.8], w: .70, yaw: 0, lean: FLAT, light: '#d9b98c', bare: true },
  pigeon: { at: [2.55, 1.72, 25.31], w: 1.40, yaw: 0, lean: 0, light: '#e6dcc8' }, roof: { at: [-.15, ROOF + 1.010, 16.45], w: 1.12, yaw: 0, lean: FLAT, light: '#f6efdf', bare: true }
};

/* What one is led round: the heart of each large piece, well inside its outline (docs/world-contract.md). Everything small lets one through. */
const local = (side, x, z) => [side * (1.2 + z), 21.8 + side * x]; // a place in the bar (side 1) or the bath (-1), as its model has it
const cores = [
  { at: [0, 0], w: 3.4, d: 2.72, yaw: 0, r: .3 }, // the war table (ship_table.js); its real size once the board of the game is laid on it
  { at: [-4.76, 13.05], w: .5, d: 8.5, yaw: 0, r: .2 }, // the long dining table
  { at: [4.31, 10.5], w: .9, d: 1.35, yaw: -78 * deg, r: .2 }, { at: [4.25, 17.9], w: 1.0, d: .3, yaw: 0, r: .1 }, { at: [4.95, 16.1], r: .26 }, // piano, wireless desk, gramophone
  { line: [[-2.05, 1.25], [-1.85, 1.85], [-1.4, 2.4], [-.6, 2.7], [.3, 2.78], [1.1, 2.68], [1.7, 2.25], [1.95, 1.7], [2.0, 1.25]].map(([x, z]) => local(1, x, z)), r: .24 }, // the counter of the bar
  { at: local(-1, -2.1, .6), w: 1.0, d: 2.1, yaw: 0, r: .15 }, { at: local(-1, 2.3, .6), w: .9, d: 1.7, yaw: 0, r: .15 }, // benches and lockers in the bath
  { at: [-2.55, 4.20], w: .95, d: .6, yaw: 8 * deg, r: .14, y: UP }, { line: [[-3.45, 3.95], [-4.08, 3.80]], r: .25, y: UP }, // the telescope on the balcony: its map, the glass and the stand
  { at: [.9, 23.8], r: .36, y: UP }, { at: [-.15, 16.45], w: .9, d: .8, yaw: 0, r: .2, y: ROOF }, { at: [-.95, 20.75], r: .25, y: ROOF } // the loft's table, the map table and the winch on the terrace
];

export default {
  floor, cores, pools: [{ zone: 'bath', at: POOL, r: 1.25, y: .38 }],
  id: 'liner', name: 'the ocean liner airship', scripts: ['/world/pieces.js', '/world/men.js', '/world/airship.js', '/world/flipclock.js', '/world/house_floor.js', '/world/wheel_war.js', '/world/ship_table.js', '/world/telescope.js', '/world/liner_winch.js', '/world/liner.js'], files: { europe: 'calm_floor' },
  load: async (Core, THREE, addons, game, step) => (await Promise.all([Core.linerLoad(game === 'italy', step), folderFonts()]))[0],
  build: (Core, K, kit, A, font) => { Core.noCast = true; const S = Core.liner(K, kit, A, font, floor); Object.assign(cores[0], { w: S.board.W, d: S.board.D }); return S; },
  arrive: [[1.4, 4.6], [-1.6, 4.6], [2.6, 4.2], [-2.6, 4.2], [0, 5.2], [3.6, 3.2], [-3.6, 3.2], [.5, 3.7], [-.5, 6], [4.6, 2.4], [-4.6, 2.4], [.9, 6]], face: [0, 1.3, -2],
  span: 29, // how far from the door the simulated players of the demo may walk: to the sidecar at the stern
  rooms, seats, walls, drift: { room: 'side', winch: true }, scope: { zone: '', at: [-2.55, UP + 1.02, 4.20] }, light: [[.60, .63, .68], [.95, .80, .58], [-.62, .60, -.30]], table: 2.2, test: 'bath',
  trips: [{ go: 'The lift, up', to: [1.6, ROOF, 18.7] }, { go: 'The lift, down', to: [.1, UP, 20.2] }], // ways that are not walked
  piano: { at: [3.72, 0, 10.62], yaw: -78 * deg }, // the piano that also plays by itself
  music: { at: [4.95, 0, 16.1], yaw: -2.0 }, // the gramophone, between the telescope and the wireless desk
  lift: { at: [1.55, 20.2], half: [.66, .76], tall: 2.36, levels: [UP, ROOF], curtain: { mat: 'rust', from: 20.915, by: 2.9 }, speed: [5, 2.6, .6, .5] },
  largest: { land: 3584, inside: 1536, outside: 1024, far: 1400, clouds: 768, oak: 512, map: 800, floor: 1024, cloth: 768, rulers: 896, sky: 512 }
};
