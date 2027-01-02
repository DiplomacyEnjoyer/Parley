// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Out into space and back: a lockable room with a second door, a ring to hold on to some way off, and the glide between them.
//
// It is all one room. Whoever floats at the ring is still in it: the same people hear him, the same door is locked or not, and who knocks at it is seen
// out there too. So the server knows nothing new. As in drift.js nobody is in charge: every browser works out by itself which door is open, from where people
// are. Somebody in the outer doorway opens it, and only when the inner one is shut; nobody can get there on foot, only by setting out.
//
// The glide is slow, straight and without a turn of the head, because anything else makes people sick. Whoever wants no ride is there at once.
//   `space` (in a place file): { room, at: [x, z] of the middle, up: its floor, ring: [x, z, floor, radius] }; the world gives S.outside (wheel_out.js)
import { FLAT_H } from './flatface.js';

const TOP = 2.4, GAIN = .7, EYE = 1.66, TAU = 2 * Math.PI, SPOTS = [0, 100, -100, 50, -50, 140, -140]; // metres a second and per second squared; where one floats, in degrees from the side away from the ship
const ease = (t, d) => { const a = Math.min(TOP / GAIN, Math.sqrt(d / GAIN)), v = a * GAIN, T = a + d / v; return t <= 0 ? 0 : t < a ? GAIN * t * t / 2 : t < T - a ? v * (t - a / 2) : t < T ? d - GAIN * (T - t) * (T - t) / 2 : d; };
const long = d => { const a = Math.min(TOP / GAIN, Math.sqrt(d / GAIN)); return a + d / (a * GAIN); }, bend = a => Math.atan2(Math.sin(a), Math.cos(a));

export function createSpace(K, S, P, { me, others, doors, ride, color, picture, headset, hand, chin }) {
  const { THREE, camera, cam } = K, W = S.outside, { room: ROOM, at: [CX, CZ], up: UP, ring: [RX, RZ, RY, RR] } = P, V = (x, y, z) => new THREE.Vector3(x, y, z), MAP = .34;
  const LOCK = V(CX, UP, CZ + 1.2), IN = V(CX, UP, CZ + .7), BRINK = V(CX, UP, CZ + 2.9), spotAt = (deg, r = RR) => { const a = deg * Math.PI / 180; return V(RX + r * Math.sin(a), RY, RZ + r * Math.cos(a)); };
  const isOut = p => p.z > CZ + 1.9, atLock = p => Math.abs(p.x - CX) < .6 && p.z > CZ + 1.08 && p.z < CZ + 5 && p.y < UP + 2.2, suits = new Map(); let outer = 0, trip = null, rim = 0, lift = 0, raised = false, clock = performance.now();

  /** From the doorway to a place at the ring: straight to its near side, then round it, behind the backs of those who hold on to it. */
  const track = deg => { const near = Math.sign(deg || 1) * 168, p = [LOCK.clone(), BRINK.clone()], n = 24, from = near; p.push(spotAt(from, RR + .8)); const arc = deg - from, m = Math.max(1, Math.ceil(Math.abs(arc) / 8)); for (let i = 1; i <= m; i++) p.push(spotAt(from + arc * i / m, RR + .8 * Math.min(1, (m - i) / 3))); const l = [0]; for (let i = 1; i < p.length; i++) l.push(l[i - 1] + p[i].distanceTo(p[i - 1]));
    return { far: l[l.length - 1], turn: l[2], at(s, v) { let i = 1; while (i < l.length - 1 && l[i] < s) i++; const k = Math.min(1, Math.max(0, (s - l[i - 1]) / (l[i] - l[i - 1] || 1))); return v.lerpVectors(p[i - 1], p[i], k); } }; };
  const people = () => [...others.values()].filter(o => o.zone === ROOM && o.fig.to).map(o => ({ id: o.id, x: o.fig.to.x, y: o.fig.to.y, z: o.fig.to.z })), feet = () => ({ x: me.x, y: me.y - EYE, z: me.z });
  /** The emptiest place at the ring, the one opposite the ship first. */
  const free = not => SPOTS.find(d => { const s = spotAt(d); return ![...people(), ...(me.zone === ROOM ? [{ id: me.id, ...(trip && trip.way ? trip.spot : feet()) }] : [])].filter(o => o.id !== not).some(o => Math.hypot(o.x - s.x, o.z - s.z) < 1.1 && Math.abs(o.y - s.y) < 2); }) ?? SPOTS[Math.floor(Math.random() * 7)];
  const now_ = V(0, 0, 0), last = V(0, 0, 0);
  /** me, moved there: the head keeps every movement of its own */
  const carry = p => { if (headset.on) headset.shift(p.x - last.x, p.y - last.y, p.z - last.z); else cam.pos.set(p.x, p.y + EYE, p.z); last.copy(p); };
  const land = (p, look) => { if (headset.on) headset.stand(p.x, p.y, p.z, Math.atan2(look.x - p.x, look.z - p.z)); else { cam.to = cam.tween = null; cam.pos.set(p.x, p.y + EYE, p.z); cam.yaw = Math.atan2(look.x - p.x, look.z - p.z); cam.pitch = -.06; } last.copy(p); };
  const where = () => me.zone !== ROOM ? '' : isOut(me) ? 'ring' : 'room', HUB = V(RX, RY, RZ - 3.5); // what one looks at from the ring: across it, to the ship
  const go = way => { if (trip || cam.tween && !headset.on) return; me.seat = null; raised = false; const deg = way ? free(me.id) : Math.atan2(me.x - RX, me.z - RZ) * 180 / Math.PI, t = track(deg); trip = { way, t: 0, stage: way ? 'step' : 'glide', track: t, from: V(me.x, way ? UP : me.y - EYE, me.z), spot: spotAt(deg) }; if (!way && !headset.on) trip.from.y = cam.pos.y - EYE; last.copy(trip.from); if (!headset.on) cam.to = null; if (!ride()) trip.quick = true; K.snd && K.snd.bolt && way && K.snd.bolt(); };

  const api = {
    room: ROOM, go, where, get outer() { return outer; }, get riding() { return !!trip; }, get raised() { return raised; }, sleeve(on = !raised) { raised = on && where() === 'ring' || on && !!trip; },
    /** how many are outside, me included */
    count: () => people().filter(isOut).length + (me.zone === ROOM && isOut(me) ? 1 : 0),
    now() { if (trip) trip.quick = true; },
    /** The floor, where this has a say in it: under somebody who glides it is where he is; the inner door is shut while the outer one is not. */
    floor(p) { if (trip) return Math.hypot(p.x - me.x, p.z - me.z) < .4 ? p.y - EYE : null; if ((outer > 0 || S.rooms[ROOM].sealed) && p.y > UP && Math.abs(p.z - (CZ - 2.2)) < .35 && Math.abs(p.x - CX) < 1) return null; return undefined; },
    /** what the card says: [words, buttons] or null. act: what one can do to the door */
    card(act, write) { const d = doors()[ROOM] || { pass: [] }, w = where(); if (!w) return null; const at_once = ['Be there at once', api.now, true];
      if (trip) return [trip.stage === 'step' || trip.stage === 'wait' ? 'Helmet on. The inner door shuts, then the outer one opens.' : trip.way ? 'Gliding out to the ring.' : 'Gliding back to the shell.', [at_once]];
      if (w === 'ring') return [raised ? 'The live map, on your sleeve.' : d.locked ? 'Nobody on board can hear you, and nobody can follow.' : 'Nobody on board can hear you. Anyone can come after you.', raised ? [['Write orders', write, true], ['Lower your arm', () => api.sleeve(false)]] : [['Map on your sleeve', () => api.sleeve(true), true], ['Back to the ship', () => go(false)], d.locked ? ['Let others follow', () => act('unlock')] : ['Lock the shell', () => act('lock')]]];
      if (d.locked && (d.pass || []).includes(me.id)) return null;
      const n = api.count(), out = ['Go outside', () => go(true), true]; return [(d.locked ? 'Locked. Nobody can walk in or hear you.' : 'The shell. Anyone can walk in. The far door leads out into space.') + (n ? ` ${n === 1 ? 'One is' : n + ' are'} outside.` : ''), d.locked ? [out, ['Unlock', () => act('unlock')], ['Back to the gallery', () => act('open')]] : [out, ['Close and lock', () => act('lock')]]]; },
    step() { const t = performance.now(), dt = Math.min(.25, (t - clock) / 1000); clock = t; const all = people(), mine = me.zone === ROOM ? feet() : null, r = S.rooms[ROOM], door = S.doors[ROOM]; if (trip && (!mine || cam.tween && !headset.on || Math.hypot(mine.x - last.x, mine.z - last.z) > 1.6)) trip = null; // somebody has put me elsewhere: the turn is over, or the door was opened for me
      const want = all.some(atLock) || !!mine && (trip ? trip.stage !== 'step' && atLock(last) : false); r.sealed = want || outer > 0; outer = want && door.k > .97 ? Math.min(1, outer + dt / 1.1) : want ? outer : Math.max(0, outer - dt / 1.1);
      if (trip) move(dt); const out = !!mine && (isOut(mine) || !!trip); if (!out) raised = false;
      rim += ((out ? 1 : 0) - rim) * (1 - Math.exp(-dt * 5)); if (rim < .004) rim = 0; W.uIn.value = Math.min(1, rim * 1.02); W.uAsp.value = camera.aspect; W.helmet.visible = rim > 0; W.mask.visible = !headset.on; W.real.visible = headset.on && rim > .5;
      if (S.adrift && S.adrift.wheel && mine && isOut(mine)) { const w = S.adrift.wheel; w.visible = true; w.material.uniforms.uSeen.value = 1; K.U.uAway.value = 1; seeing = true; } else if (seeing) { seeing = false; S.adrift.wheel.visible = false; S.adrift.wheel.material.uniforms.uSeen.value = 0; K.U.uAway.value = 0; }
      W.pose({ outer, out: api.count() }); sleeve(dt, out); },
    /** Just before the picture is drawn: whoever is outside, or in the shell with its outer door open, wears a suit instead of his own clothes. */
    dress() { const on = new Set(), t = performance.now() / 1000; for (const o of others.values()) { const f = o.fig, p = f.to; if (!p || o.zone !== ROOM || !(isOut(f) || r_sealed()) || !f.g.visible) continue; on.add(o.id); let s = suits.get(o.id); if (!s) suits.set(o.id, s = W.suit(color(o))); s.color(color(o));
        const float = isOut(f), hold = float && Math.hypot(f.x - RX, f.z - RZ) < RR + .5 && Math.abs(f.y - RY) < .6, glide = float && !hold && f.z > CZ + 4, turn = hold ? Math.atan2(RX - f.x, RZ - f.z) : f.turn; s.turn = s.turn === undefined ? turn : s.turn + bend(turn - s.turn) * .12;
        s.g.visible = true; s.g.position.set(f.x, f.y + (float ? .025 * Math.sin(t * .8 + o.id) : 0), f.z); s.g.rotation.set(glide ? .24 : 0, s.turn, hold ? .03 * Math.sin(t * .5 + o.id * 2) : 0, 'YXZ'); s.head.rotation.set(-f.pitch * .8, bend(f.yaw - s.turn), 0); s.glow(.10 + 1.4 * f.open);
        for (const q of f.parts()) if (q !== f.g) q.visible = false; for (const q of f.g.children) if (q !== f.label) q.visible = false; }
      for (const [id, s] of suits) if (!on.has(id)) { if (!others.has(id)) { s.remove(); suits.delete(id); } else s.g.visible = false; } },
    /** One of the demo's simulated players, out to the ring or back: he has x, y, z and is moved here. */
    async send(m, way, gone = () => false) { const deg = way ? free(m.id) : Math.atan2(m.x - RX, m.z - RZ) * 180 / Math.PI, t = track(deg), p = V(0, 0, 0), set = q => { m.x = q.x; m.y = q.y; m.z = q.z; }, wait = s => new Promise(r => setTimeout(r, s * 1000)); m.eye = null; m.path = null; if (way) { set(LOCK); m.want = 0; for (let i = 0; i < 60 && outer < .95 && !gone(); i++) await wait(.1); } const T = long(t.far), t0 = performance.now(); for (;;) { const s = (performance.now() - t0) / 1000; if (gone() || s > T) break; const d = ease(s, t.far); t.at(way ? d : t.far - d, p); set(p); m.want = way && d < t.turn ? 0 : !way && t.far - d < t.turn ? Math.PI : Math.atan2(RX - p.x, RZ - p.z); await wait(.05); } if (!gone()) set(way ? t.at(t.far, p) : IN); }
  };
  let seeing = false; const r_sealed = () => S.rooms[ROOM].sealed && outer > 0;
  const move = dt => { const q = trip; q.t += dt;
    if (q.quick && (q.stage !== 'step' || q.t > .35)) { land(q.way ? q.spot : IN, q.way ? HUB : V(CX, UP, CZ - 3)); if (q.way) { last.copy(q.spot); } trip = null; return; }
    if (q.stage === 'step') { const k = Math.min(1, q.t / 1.0); now_.lerpVectors(q.from, LOCK, k * k * (3 - 2 * k)); carry(now_); if (!headset.on) cam.yaw += bend(0 - cam.yaw) * Math.min(1, dt * 3.5); if (k === 1) { q.stage = 'wait'; q.t = 0; } return; }
    if (q.stage === 'wait') { if (!headset.on) { cam.yaw += bend(0 - cam.yaw) * Math.min(1, dt * 3.5); cam.pitch += (.10 - cam.pitch) * Math.min(1, dt * 2); } if (outer > .97) { q.stage = 'glide'; q.t = 0; } return; }
    const d = ease(q.t, q.track.far), s = q.way ? d : q.track.far - d; q.track.at(s, now_); carry(now_); if (!headset.on) { if (s > q.track.turn) { const to = Math.atan2(HUB.x - now_.x, HUB.z - now_.z); cam.yaw += bend(to - cam.yaw) * Math.min(1, dt * 1.6); cam.pitch += (-.08 - cam.pitch) * Math.min(1, dt); } else if (!q.way && s > q.track.turn - 5) cam.yaw += bend(Math.PI - cam.yaw) * Math.min(1, dt * 1.6); }
    if (q.t >= long(q.track.far)) { if (q.way) { trip = null; if (headset.on) land(q.spot, HUB); } else { trip = null; carry(IN); } } };
  /* ---- the map on the sleeve: the picture of the maps on the walls, so it is always the board as it stands ---- */
  const face = new THREE.Mesh(new THREE.PlaneGeometry(MAP, MAP * FLAT_H), new THREE.MeshBasicMaterial({ color: '#e6ddcc', fog: false, toneMapped: false })); face.position.z = .009; W.frame(MAP, MAP * FLAT_H); W.plate.add(face); camera.add(W.helmet); if (!camera.parent) (K.rig || K.scene).add(camera); const q_ = new THREE.Quaternion(), strap = new THREE.Matrix4().makeBasis(V(0, 0, -1), V(-1, 0, 0), V(0, 1, 0)), strapQ = new THREE.Quaternion().setFromRotationMatrix(strap);
  const same = () => { if (face.material.map !== picture.map) { face.material.map = picture.map; face.material.needsUpdate = true; } };
  const sleeve = (dt, out) => { const g = W.sleeve;
    if (headset.on) { const w = out && headset.wrist && headset.wrist(); g.visible = !!w; same(); if (!w) return; if (g.parent !== (K.rig || K.scene)) (K.rig || K.scene).add(g); W.arm.visible = false; g.scale.setScalar(.62); g.quaternion.copy(w.turn).multiply(strapQ); g.position.copy(w.at).add(now_.set(0, .05, .13).applyQuaternion(w.turn)); return; } // on the back of the left wrist, as one reads a watch
    lift += ((raised && !hand.open ? 1 : 0) - lift) * (1 - Math.exp(-dt * 7)); if (lift < .004) lift = 0; g.visible = lift > 0; same(); if (!lift) return; if (g.parent !== camera) { camera.add(g); W.arm.visible = true; } const h = Math.tan(camera.fov * Math.PI / 360) / camera.zoom, w = h * camera.aspect, k = Math.min(h * .95, w * .95) * 1.7 / .9, s = .2; // drawn small and near, so that no rail cuts into it
    g.scale.setScalar(s * k); g.quaternion.identity(); g.rotation.set(-.12, .16, .05 - .5 * (1 - lift)); g.position.set((-w * .47) * s, (-h * .30 - (1 - lift) * h * 1.7) * s, -s); };
  return api;
}
