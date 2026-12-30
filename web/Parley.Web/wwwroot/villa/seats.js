// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Sitting: the seats themselves belong to each world (places/).

/** A seat in the water: how far behind it and how much higher the edge of the pool is, where the towel lies meanwhile: a little to one side, so that he does not hide it. */
export const inWater = (s, back, up) => ({ ...s, deep: true, edge: [s.x - Math.sin(s.yaw) * back + Math.cos(s.yaw) * .28, s.y + up, s.z - Math.cos(s.yaw) * back - Math.sin(s.yaw) * .28] });

export const SIT_EYE = .8; // a seated person's eyes, above the seat

/** The seat a figure sits on, from where it is. */
export const seatAt = (seats, x, z, y = null) => seats.reduce((b, s) => { const d = Math.hypot(s.x - x, s.z - z) + (y === null || Math.abs(s.y - y) < .6 ? 0 : 9); return d < (b ? b.d : .5) ? { s, d } : b; }, null)?.s || null;
