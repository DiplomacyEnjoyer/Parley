// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The live flat maps on the walls: the big hanging one in the main room and one in every small room, so that people who plot there
// need not go back to the table. A map in the game is always this one: the board as it stands, the same for everyone, never anybody's
// orders, and never a picture of a map for decoration. All of them share one picture, drawn again only after a turn, and all hang
// there from the start: nobody ever sees one appear.
import { createFlatFace, FLAT_H } from './flatface.js';
import { LIGHT, PHONE } from './lighter.js';

// How many points wide the picture is: enough that somebody a step in front of the largest of these maps sees what his screen can show.
// A headset shows some 25 points to a degree, and 2560 across 1.7 metres are 26 from one metre away; a large, fine computer screen needs more.
// A phone has a small screen and little memory: 2048 there, a quarter of the large picture.
const WIDE = PHONE ? 2048 : LIGHT ? 2560 : 4096, FAR = ['europe', 'italy']; // FAR: the boards that have a map with larger lettering
// `places`: per room { at: the middle of the map, w: width in metres, yaw: which way it faces, lean: how far the top leans towards you,
// legs: their length if there is no wall, light: how brightly the room lights it, bare: the model already has its frame,
// far: it hangs in a hall and is read from across it, so it has a picture of its own with larger lettering (flat_<board>_far.json),
// part: the part of the model it belongs to, if the world leaves that out from afar }

export function createWallMaps(K, S, name, places) {
  const { THREE, scene } = K, flat = createFlatFace(THREE, name, { width: WIDE, sharp: 8, seldom: true }), large = FAR.includes(name) && Object.values(places).some(p => p.far) && createFlatFace(THREE, `${name}_far`, { width: PHONE ? 1600 : LIGHT ? 2048 : 2560, sharp: 8, seldom: true }), rooms = {}, empty = { units: [], owners: {}, powers: [] }; let sig = '';
  for (const zone in places) { const p = places[zone], h = p.w * FLAT_H, g = new THREE.Group(), color = new THREE.Color(p.light), from = p.far && large || flat, picture = from.material.clone(); picture.map = from.material.map; picture.color = color;
    const wood = new THREE.MeshBasicMaterial({ color: new THREE.Color('#5a3a22').multiply(color), fog: false }), map = new THREE.Mesh(new THREE.PlaneGeometry(p.w, h), picture); g.add(map);
    if (!p.bare) { const frame = new THREE.Mesh(new THREE.BoxGeometry(p.w + .07, h + .07, .03), wood); frame.position.z = -.018; g.add(frame); }
    if (p.legs) for (const x of [-.38, .38]) { const leg = new THREE.Mesh(new THREE.BoxGeometry(.045, p.legs, .045), wood); leg.position.set(x * p.w, -(h + p.legs) / 2, -.02); g.add(leg); }
    g.position.set(...p.at); g.rotation.set(p.lean, p.yaw, 0, 'YXZ'); scene.add(g); rooms[zone] = { g, picture, from, part: p.part }; }
  S.sharp = true; for (const m of S.hung || []) m.visible = false; // the world's own rougher maps
  return { rooms, face: flat,
    /** The board of the moment (table.js), or null before there is a game. */
    step(board) { for (const z in rooms) { const r = rooms[z]; if (r.part) r.g.visible = S.parts[r.part].visible; if (r.picture.map !== r.from.material.map) { r.picture.map = r.from.material.map; r.picture.needsUpdate = true; } }
      const s = (board ? board.key : 'none') + flat.ready + (large && large.ready); if (s !== sig) { sig = s; flat.draw(board || empty); if (large) large.draw(board || empty); } } };
}
