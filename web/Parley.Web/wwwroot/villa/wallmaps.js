// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A flat map on the wall of every small room, so that people who plot there need not go back to the table.
// It shows the board as it stands, the same for everyone, and never anybody's orders. All rooms share one
// picture, drawn again only after a turn, and nothing at all is spent on it outside the rooms.
import { createFlatFace, FLAT_H } from './flatface.js';
// `places`: per room { at: the middle of the map, w: width in metres, yaw: which way it faces, lean: how far the top leans towards you,
// legs: their length if there is no wall, light: how brightly the room lights it }

export function createWallMaps(K, name, places) {
  const { THREE, scene } = K; let flat = null, sig = ''; const rooms = {}, empty = { units: [], owners: {}, powers: [] };
  const hang = zone => { const p = places[zone], h = p.w * FLAT_H, g = new THREE.Group(), color = new THREE.Color(p.light), picture = flat.material.clone(); picture.map = flat.material.map; picture.color = color;
    const wood = new THREE.MeshBasicMaterial({ color: new THREE.Color('#5a3a22').multiply(color), fog: false }), frame = new THREE.Mesh(new THREE.BoxGeometry(p.w + .07, h + .07, .03), wood), map = new THREE.Mesh(new THREE.PlaneGeometry(p.w, h), picture);
    frame.position.z = -.018; g.add(frame, map); if (p.legs) for (const x of [-.38, .38]) { const leg = new THREE.Mesh(new THREE.BoxGeometry(.045, p.legs, .045), wood); leg.position.set(x * p.w, -(h + p.legs) / 2, -.02); g.add(leg); } g.position.set(...p.at); g.rotation.set(p.lean, p.yaw, 0, 'YXZ'); scene.add(g); return rooms[zone] = { g, picture }; };
  return { rooms,
    /** The board of the moment (table.js), or null before there is a game; `zone` is the room you are in. */
    step(zone, board) { for (const z in rooms) rooms[z].g.visible = z === zone; if (!places[zone]) return; flat ||= createFlatFace(THREE, name, { width: 1280, sharp: 4 });
      const r = rooms[zone] || hang(zone); if (r.picture.map !== flat.material.map) { r.picture.map = flat.material.map; r.picture.needsUpdate = true; }
      const s = (board ? board.key : 'none') + flat.ready; if (s !== sig) { sig = s; flat.draw(board || empty); } } };
}
