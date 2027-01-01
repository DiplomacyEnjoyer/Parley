// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A piano one can play: click or tap its keys, or press them with the fingers in a headset. Everybody near enough hears it, as far as a voice carries.
// It costs nothing until somebody walks up to it: only then are the recordings fetched (sounds/README.md says whose they are), and nothing is drawn but the key that is down.
//   `at`, `yaw` (in a place file): where its model stands; `sound`: another recording in its place, such as the bowed strings of Leonardo's viola organista. The measures of the keyboard are those of piano() in airship-source/ship.py.
import { loudness } from './voice.js';
const KEY = .0345, LEFT = -.627, WHITES = 36, TOP = .722, BLACK = .735, FRONT = .60, BACK = .42, DEEP = .52, STEPS = [0, 2, 4, 5, 7, 9, 11], SHARP = [1, 1, 0, 1, 1, 1, 0], EVERY = 6, SLOT = 3.4, REACH = 12, MOST = 20, NEAR = 1.7;

/** Which key lies under this point (metres from the piano's own middle: x to the right, z towards the player), 0 is the lowest C; or null. */
export function keyAt(x, z) {
  if (z > FRONT || z < BACK) return null; const i = Math.floor((x - LEFT) / KEY); if (i < 0 || i >= WHITES) return null; const n = i => 12 * Math.floor(i / 7) + STEPS[i % 7];
  if (z < DEEP) for (const j of [i - 1, i]) if (j >= 0 && j < WHITES - 1 && SHARP[j % 7] && Math.abs(x + .5925 - KEY * j) < .009) return { n: n(j) + 1, x: -.5925 + KEY * j, black: true };
  return { n: n(i), x: LEFT + KEY * (i + .5), black: false }; }

export function createPiano(K, { at, yaw, sound: voice = 'piano' }, { ear, send }) {
  const { THREE, scene } = K, g = new THREE.Group(); g.position.set(...at); g.rotation.y = yaw; scene.add(g); g.updateMatrixWorld(); const back = g.matrixWorld.clone().invert(), p = new THREE.Vector3(), d = new THREE.Vector3(), M = new THREE.Matrix4();
  const shade = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#2a1a10', transparent: true, opacity: .45, depthWrite: false }), 10), down = []; shade.visible = false; shade.frustumCulled = false; g.add(shade);
  let sound = null, starts = [], asked = false; const ringing = [], tips = new Map(), middle = new THREE.Vector3(0, 1, FRONT).applyMatrix4(g.matrixWorld);
  const fetchIt = () => { asked = true; fetch(new URL(`./sounds/${voice}.mp3`, import.meta.url)).then(r => { if (!r.ok) throw r.status; return r.arrayBuffer(); }).then(b => { const C = window.OfflineAudioContext || window.webkitOfflineAudioContext; return new C(1, 1, 32000).decodeAudioData(b); }).then(b => { const a = b.getChannelData(0), r = b.sampleRate; // some browsers add a moment of silence at the front, so look where each note begins
    for (let k = 0; (k + .5) * SLOT < b.duration; k++) { let i = Math.max(0, Math.floor((k * SLOT + .03) * r)); const end = i + r * .3; while (i < end && Math.abs(a[i]) < .012) i++; starts.push(Math.max(0, i / r - .004)); } sound = b; }).catch(e => { console.warn('piano', e); setTimeout(() => { asked = false; }, 10000); }); };
  /** One note, as loud and from the side it has for me. */
  const ring = n => { const a = K.snd.ac, me = ear(), key = n % 12; down.push({ n, t: performance.now() }); if (!sound || !K.snd.on || !a || me.zone) return; const dx = middle.x - me.x, dz = middle.z - me.z, far = Math.hypot(dx, middle.y - me.y, dz), loud = loudness(far, REACH); if (loud < .004) return;
    const k = Math.min(starts.length - 1, Math.round(n / EVERY)), s = a.createBufferSource(), v = a.createGain(), side = a.createStereoPanner ? a.createStereoPanner() : null, t = a.currentTime, rate = 2 ** ((n - k * EVERY) / 12), len = (SLOT - .15) / rate; s.buffer = sound; s.playbackRate.value = rate; v.gain.value = .5 * loud;
    if (side) { side.pan.value = far < .4 ? 0 : .7 * (-dx * Math.cos(me.yaw) + dz * Math.sin(me.yaw)) / far; s.connect(v).connect(side).connect(K.snd.out); } else s.connect(v).connect(K.snd.out);
    s.start(t, starts[k], len); const one = { s, v }; ringing.push(one); s.onended = () => { v.disconnect(); side && side.disconnect(); const i = ringing.indexOf(one); if (i >= 0) ringing.splice(i, 1); }; if (ringing.length > MOST) { const o = ringing.shift(); o.v.gain.setTargetAtTime(0, t, .03); o.s.stop(t + .15); } };
  const gaps = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(Array.from({ length: WHITES - 1 }, (_, i) => { const x = LEFT + KEY * (i + 1), y = TOP + .001; return [x, y, FRONT - .002, x, y, SHARP[i % 7] ? DEEP : BACK]; }).flat(), 3)), new THREE.LineBasicMaterial({ color: '#8d8378' })); gaps.visible = false; g.add(gaps); // where one white key ends and the next begins, for whoever stands at it
  const press = n => { piano.used = true; ring(n); send({ t: 'note', n }); };
  const piano = { press, used: false, near: false, over: false, get ready() { return !!sound; }, hear: n => { if (!asked) return; ring(n); },
    /** Is this line of sight on the keyboard, or just beside it? */
    at(ray) { p.copy(ray.origin).applyMatrix4(back); d.copy(ray.direction).transformDirection(back); const s = (TOP - p.y) / d.y; return d.y < -.05 && s > 0 && Math.abs(p.x + d.x * s) < .85 && Math.abs(p.z + d.z * s - .45) < .5; },
    /** a click or a tap: true if it was on a key */
    tap(ray) { if (!piano.near) return false; p.copy(ray.origin).applyMatrix4(back); d.copy(ray.direction).transformDirection(back); if (d.y > -.05) return false; const s = (TOP - p.y) / d.y; if (s < 0 || s > 2.6) return false; const k = keyAt(p.x + d.x * s, p.z + d.z * s); if (!k) return false; press(k.n); return true; },
    /** `points`: the fingertips in a headset, [[name, x, y, z]…] */
    step(points) { const me = ear(), far = Math.hypot(me.x - middle.x, me.z - middle.z), level = Math.abs(me.y - middle.y) < 1.2 && !me.zone; piano.near = gaps.visible = level && far < NEAR; if (level && far < REACH * .5 && !asked && K.snd.on) fetchIt();
      piano.over = false; if (piano.near && points) for (const [name, x, y, z] of points) { p.set(x, y, z).applyMatrix4(back); if (Math.abs(p.x) < .8 && p.z > .2 && p.z < .8 && Math.abs(p.y - TOP) < .2) piano.over = true; const k = keyAt(p.x, p.z), top = k && k.black ? BLACK : TOP, was = tips.get(name); if (!k || p.y > top + .012 || p.y < top - .1) { tips.set(name, k && p.y > top ? 'above' : ''); continue; } if (p.y > top + .003) continue; if (was === 'above' || typeof was === 'number' && was !== k.n) press(k.n); if (was) tips.set(name, k.n); } // from above, or sliding on from key to key
      const now = performance.now(); while (down.length && (now - down[0].t > 220 || down.length > 10)) down.shift(); if (shade.visible = down.length > 0) { down.forEach((o, i) => { const s = o.n % 12, black = [1, 3, 6, 8, 10].includes(s), w = 7 * Math.floor(o.n / 12) + (black ? STEPS.indexOf(s - 1) : STEPS.indexOf(s)); M.makeScale(black ? .015 : KEY * .94, 1, black ? .1 : .178).setPosition(black ? -.5925 + KEY * w : LEFT + KEY * (w + .5), black ? BLACK + .0015 : TOP + .0012, black ? .47 : .511); shade.setMatrixAt(i, M); }); shade.count = down.length; shade.instanceMatrix.needsUpdate = true; } } };
  return piano; }
