// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The court and the shower room (mockups/worlds/night_rooms.js): what a place file needs to know about them, for a room set down at `at` (the middle of its door on the floor)
// and turned by `ry` (0: the room lies towards -z; the port side of the liner airship: Math.PI / 2).
//   const N = night('court', { at: [-1.5, 0, 27.25], ry: Math.PI / 2, zone: 'bath' });
//   N.floor(p)  feet height or null, p.y is eye height     N.inside(p)   N.cores   N.room (an entry for `rooms`)   N.wall (an entry for `walls`)
//   N.sign, N.clock, N.lamp   [x, h, z] with yaw and width   N.handing = { room, at, ry } for Core.nightRoom
import { between } from '../walk.js';
const EYE = 1.66, LOW = -1.08;
// in the room's own axes: x along the wall, y into the room from the door; the numbers of airship-source/night_rooms.py
const KINDS = {
  court: {
    height: (x, y) => { if (Math.abs(x) < .58 && y > -.35 && y < 1.46) return LOW * between(.49, 1.43, y); // the landing and four steps
      if (Math.abs(x) < .76 && y < 1.43 || y < .2) return null; return Math.hypot(x, y - 1.82) < 1.62 || y < .84 && Math.hypot(x, y - 1.82) < 3.8 ? LOW : null; },
    spots: [[-.62, 2.05], [.62, 2.05], [-.1, 1.75], [-1.2, 2.45], [1.2, 2.45], [-.55, 3.1], [.55, 3.1], [-1.35, 1.0], [1.35, 1.0], [-2.4, .6], [2.4, .6]], spotsAt: LOW, men: [[52, 2.08], [128, 2.08]].map(([a, r]) => [r * Math.cos(a * Math.PI / 180), 1.82 + r * Math.sin(a * Math.PI / 180), .22]),
    map: [-2.05, .03, .12, 1.55, 0], clock: [-2.05, .05, 1.22, .5, 0], sign: [2.32, .04, 1.0, .95, 0], lamp: [-.78, .06, 2.0], look: [0, 3.4, .1], tall: 3.5, light: [[.30, .15, .08], [1.05, .55, .28], [0, -.55, -.6]] },
  shower: {
    height: (x, y) => Math.abs(x) < .5 && y > -.35 && y < .5 || (x / 3.66) ** 2 + ((y - 2.92) / 2.56) ** 2 < 1 ? 0 : null,
    spots: [[-.9, 2.9], [.9, 2.8], [0, 2.0], [0, 3.6], [-1.9, 2.7], [1.9, 2.7], [-1.7, 3.5], [1.7, 3.5], [-.9, 1.6], [.9, 1.6]], spotsAt: 0, men: null,
    map: [-1.69, .392, 1.42, 1.25, -.332], clock: [-1.69, .402, 2.34, .5, -.332], sign: [2.27, .627, 2.12, .95, .471], lamp: [-.80, .12, 2.0], look: [0, 4.4, 1.3], tall: 3.45, light: [[.20, .24, .21], [1.0, .80, .52], [0, .95, 0]] }
};
// the eight under the showers, evenly along their ring (rx 3.14, ry 2.04)
{ const t0 = -.62, n = 400, P = Array.from({ length: n }, (_, i) => { const t = t0 + (Math.PI - 2 * t0) * i / (n - 1); return [3.14 * Math.cos(t), 2.92 + 2.04 * Math.sin(t)]; }), s = [0]; for (let i = 1; i < n; i++) s.push(s[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); KINDS.shower.men = Array.from({ length: 8 }, (_, i) => [...P[Math.min(n - 1, s.findIndex(v => v >= s[n - 1] * i / 7 * .9999))], .34]); }

export function night(kind, { at, ry = 0, zone = 'bath' }) {
  const D = KINDS[kind], c = Math.cos(ry), s = Math.sin(ry), out = (x, y, h = 0) => [at[0] + c * x - s * y, at[1] + h, at[2] - s * x - c * y], own = p => { const X = p.x - at[0], Z = p.z - at[2]; return [c * X - s * Z, -(s * X + c * Z)]; }; // there and back
  const low = at[1] + Math.min(0, D.spotsAt), inside = p => { const [x, y] = own(p); return Math.abs(x) < 4.05 && y > .05 && y < 5.85 && p.y > low && p.y < at[1] + D.tall; };
  const floor = p => { const [x, y] = own(p), h = D.height(x, y); return h === null || Math.abs(p.y - EYE - at[1] - h) > 1.2 ? null : at[1] + h; }, flat = ([x, y]) => { const q = out(x, y); return [q[0], q[2]]; }, hung = ([x, y, h, w, turn]) => ({ at: out(x, y, h), yaw: ry + Math.PI + turn, w });
  return { kind, zone, floor, inside, tall: D.tall, handing: { room: zone, at, ry }, cores: D.men.map(([x, y, r]) => ({ at: flat([x, y]), r })),
    room: { door: out(0, -.35), inside, out: flat([0, -1.3]), exit: out(0, .45, EYE), via: out(0, .1, EYE), look: out(...D.look), y: at[1] + D.spotsAt, ground: p => inside(p) ? floor(p) : null, spots: D.spots.map(flat), light: D.light.map((v, i) => i < 2 ? v : [c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2]]), swim: true },
    wall: { ...hung(D.map), lean: 0, light: kind === 'court' ? '#c9a87c' : '#b9bda6' }, clock: hung(D.clock), sign: hung(D.sign), lamp: out(...D.lamp) };
}
export const nightKinds = Object.keys(KINDS);
