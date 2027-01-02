// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A telescope several people look through together (mockups/worlds/telescope.js draws it). Whoever stands at it touches a place on the live map that lies
// before it, with the mouse, a finger, a controller or the bare fingertip, and it turns there for everybody in the same room. What it shows is the war as the one who looks knows it.
//   `scope` (in a place file): { zone: the room it stands in ('' for the main room), at: [x, y, z] the middle of its map, name }   with S.scope from the world
const REACH = 2.2, TOUCH = .035; // metres: from how far one may point at the map; how near a fingertip has to be

export function createScope(K, T, P, { face, me, send, told }) {
  let by = false; const ray = new K.THREE.Ray(), down = new K.THREE.Vector3(0, -1, 0); let near = false, used = false, rest = 0; const on = new Set(), first = T.at;
  T.use({ centre: c => face.centre(c), hit: (u, v) => face.at(u, v) });
  const turn = c => { if (!c) return false; if (!T.places[c]) { told('That place lies beyond what the telescope can see.'); return true; } if (c === T.at || rest > 0) return true; rest = .5; used = true; send({ t: 'scope', at: c }); return true; };
  return { get near() { return near; }, get used() { return used; }, place: () => T.at,
    /** somebody in the room has turned it, or one has just come in ('': nobody has touched it since the room was last empty) */
    hear: c => { if (me().zone !== P.zone) return; c ||= first; if (T.places[c] && c !== T.at) T.look(c); },
    /** is the map under this ray? and a click or a tap on it */
    at: r => near && !!T.place(r), tap: r => near && turn(T.place(r)),
    card: () => by && !used ? 'The telescope works. Touch a place on the map in front of it, and it turns there.' : '',
    step(dt, tips, closer) { const m = me(); rest -= dt; near = m.zone === P.zone && Math.abs(m.y - P.at[1]) < 1.6 && Math.hypot(m.x - P.at[0], m.z - P.at[2]) < REACH; by = near && Math.hypot(m.x - P.at[0], m.z - P.at[2]) < 1.25; T.near(!!closer);
      if (near && tips) for (const [k, x, y, z] of tips) { ray.origin.set(x, y, z); ray.direction.copy(down); const c = T.place(ray, TOUCH); if (c && !on.has(k)) turn(c); if (c) on.add(k); else on.delete(k); } } };
}
