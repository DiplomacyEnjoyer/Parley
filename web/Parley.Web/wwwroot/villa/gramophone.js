// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A horn gramophone, drawn in code: a walnut case on four legs, a turntable, a brass horn and a sloping desk with three controls and a plate.
// About 1,500 triangles and one small picture (the brass plate), so it costs a headset next to nothing.
// It offers the same shape as every music object of the game (docs/world-contract.md, `music`), so music.js drives it like Leonardo's viola organista:
//   { at, volume: { mesh, axis, from, to }, next: { mesh, axis, rest, pulled }, stop: { ... }, play(on, loud, dt) }
//   `at` is where the sound comes from (the horn's mouth, in the world's metres), `volume.mesh` slides along its axis between `from` and `to`
//   (in its parent's metres), `next` and `stop` are pushed in from `rest` to `pulled`. `group` is the model, already in the scene.
// In a place file: music: { at: [x, y, z], yaw } where at is the foot of the stand and yaw turns the front (+z of the model) round the up axis.

/** The model stands with its front towards +z, half a metre wide and about one and a half high. */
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
  // the horn: a flared brass bell on a bent neck, darker towards its throat. It rises steeply from the back of the case, so that it never hides the controls from somebody who stands before them
  const prof = [], N = 12, tint = [], c0 = new THREE.Color('#4a3210'), c1 = new THREE.Color('#d8ad4c'), c = new THREE.Color(); for (let i = 0; i <= N; i++) { const t = i / N; prof.push(new THREE.Vector2(.022 + .10 * t ** 1.5 + .17 * t ** 6, t * .56)); }
  const bell = new THREE.LatheGeometry(prof, 28); for (let k = 0; k < bell.attributes.position.count; k++) { c.copy(c0).lerp(c1, Math.min(1, .12 + bell.attributes.position.getY(k) / .56)); tint.push(c.r, c.g, c.b); } bell.setAttribute('color', new THREE.Float32BufferAttribute(tint, 3));
  const horn = new THREE.Mesh(bell, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })); const tilt = .62; horn.rotation.x = tilt; horn.position.set(0, 1.0, -.17); g.add(horn);
  add(new THREE.CylinderGeometry(.022, .03, .17, 10), brass, 0, .925, -.17);
  // the controls: a desk that slopes up towards whoever stands there, with a slider for the volume, two buttons to push, and a brass plate that says what they are and which station is on
  const desk = new THREE.Group(); desk.position.set(0, .765, .292); desk.rotation.x = -.8; g.add(desk);
  add(new THREE.BoxGeometry(.52, .19, .08), wood, 0, 0, -.041, desk);
  const cv = document.createElement('canvas'); cv.width = 768; cv.height = 256; const x = cv.getContext('2d'), tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const show = text => {
    x.fillStyle = '#c9a24e'; x.fillRect(0, 0, 768, 256); x.strokeStyle = '#4a3512'; x.lineWidth = 5; x.strokeRect(10, 10, 748, 236); x.fillStyle = '#2a1b08'; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.font = '600 58px Georgia, serif'; x.fillText(text, 384, 56, 700); x.fillRect(150, 92, 468, 3);
    x.font = '600 38px Georgia, serif'; x.fillText('Volume', 200, 218); x.fillText('Next', 500, 218); x.fillText('Stop', 660, 218); tex.needsUpdate = true;
  }; show('Silence');
  add(new THREE.PlaneGeometry(.48, .16), new THREE.MeshLambertMaterial({ map: tex }), 0, 0, .001, desk);
  add(new THREE.BoxGeometry(.2, .01, .004), black, -.115, -.012, .003, desk);   // the slot of the volume slider
  const volume = add(new THREE.CylinderGeometry(.017, .02, .022, 14), black, -.2, -.012, .012, desk); volume.rotation.x = Math.PI / 2;
  const next = add(new THREE.CylinderGeometry(.022, .024, .02, 16), wood, .0725, -.012, .012, desk); next.rotation.x = Math.PI / 2;
  const stop = add(new THREE.CylinderGeometry(.022, .024, .02, 16), mat('#8a3a30'), .1725, -.012, .012, desk); stop.rotation.x = Math.PI / 2;
  g.updateMatrixWorld(true); const mouth = new THREE.Vector3(0, 1.0 + .56 * Math.cos(tilt), -.17 + .56 * Math.sin(tilt)).applyMatrix4(g.matrixWorld);
  let angle = 0, speed = 0;
  return {
    group: g, at: [mouth.x, mouth.y, mouth.z], kind: 'gramophone', name: 'the gramophone',
    volume: { mesh: volume, axis: 'x', from: -.2, to: -.03 },
    next: { mesh: next, axis: 'z', rest: .012, pulled: .003 },
    stop: { mesh: stop, axis: 'z', rest: .012, pulled: .003 },
    /** what is on, for the plate */
    show,
    /** every frame: turn the record while it plays, a little faster with the sound */
    play(on, loud, dt) { speed += ((on ? 1 : 0) - speed) * Math.min(1, dt * 1.5); angle += speed * dt * 3.5; platter.rotation.y = angle; arm.rotation.y = on ? -.35 + .04 * Math.sin(angle * .07) : .5; }
  };
}
