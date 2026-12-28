// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The seven characters of the classic board, the eight of the Italian one and the mix-and-match men of every other map, as the players' bodies. The models, their poses and
// their walk (people/) come from the avatar work. This file ties them to a live player: where he
// goes, where he looks, his mouth, and in a headset where his hands are.
import { GLTFLoader } from '../vendor/three/addons/loaders/GLTFLoader.js';
import { makeAvatar } from './people/avatar.js';
import { join, manOf, TONES } from './people/mix.js';

export const CAST = {
  europe: { england: 'england', france: 'france', germany: 'germany', italy: 'italy', austria: 'austria', russia: 'russia', turkey: 'turkey' },
  italy: Object.fromEntries(['venice', 'milan', 'florence', 'papacy', 'austria', 'naples', 'france', 'turkey'].map(n => [n, (n === 'turkey' ? 'turks' : n) + '_1454'])) };
/** Who plays whom: power -> model. A map without characters of its own gets stand-ins of stone from the mix-and-match set, in the order of its powers, for whoever has not chosen a character. */
export const castOf = (board, powers) => CAST[board] || Object.fromEntries(powers.map((p, i) => [p, manOf(i)]));
// how each of them stands when he has stood still for a moment
const IDLE = { england: 'lapel', france: 'stand', germany: 'stand', italy: 'relax', austria: 'folded', russia: 'folded', turkey: 'relax',
  venice_1454: 'lapel', milan_1454: 'stand', florence_1454: 'relax', papacy_1454: 'point', austria_1454: 'folded', naples_1454: 'welcome', france_1454: 'stand', turks_1454: 'relax',
  toga: 'relax', suit: 'lapel', robe: 'folded', general: 'stand', poncho: 'relax', overalls: 'stand' };
const files = {}, bytes = f => files[f] ||= fetch(`/villa/people/${f}.glb`).then(r => { if (!r.ok) throw new Error(`${f}: ${r.status}`); return r.arrayBuffer(); }).catch(e => { delete files[f]; throw e; });
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

const open = (THREE, b) => new Promise((ok, no) => new GLTFLoader().parse(b, '', ok, no));
/** A 'body-head-tone' man from the mix-and-match set, in his player's colour. Everybody wears the same trunks in the water. */
const mixed = async (THREE, body, head, tone, swim, colour) => { const [b, h] = await Promise.all([`body_${swim ? 'trunks' : body}`, `head_${head}`].map(f => bytes('mix/' + f).then(d => open(THREE, d)))); return join(THREE, b, h, colour, TONES[tone] || TONES.stone); };

/** One character. `skin` makes his material, so that he is lit like everything else in the room. `colour` is for the men of the mix-and-match set, who have none of their own. */
export async function makePerson(THREE, who, swim, skin, colour) {
  const [kind, head, tone] = who.split('-'), A = await makeAvatar(THREE, GLTFLoader, head ? await mixed(THREE, kind, head, tone, swim, colour) : await bytes(who + (swim ? '_swim' : '')), kind), { root, mesh, bones } = A, mat = skin();
  mesh.material.dispose(); mesh.material = mat; let loose = 0; for (let o = mesh; o; o = o.parent) loose ||= 3 * (o.userData.towel || 0); // how much of him, at the end, is his towel
  const top = new THREE.Box3().setFromBufferAttribute(mesh.geometry.attributes.position).max.y;
  mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1, 0), 1.6); mesh.frustumCulled = true; // people behind you cost nothing
  root.updateMatrixWorld(true); const shoulder = bones.LeftUpperArm.getWorldPosition(new THREE.Vector3()), length = bones.LeftLowerArm.position.length() + bones.LeftHand.position.length();
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3(), t = new THREE.Vector3(), elbow = new THREE.Vector3(), wrist = new THREE.Vector3(), hand = new THREE.Vector3(), lag = new THREE.Vector3(), q = new THREE.Quaternion(), p = new THREE.Quaternion();
  const near = v => Math.atan2(Math.sin(v), Math.cos(v)); let still = 9, talked = -9, pose = '', clock = Math.random() * 9;
  const strike = (name, at) => { if (name !== pose) { pose = name; A.pose(name, at); } };
  strike(IDLE[kind], true);

  /** Point a bone (it runs along its own +y) at a place in the world, by the shortest way from where it is. */
  const point = (bone, to) => { bone.updateWorldMatrix(true, false); bone.getWorldPosition(a); bone.getWorldQuaternion(q); n.set(0, 1, 0).applyQuaternion(q); t.copy(to).sub(a).normalize(); p.setFromUnitVectors(n, t).multiply(q); bone.parent.getWorldQuaternion(q); bone.quaternion.copy(q.invert().multiply(p)); };
  /** Reach for a hand's place: two bones, and an elbow that hangs down and out. */
  const u0 = new THREE.Quaternion(), l0 = new THREE.Quaternion(), reach = (s, hand, much = 1) => {
    const U = bones[s + 'UpperArm'], L = bones[s + 'LowerArm']; u0.copy(U.quaternion); l0.copy(L.quaternion); const l1 = L.position.length(), l2 = bones[s + 'Hand'].position.length(); U.updateWorldMatrix(true, false); U.getWorldPosition(b);
    c.copy(hand).sub(b); const d = clamp(c.length(), .08, (l1 + l2) * .995); c.normalize(); const along = (d * d + l1 * l1 - l2 * l2) / (2 * d), out = Math.sqrt(Math.max(0, l1 * l1 - along * along));
    elbow.set(s === 'Left' ? .45 : -.45, -1, -.25).applyQuaternion(root.quaternion); elbow.addScaledVector(c, -elbow.dot(c)).normalize().multiplyScalar(out).addScaledVector(c, along).add(b); wrist.copy(c).multiplyScalar(d).add(b);
    point(U, elbow); point(L, wrist); if (much < 1) { U.quaternion.copy(u0.slerp(U.quaternion, much)); L.quaternion.copy(l0.slerp(L.quaternion, much)); } };

  return {
    root, mat, top, chin: bones.Head.getWorldPosition(new THREE.Vector3()).y + .02, chest: shoulder.y - .20, arm: shoulder.z + length * .72, low: f => A.seatGap * (f.sat || 0),
    /** With or without the towel round his neck (only somebody in trunks has one). */
    towel(on) { mesh.geometry.setDrawRange(0, on || !loose ? Infinity : mesh.geometry.index.count - loose); },
    /** `f`: where he is and how fast he goes (metres a second), where he looks, his mouth and hands. */
    step(dt, f) {
      still = Math.hypot(f.vx, f.vz) > .15 ? 0 : still + dt; clock += dt;
      const sat = f.sat || 0; strike(f.seat ? (f.open > .15 ? talked = clock : clock - talked < 2) ? 'sitTalk' : 'sit' : f.hands || still < 1.2 ? 'relax' : IDLE[kind]);
      const w = clamp(f.wide, -1, 1), m = f.open; A.target = { aa: m * (1 - Math.abs(w)), ih: Math.max(0, w) * (.25 + .5 * m), e: Math.max(0, w) * m * .6, oh: Math.max(0, -w) * m * .7, ou: Math.max(0, -w) * (.35 + .4 * m) };
      const low = A.seatGap * sat; A.follow(sat ? { x: f.x, y: f.y - low, z: f.z, yaw: f.yaw, pitch: f.pitch } : f, dt);
      if (f.seat) { const off = near(f.seat.yaw - root.rotation.y); root.rotation.y += off * (1 - Math.exp(-dt * 9)); A.face.yaw = clamp(near(f.yaw - root.rotation.y), -1.35, 1.35); } // knees towards the table, whatever he looks at
      A.step(dt, clock);
      if (f.hands) { // his body trails the player a little while he walks, so his hands do too
        root.updateMatrixWorld(true); ['Left', 'Right'].forEach((s, i) => reach(s, hand.copy(f.hands[i]).add(root.position).sub(lag.set(f.x, f.y - low, f.z)), f.held)); }
    },
    remove() { root.removeFromParent(); mesh.geometry.dispose(); mesh.skeleton.dispose(); mat.dispose(); }
  };
}
