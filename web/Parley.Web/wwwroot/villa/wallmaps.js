// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A flat map on the wall of every small room, so that people who plot there need not go back to the table.
// It shows the board as it stands, the same for everyone, and never anybody's orders. All rooms share one
// picture, drawn again only after a turn, and nothing at all is spent on it outside the rooms.
import { createFlatFace, FLAT_H } from './flatface.js';

// middle of the map, its width in metres, which way it faces, how far the top leans towards you, how long its legs are if there is no wall, and how brightly the room lights it
const PLACES = {
  shack: { at: [3.455, 1.545, 13.86], w: 1.31, yaw: Math.PI, lean: 0, light: '#e9d8bd' },
  grotto: { at: [24.9, 1.66, 5.85], w: 1.7, yaw: Math.PI, lean: .2, light: '#d9b489' },
  sky: { at: [10.05, 2.5, -14.35], w: .95, yaw: 0, lean: -.12, light: '#f4f0e8', legs: .4 }
};

export function createWallMaps(K, name) {
  const { THREE, scene } = K; let flat = null, sig = ''; const rooms = {}, empty = { units: [], owners: {}, powers: [] };
  const hang = zone => { const p = PLACES[zone], h = p.w * FLAT_H, g = new THREE.Group(), color = new THREE.Color(p.light), picture = flat.material.clone(); picture.map = flat.material.map; picture.color = color;
    const wood = new THREE.MeshBasicMaterial({ color: new THREE.Color('#5a3a22').multiply(color), fog: false }), frame = new THREE.Mesh(new THREE.BoxGeometry(p.w + .07, h + .07, .03), wood), map = new THREE.Mesh(new THREE.PlaneGeometry(p.w, h), picture);
    frame.position.z = -.018; g.add(frame, map); if (p.legs) for (const x of [-.38, .38]) { const leg = new THREE.Mesh(new THREE.BoxGeometry(.045, p.legs, .045), wood); leg.position.set(x * p.w, -(h + p.legs) / 2, -.02); g.add(leg); } g.position.set(...p.at); g.rotation.set(p.lean, p.yaw, 0, 'YXZ'); scene.add(g); return rooms[zone] = { g, picture }; };
  return { rooms,
    /** The board of the moment (table.js), or null before there is a game; `zone` is the room you are in. */
    step(zone, board) { for (const z in rooms) rooms[z].g.visible = z === zone; if (!PLACES[zone]) return; flat ||= createFlatFace(THREE, name, { width: 1280, sharp: 4 });
      const r = rooms[zone] || hang(zone); if (r.picture.map !== flat.material.map) { r.picture.map = flat.material.map; r.picture.needsUpdate = true; }
      const s = (board ? board.key : 'none') + flat.ready; if (s !== sig) { sig = s; flat.draw(board || empty); } } };
}
