// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Where one can sit: the stools round the table, the fire pit, the benches, the shack and the sky jacuzzi.
// Places and heights follow the model (mockups/worlds/house-source/near.py).

export const SIT_EYE = .8; // a seated person's eyes, above the seat

const at = (c, r, deg) => { const a = deg * Math.PI / 180; return [c[0] + r * Math.sin(a), c[1] - r * Math.cos(a)]; };
// `r`: how far the seats are from the middle everyone faces, `up`: how far from it one stands again after getting up
const round = (zone, c, r, up, y, floor, look, degs) => degs.map(d => { const [x, z] = at(c, r, d), [ox, oz] = at(c, up, d); return { zone, x, y, z, yaw: Math.atan2(c[0] - x, c[1] - z), look: [c[0], look, c[1]], out: [ox, floor, oz] }; });

export const SEATS = [
  ...round('', [0, 0], 2.62, 3.1, .45, 0, .9, [29, 101, 149, 221, 269, 341]),
  ...round('', [0, -6.05], 1.74, 1.15, -.23, -.72, -.1, [-128, -92, -56, -20, 20, 56, 92, 128]), // the fire pit, two steps down
  ...round('', [0, 0], 9.02, 8.2, .48, 0, 1.2, [212, 222, 232, 242]), // the long bench along the open side
  ...round('', [13.6, 3.4], 1.66, 1, .49, 0, .6, [130, 160, 190, 220, 250]), // the fire bowl in the garden
  ...round('shack', [3.05, 12.9], .92, .92, .46, 0, 1.05, [-90, 90]),
  ...round('sky', [10.05, -12.8], .98, .85, 1.47, 1.05, 2.2, [0, 51, 103, 154, 206, 257, 309])
];

/** The seat a figure sits on, from where it is. */
export const seatAt = (x, z) => SEATS.reduce((b, s) => { const d = Math.hypot(s.x - x, s.z - z); return d < (b ? b.d : .5) ? { s, d } : b; }, null)?.s || null;
