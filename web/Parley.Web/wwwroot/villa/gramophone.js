// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A horn gramophone, drawn in code: a walnut case on four legs, a turntable, a brass horn and three brass controls on its front.
// About 700 triangles, no pictures, one material colour each, so it costs a headset next to nothing.
// It offers the same shape as every music object of the game (docs/world-contract.md, `music`), so music.js drives it like Leonardo's viola organista:
//   { at, volume: { mesh, axis, from, to }, next: { mesh, axis, rest, pulled }, stop: { ... }, play(on, loud, dt) }
//   `at` is where the sound comes from (the horn's mouth, in the world's metres), `volume.mesh` slides along its axis between `from` and `to`
//   (in its parent's metres), `next` and `stop` are pushed in from `rest` to `pulled`. `group` is the model, already in the scene.
// In a place file: music: { at: [x, y, z], yaw } where at is the foot of the stand and yaw turns the front (+z of the model) round the up axis.

/** The model stands with its front towards +z, one metre wide and a little more than one high. */
export function createGramophone(K, { at, yaw = 0 }) {
  const { THREE, scene } = K, g = new THREE.Group(); g.position.set(...at); g.rotation.y = yaw; scene.add(g);
  const mat = c => new THREE.MeshLambertMaterial({ color: c }), wood = mat('#5b3a24'), dark = mat('#2a1c14'), brass = mat('#b8913f'), black = mat('#17130f'), cloth = mat('#7a2e2a');
  const add = (geo, m, x, y, z, parent = g) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); parent.add(o); return o; };
  // four legs and a shelf of wood, then the case
  for (const [x, z] of [[-.19, -.16], [.19, -.16], [-.19, .16], [.19, .16]]) add(new THREE.CylinderGeometry(.018, .012, .62, 6), wood, x, .31, z);
  add(new THREE.BoxGeometry(.46, .025, .36), dark, 0, .24, 0);
  add(new THREE.BoxGeometry(.52, .22, .42), wood, 0, .73, 0);           // the case, from y = .62 to .84
  add(new THREE.BoxGeometry(.54, .02, .44), dark, 0, .85, 0);           // its lid
  // the turntable: a platter with a record, a spindle and the arm
  const platter = new THREE.Group(); platter.position.set(0, .87, .02); g.add(platter);
  add(new THREE.CylinderGeometry(.165, .165, .012, 24), black, 0, 0, 0, platter);
  add(new THREE.CylinderGeometry(.045, .045, .014, 16), cloth, 0, .002, 0, platter);
  add(new THREE.CylinderGeometry(.005, .005, .03, 6), brass, 0, .02, 0, platter);
  const arm = new THREE.Group(); arm.position.set(.2, .89, -.08); g.add(arm);
  add(new THREE.CylinderGeometry(.01, .014, .04, 8), brass, 0, 0, 0, arm);
  const bar = add(new THREE.BoxGeometry(.012, .012, .24), brass, -.07, .03, .05, arm); bar.rotation.y = .42;
  // the horn: a flared brass bell on a neck, turned towards the room
  const prof = []; for (let i = 0; i <= 10; i++) { const t = i / 10; prof.push(new THREE.Vector2(.02 + .28 * t ** 2.6, t * .6)); }
  const horn = new THREE.Mesh(new THREE.LatheGeometry(prof, 20), new THREE.MeshLambertMaterial({ color: '#c49a3a', side: THREE.DoubleSide })); horn.rotation.x = Math.PI / 2 - .35; horn.position.set(0, 1.0, -.12); g.add(horn);
  add(new THREE.CylinderGeometry(.015, .03, .16, 8), brass, 0, .93, -.16);
  // the controls on the front of the case (z = .21): a slider for the volume, two buttons to push
  add(new THREE.BoxGeometry(.2, .012, .01), black, -.12, .73, .214);   // the slot of the volume slider
  const volume = add(new THREE.CylinderGeometry(.024, .024, .02, 12), brass, -.2, .73, .222); volume.rotation.x = Math.PI / 2;
  const next = add(new THREE.CylinderGeometry(.028, .028, .02, 14), brass, .1, .73, .22); next.rotation.x = Math.PI / 2;
  const stop = add(new THREE.CylinderGeometry(.028, .028, .02, 14), mat('#8a3a30'), .19, .73, .22); stop.rotation.x = Math.PI / 2;
  const mouth = new THREE.Vector3(0, 1.1, .3).applyMatrix4(g.matrixWorld.clone().compose(g.position, g.quaternion, g.scale));
  let angle = 0, speed = 0;
  return {
    group: g, at: [mouth.x, mouth.y, mouth.z], kind: 'gramophone', name: 'the gramophone',
    volume: { mesh: volume, axis: 'x', from: -.2, to: -.03 },
    next: { mesh: next, axis: 'z', rest: .22, pulled: .205 },
    stop: { mesh: stop, axis: 'z', rest: .22, pulled: .205 },
    /** every frame: turn the record while it plays, a little faster with the sound */
    play(on, loud, dt) { speed += ((on ? 1 : 0) - speed) * Math.min(1, dt * 1.5); angle += speed * dt * 3.5; platter.rotation.y = angle; arm.rotation.y = on ? -.35 + .04 * Math.sin(angle * .07) : .5; }
  };
}
