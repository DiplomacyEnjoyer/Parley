// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The seven characters of the classic board, as the players' bodies. The models and their poses
// (people/) come from the avatar work; this file makes them live: they walk at the speed and in
// the direction their player moves, look where the player looks, and in a headset reach for
// where the player's hands are.
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { makeAvatar } from './people/avatar.js';

export const CAST = ['england', 'france', 'germany', 'italy', 'austria', 'russia', 'turkey'];
// how each of them stands when he has stood still for a moment
const IDLE = { england: 'lapel', france: 'stand', germany: 'stand', italy: 'relax', austria: 'folded', russia: 'folded', turkey: 'relax' };
const files = {}, bytes = who => files[who] ||= fetch(`/villa/people/${who}.glb`).then(r => { if (!r.ok) throw new Error(`${who}: ${r.status}`); return r.arrayBuffer(); }).catch(e => { delete files[who]; throw e; });
const { sin, cos, PI, hypot, min, max, atan2, abs } = Math, bend = a => atan2(sin(a), cos(a)), clamp = (v, a, b) => min(b, max(a, v));

/** One character. `mat` is made by the caller, so that he is lit like everything else in the room. */
export async function makePerson(THREE, who, skin) {
  const A = await makeAvatar(THREE, GLTFLoader, await bytes(who)), { root, mesh, bones, turn } = A, mat = skin(), DEG = 180 / PI;
  mesh.material.dispose(); mesh.material = mat;
  root.updateMatrixWorld(true); const top = new THREE.Box3().setFromBufferAttribute(mesh.geometry.attributes.position).max.y;
  mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1, 0), 1.6); mesh.frustumCulled = true; // people behind you cost nothing
  const up = {}; for (const m of ['LeftUpperArm', 'RightUpperArm', 'LeftLowerArm', 'RightLowerArm']) up[m] = bones[m].parent.getWorldQuaternion(new THREE.Quaternion());
  const LEG = bones.LeftLowerLeg.position.length() + bones.LeftFoot.position.length();
  const tmp = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), p = new THREE.Quaternion();
  const ground = root.position.y; let phase = 0, go = 0, fwd = 0, side = 0, still = 9, pose = '', clock = Math.random() * 9;
  const strike = name => { if (name !== pose) { pose = name; A.pose(name); } };
  strike(IDLE[who]); A.pose(pose, true);

  /** Swing an arm bone forward or back (degrees) from wherever its pose has put it. */
  const swingArm = (m, deg) => { q.setFromAxisAngle(tmp.set(1, 0, 0), deg / DEG); bones[m].quaternion.premultiply(p.copy(up[m]).invert().multiply(q).multiply(up[m])); };

  /** Point a bone (it runs along its own +y) at a place in the world, by the shortest way from where it is. */
  const point = (bone, to) => { bone.updateWorldMatrix(true, false); bone.getWorldPosition(a); bone.getWorldQuaternion(q); n.copy(Y).applyQuaternion(q); tmp.copy(to).sub(a).normalize(); p.setFromUnitVectors(n, tmp).multiply(q); bone.parent.getWorldQuaternion(q); bone.quaternion.copy(q.invert().multiply(p)); };
  const arm = (s, hand) => { // two bones and an elbow that hangs down and out
    const U = bones[s + 'UpperArm'], L = bones[s + 'LowerArm'], H = bones[s + 'Hand'], l1 = L.position.length(), l2 = H.position.length(); U.updateWorldMatrix(true, false); U.getWorldPosition(b);
    c.copy(hand).sub(b); const d = clamp(c.length(), .08, (l1 + l2) * .995); c.normalize(); const along = (d * d + l1 * l1 - l2 * l2) / (2 * d), out = Math.sqrt(max(0, l1 * l1 - along * along)), k = s === 'Left' ? 1 : -1;
    const elbow = new THREE.Vector3(k * .45, -1, -.25).applyQuaternion(root.quaternion); elbow.addScaledVector(c, -elbow.dot(c)).normalize().multiplyScalar(out).addScaledVector(c, along).add(b); const wrist = c.clone().multiplyScalar(d).add(b);
    point(U, elbow); point(L, wrist); };

  return {
    root, mesh, mat, top, pose: () => pose, legs: () => ({ go, fwd, side, phase }),
    /** `f`: where he is and how fast he goes (metres a second), which way body and head point, his mouth and hands. */
    step(dt, f) {
      const v = hypot(f.vx, f.vz), k = 1 - Math.exp(-dt * 9), s = sin(f.turn), o = cos(f.turn);
      go += (min(1, v / .5) - go) * k; if (v > .05) { fwd += ((f.vx * s + f.vz * o) / v - fwd) * k; side += ((f.vx * o - f.vz * s) / v - side) * k; }
      // the foot on the ground must go back exactly as fast as he goes forward: that sets the pace
      const swing = min(.62, .26 + .13 * v) * go; if (swing > .02) phase = (phase + dt * v / (LEG * min(.62, .26 + .13 * v))) % (2 * PI);
      still = v > .15 ? 0 : still + dt; clock += dt;
      strike(f.hands || still < 1.2 ? 'relax' : IDLE[who]);
      const w = clamp(f.wide, -1, 1), m = f.open; A.target = { aa: m * (1 - abs(w)), ih: max(0, w) * (.25 + .5 * m), e: max(0, w) * m * .6, oh: max(0, -w) * m * .7, ou: max(0, -w) * (.35 + .4 * m) };
      A.step(dt, clock);
      if (swing > .01) {
        for (const [L, h] of [['Left', 0], ['Right', PI]]) {
          const g = phase + h, thigh = sin(g) * swing * DEG, lift = max(0, cos(g)) ** 1.5 * (24 + 26 * min(1, v / 3)) * go; // it lifts while it swings forward
          const fw = thigh * fwd + lift * .45; turn(L + 'UpperLeg', -fw, 0, thigh * side * .7); turn(L + 'LowerLeg', lift + 4 * go, 0, 0); turn(L + 'Foot', (fw - lift) * .75, 0, -thigh * side * .6);
        }
        const sway = sin(phase) * swing * DEG; turn('Hips', 0, -sway * .16 * fwd, 0); turn('Spine', 3.5 * fwd * go * min(1, v / 2), sway * .30 * fwd, 0);
        if (!f.hands) for (const [S, h] of [['Left', PI], ['Right', 0]]) { const z = sin(phase + h) * swing * DEG * fwd; swingArm(S + 'LowerArm', -(10 + max(0, z) * .8) * go); swingArm(S + 'UpperArm', -z * .8); }
      } else turn('Hips', 0, 0, 0);
      // neck and head share the way he looks; the body follows in figures.js
      const yaw = clamp(bend(f.yaw - f.turn) * DEG, -80, 80), pitch = clamp(-f.pitch * DEG, -55, 55), nod = A.talk * sin(clock * 7) * 2.5;
      turn('Neck', pitch * .3, yaw * .35, 0); turn('Head', pitch * .7 + nod, yaw * .65, A.talk * sin(clock * 3.1) * 2.5); for (const e of ['LeftEye', 'RightEye']) turn(e, 0, 0, 0);
      root.position.set(f.x, ground + f.y + (swing > .01 ? (abs(cos(phase)) - 1) * LEG * (1 - cos(swing)) * .9 : 0), f.z); root.rotation.y = f.turn;
      for (const [i, S] of [[0, 'Left'], [1, 'Right']]) { const to = f.hands && f.hands[i]; if (to) { root.updateMatrixWorld(true); arm(S, to); } }
    },
    remove() { root.removeFromParent(); mesh.geometry.dispose(); mesh.skeleton.dispose(); mat.dispose(); }
  };
}
