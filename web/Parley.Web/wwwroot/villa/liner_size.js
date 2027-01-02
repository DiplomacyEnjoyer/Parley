// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// How large the ocean liner airship is. Its rooms were laid out at size 1; the owner found it too small, and it looks most of a piece with the map room as it is (2027-01-02). So the finished shapes keep their
// size up to the partition (z = 6.5) and are stretched behind it: LONG along the ship, WIDE across, the upper ceiling 60 cm higher, and the balloon grows with it. Furniture keeps its size.
// All places in liner.js (here and in mockups/worlds) are written for size 1 and go through these functions. The same mapping makes the model: airship-source/lux_big.py.
// Back to the size of before: LONG = WIDE = 1, and the model and light pictures of commit 037b907.
export const LONG = 1.25, WIDE = 1.20, WALL = 6.5;
const BIG = LONG > 1, HZ = 28.1, HATCH = WALL + (HZ - WALL) * LONG, FLOOR = 3.97, CEIL = 6.37, LIFT = BIG ? .60 : 0, soft = t => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); }, grown = (x, z) => soft((Math.hypot(x, z - HZ) - 1.95) / 1.45);
/** a place on the floor; round the sidecar's hatch everything keeps its size, because the sidecar does */
export const at = (x, z) => { if (z < WALL) return [x, z]; const k = grown(x, z); return [x * (1 + (WIDE - 1) * k), HATCH + (z - HZ) * (1 + (LONG - 1) * k)]; };
/** and back: from a place on the larger ship to the plan */
export const back = (X, Z) => { if (Z < WALL) return [X, Z]; let k = 1, x, z; for (let i = 0; i < 24; i++) { x = X / (1 + (WIDE - 1) * k); z = HZ + (Z - HATCH) / (1 + (LONG - 1) * k); const n = grown(x, z); if (Math.abs(n - k) < 1e-5) break; k = (k + n) / 2; } return [x, z]; };
/** heights behind the partition: the same up to the upper floor; on its walls stretched up to the ceiling; above that the balloon, and the terrace on it */
export const high = y => y <= FLOOR || !BIG ? y : y < CEIL ? FLOOR + (y - FLOOR) * (CEIL + LIFT - FLOOR) / (CEIL - FLOOR) : y < 17.9 ? CEIL + LIFT + (y - CEIL) * WIDE : CEIL + LIFT + (17.9 - CEIL) * WIDE + y - 17.9;
export const UP = 3.95, DECK = 18.11, ROOF = high(DECK);
/** [x, y, z] of something on a wall, and of somebody's eyes (who stays as tall as he is) */
export const wall = ([x, y, z]) => { const [a, b] = at(x, z); return [a, z < WALL ? y : high(y), b]; }, eye = ([x, y, z]) => { const [a, b] = at(x, z); return [a, y > 15 ? high(y) : y, b]; };
/** a piece of furniture moves as a whole, by as much as the spot does where it touches a wall */
export const with_ = (x, z, px = x, pz = z) => { const [a, b] = at(px, pz); return [x + a - px, z + b - pz]; };
/** a question about the plan, asked of a place on the larger ship */
export const plan = p => { const [x, z] = back(p.x, p.z), up = p.y > 12 ? ROOF - DECK : 0; return { ...p, x, y: p.y - up, z }; };
export default { LONG, WIDE, WALL, at, back, high, UP, ROOF, wall, eye, with_, plan };
