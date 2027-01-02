// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// How large the ocean liner airship is. Its rooms were laid out at size 1; the owner found it too small (2027-01-02), so the finished shapes are stretched by BIG in plan, the upper ceiling is
// 60 cm higher and the balloon grows with it. Furniture keeps its size. All places in liner.js (here and in mockups/worlds) are written for size 1 and go through these functions.
// The same mapping makes the model: airship-source/lux_big.py. Back to the size of before: BIG = 1 here, and the model and light pictures of commit 037b907.
export const BIG = 1.25;
const HZ = 28.1, FLOOR = 3.97, CEIL = 6.37, LIFT = BIG > 1 ? .60 : 0, soft = t => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
/** a place on the floor; round the sidecar's hatch everything keeps its size, because the sidecar does */
export const at = (x, z) => { const s = 1 + (BIG - 1) * soft((Math.hypot(x, z - HZ) - 1.95) / 1.45); return [x * s, BIG * HZ + (z - HZ) * s]; };
/** and back: from a place on the larger ship to the plan */
export const back = (x, z) => { const dx = x, dz = z - BIG * HZ, R = Math.hypot(dx, dz); if (R < 1.95) return [dx, dz + HZ]; if (R >= 3.4 * BIG) return [dx / BIG, dz / BIG + HZ]; let a = 1.95, b = 3.4; for (let i = 0; i < 18; i++) { const m = (a + b) / 2; if (m * (1 + (BIG - 1) * soft((m - 1.95) / 1.45)) < R) a = m; else b = m; } return [dx * a / R, dz * a / R + HZ]; };
/** heights: the same up to the upper floor; on its walls stretched up to the ceiling; above that the balloon, and the terrace on it */
export const high = y => y <= FLOOR || BIG === 1 ? y : y < CEIL ? FLOOR + (y - FLOOR) * (CEIL + LIFT - FLOOR) / (CEIL - FLOOR) : y < 17.9 ? CEIL + LIFT + (y - CEIL) * BIG : CEIL + LIFT + (17.9 - CEIL) * BIG + y - 17.9;
export const UP = 3.95, DECK = 18.11, ROOF = high(DECK);
/** [x, y, z] of something on a wall, and of somebody's eyes (who stays as tall as he is) */
export const wall = ([x, y, z]) => { const [a, b] = at(x, z); return [a, high(y), b]; }, eye = ([x, y, z]) => { const [a, b] = at(x, z); return [a, y > 15 ? high(y) : y, b]; };
/** a piece of furniture moves as a whole, by as much as the spot does where it touches a wall */
export const with_ = (x, z, px = x, pz = z) => { const [a, b] = at(px, pz); return [x + a - px, z + b - pz]; };
/** a question about the plan, asked of a place on the larger ship */
export const plan = p => { const [x, z] = back(p.x, p.z), up = p.y > 12 ? ROOF - DECK : 0; return { ...p, x, y: p.y - up, z }; };
export default { BIG, at, back, high, UP, ROOF, wall, eye, with_, plan };
