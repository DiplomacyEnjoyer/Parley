// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Leaning over the big table, on a screen only: a screen shows a small part of what eyes see, and
// looking straight ahead leaves half the board below its lower edge. So whoever comes up to the table
// and faces it looks down at it and bends over it a little; whoever turns away looks up again. In a
// headset people do this with their own neck, and nothing here touches them.
import { mass, EYE } from './walk.js';

const ease = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
export const DOWN = -.42, SEATED = -.36, OVER = .22, SEATED_OVER = .3; // how far one looks down, and how much higher the eyes come, standing and seated

/** How much someone at `p` who faces `yaw` leans over the table, 0 to 1. The first thing in `cores` is the table. */
export const leaning = cores => { const edge = mass(cores.slice(0, 1)), [cx, cz] = cores[0].at; return (p, yaw, seat) => {
  if (seat ? seat.y < .2 : Math.abs(p.y - EYE) > .4) return 0; // from the balcony or the fire pit one sees it as it is
  const x = cx - p.x, z = cz - p.z, l = Math.hypot(x, z) || 1; return (1 - ease(.7, 2, edge(p.x, 0, p.z))) * ease(.35, .8, (Math.sin(yaw) * x + Math.cos(yaw) * z) / l); }; };

/** The same for a board in the floor, or on a table one may walk on (`flat`: { at: [x, z], w, d, y: how high it lies }): on it one looks down a little wherever one turns, because the board is on all sides;
 *  and at the rail of a balcony above it one looks down over the rail. Gives how much, how far down, and how much higher the eyes come. */
export const strolling = flat => (p, yaw, seat) => { const x = flat.at[0] - p.x, z = flat.at[1] - p.z; if (seat) return [0, 0, 0];
  if (Math.abs(p.y - EYE - (flat.y || 0)) < .4) return [1 - ease(.1, .9, Math.max(Math.abs(x) - flat.w / 2, Math.abs(z) - flat.d / 2)), -.34, 0];
  const l = Math.hypot(x, z) || 1; return flat.rail ? [(1 - ease(.5, 1.1, Math.hypot(p.x, p.z) - flat.rail)) * ease(.35, .8, (Math.sin(yaw) * x + Math.cos(yaw) * z) / l), -.5, .16] : [0, 0, 0]; };

/** Turns the gaze by `d` without overdoing it: never further down than `low` if one already looks down, never above level on the way up. */
export const nod = (pitch, d, low) => d < 0 ? Math.max(pitch + d, Math.min(pitch, low - .05)) : Math.min(pitch + d, Math.max(pitch, -.05));
