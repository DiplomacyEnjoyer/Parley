// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The villa in a headset, through the browser (WebXR). The world never moves around the
// player: when they walk or turn, the headset's own zero point moves instead, so head
// positions are always real villa positions and everything else works as it does on a screen.
//
// Everything can be done with bare hands, and nothing hangs in the air until it is asked for:
//   travel   point at the floor and pinch: a ring shows where you will land, letting go takes you there
//   turn     swipe your thumb along your index finger (Meta's own gesture for it), for whoever sits in a chair that does not turn
//   panel    hold an open palm to your face, keep it still and look at it for a moment: the map and order sheet open within
//            arm's reach, to touch with a fingertip or to pinch at from further off; the same gesture closes them
//   doors    a small sign beside a door when you stand at it: touch it, or point and pinch
// (Pinching while you look at your palm belongs to the headset itself: it leaves VR.)
// With controllers: the left stick walks, the right stick turns in steps, the trigger is the pinch, either
// grip opens and closes the map, A or X is the first thing on the sign, B or Y the second, and pressing the
// left stick in switches the speed readout on and off (speed.js).

import { LIGHT, RATE, SHARP } from './lighter.js';

const EYE = 1.66, PACE = 2;
// the panel is held like an open folder: `far` from the eyes, `low` radians below them (less when seated, for the table), and never further down than `least`; `half` is how far it reaches up from its middle
const MAP = { far: .56, low: .72, seated: .62, least: .98, half: .27 }, WORDS = { away: 1.2, drop: .5 }; // metres in front of the eyes, and below them
const PALM = .7, PALM_TALKING = 1.3, STILL = .22; // seconds to look at an open palm, also while talking with one's hands, and how fast it may move meanwhile (m/s)
const EYES = 1.05, NOD = .13; // the panel counts only for somebody whose head is turned towards it, within this many radians, and bowed at least this much: hands that talk pass through it all the time
const OFF = .65; // metres from a seat at which one is no longer sitting on it
const HOLD = .22, FAR = 9; // seconds a pinch must last before it counts as travelling, and how far one can go at once

export function createHeadset(K, { playing = () => false, ground: land0, stride, solid, wet, pool, table, seat, press, text, note, sign, talking, faces, map, gauge }) {
  const { THREE, renderer, scene, camera } = K, xr = renderer.xr, V = () => new THREE.Vector3(); let base = null, x = 0, y = 0, z = 0, yaw = 0, turned = false; const was = {};
  xr.enabled = true; if (LIGHT) xr.setFramebufferScaleFactor(SHARP); xr.setReferenceSpaceType('local-floor');
  const h = { on: false }, up = new THREE.Vector3(0, 1, 0), turn = new THREE.Quaternion(), p = V(), f = V(), q = V(), M = new THREE.Matrix4();

  /* ---- where the player is ---- */
  // x, y, z, yaw: where the headset's floor point is in the villa, and which way its own "ahead" (minus z) points
  const settle = () => { if (!base) return; turn.setFromAxisAngle(up, yaw); const inv = turn.clone().invert(), o = p.set(-x, -y, -z).applyQuaternion(inv); xr.setReferenceSpace(base.getOffsetReferenceSpace(new XRRigidTransform({ x: o.x, y: o.y, z: o.z }, { x: inv.x, y: inv.y, z: inv.z, w: inv.w }))); };
  const local = () => { f.set(camera.position.x - x, 0, camera.position.z - z); return f.applyAxisAngle(up, -yaw); }; // the head, seen from the floor point
  h.stand = (tx, ty, tz, look) => { if (h.fresh) stand(tx, ty, tz, look); else dim(() => stand(tx, ty, tz, look)); };
  // the camera itself only hears of a new place with the next picture, so say it here already
  const moved = lift => { camera.position.set(x + f.x, y + lift, z + f.z); };
  const stand = (tx, ty, tz, look) => { // put the head over a spot, looking along `look` (0 = plus z)
    const lift = camera.position.y - y, l = local().clone(); camera.getWorldDirection(p); const gaze = Math.atan2(p.x, p.z); yaw += h.fresh ? look + Math.PI - yaw : look - gaze; h.fresh = false; l.applyAxisAngle(up, yaw); x = tx - l.x; y = ty; z = tz - l.z; settle(); f.copy(l); moved(lift); come(); };
  const rotate = way => { const l = local().clone(), hx = camera.position.x, hz = camera.position.z; yaw -= way * Math.PI / 4; l.applyAxisAngle(up, yaw); x = hx - l.x; z = hz - l.z; settle(); come(); };
  // Somebody who really sits on a chair would have the water over his head where the others stand in it. So the floor of a pool is raised for him until
  // his eyes are as high above the water as theirs. It goes by how high his head is on the way in, not by every nod; if it stays elsewhere for long, he is set right in a blink.
  // The same at the big table, where whoever really sits could not see the whole board: the floor rises for him, little by little, until he looks down on it like the others who stand.
  const ABOVE = .54, STANDS = 1.6, SITS = .2; let tall = EYE, off = 0; const need = (x, z, g, t) => { const w = g === null ? null : pool(x, z, g); if (w) return Math.max(0, w.y + ABOVE - g - t); const k = g === null ? 0 : table(x, z, g); return STANDS - t > SITS ? k * (STANDS - t) : 0; }, lifts = (x, z, g) => g !== null && (pool(x, z, g) || table(x, z, g) > 0), raise = (x, z, g) => need(x, z, g, tall);
  const ground = q => { const g = land0(q); return g === null ? null : g + raise(q.x, q.z, g); };
  const bathing = dt => { const c = camera.position, real = c.y - y, g = land0({ x: c.x, y: y + EYE, z: c.z }), w = lifts(c.x, c.z, g); if (!w) { if (!trip) tall += (real - tall) * Math.min(1, dt * 2); off = 0; return; } off = Math.abs(need(c.x, c.z, g, real) - need(c.x, c.z, g, tall)) > .15 ? off + dt : 0; if (off > 2.5 && !trip) { off = 0; tall = real; travel({ x: c.x, z: c.z }); } };
  h.feet = () => { const c = camera.position, g = land0({ x: c.x, y: y + EYE, z: c.z }); return lifts(c.x, c.z, g) ? Math.min(y, g) : y; }; // for the others he stands on the floor like they do
  const at = (cx, cz) => ground({ x: cx, y: y + EYE, z: cz });
  // Only the stick meets furniture. A real step or a lean goes through it: nothing may ever hold or push the view while the body moves.
  const mind = {}, step = (dx, dz, dt) => { const c = camera.position, o = { x: c.x, y: y + EYE, z: c.z }, k = wet(o), s = stride(ground, o, dx * k, dz * k, mind, solid); if (!s) return false; x += s.x - c.x; z += s.z - c.z; if (s.h !== null) y += (s.h - y) * Math.min(1, dt * 9); settle(); return true; };
  // going somewhere at once: the picture dims for a blink, because gliding there makes people sick. The others see you hurry over (figures.js).
  const lid = new THREE.Mesh(new THREE.SphereGeometry(.3, 12, 8), new THREE.MeshBasicMaterial({ color: '#120b0e', transparent: true, opacity: 0, side: THREE.BackSide, depthTest: false, depthWrite: false, toneMapped: false, fog: false })); lid.renderOrder = 90; lid.visible = false; lid.frustumCulled = false; scene.add(lid);
  let trip = null; const dim = act => { if (trip && !trip.done) trip.acts.push(act); else trip = { acts: [act], t: 0, done: false }; };
  // A seat never moves or holds the view: you arrive over it at your own height, standing or sitting as you really are, and your head stays yours. Only the body the others see sits.
  const land = to => { const s = to.seat, lift = camera.position.y - y, g = s ? s.out[1] : at(to.x, to.z); seat.take(s || null); if (g !== null) { x += to.x - camera.position.x; z += to.z - camera.position.z; y = g; settle(); camera.position.set(to.x, y + lift, to.z); come(); } }, travel = to => dim(() => land(to));
  const blink = dt => { if (!trip) return; trip.t += dt; if (trip.t > .12 && !trip.done) { trip.done = true; trip.acts.forEach(a => a()); trip.n = 4; } else if (trip.n > 0) { trip.n--; trip.t = Math.min(trip.t, .15); } // a new place takes a few pictures to arrive: stay dark until then
    lid.position.copy(camera.position); lid.material.opacity = trip.t < .12 ? trip.t / .12 : Math.max(0, 1 - (trip.t - .16) / .16); lid.visible = true; if (trip.t > .32) { trip = null; lid.visible = false; } };
  h.buzz = () => { for (const s of (xr.getSession() || { inputSources: [] }).inputSources) s.gamepad?.hapticActuators?.[0]?.pulse?.(.35, 90)?.catch?.(() => { }); }; // a short tap in a controller; bare hands have the sound
  h.travel = to => travel(to); h.floor = () => y; h.shift = (dx, dy, dz) => { x += dx; y += dy; z += dz; settle(); camera.position.x += dx; camera.position.y += dy; camera.position.z += dz; }; h.lift = to => { y = to; settle(); }; h.rate = () => Math.round((xr.getSession() || {}).frameRate || RATE); h.away = () => (xr.getSession() || {}).visibilityState !== 'visible';

  /* ---- things that stand in front of the player ---- */
  const face = o => { M.lookAt(camera.position, o.position, up); o.quaternion.setFromRotationMatrix(M); };
  const front = (away, drop) => { camera.getWorldDirection(q).setY(0); if (q.lengthSq() < 1e-4) q.set(0, 0, 1); return q.normalize().multiplyScalar(away).add(camera.position).setY(camera.position.y - drop); };
  // still in the room, until the player has gone `far` or (the card only) looks well away from it: then it comes and settles again
  const follower = (far, wide) => { let from = null, coming = true; const g = { come: () => { coming = true; }, step(o, dt, now, away, drop) {
    if (now || !from) { o.position.copy(front(away, drop)); from = camera.position.clone(); coming = false; face(o); return; } if (h.dragged === o) { from = camera.position.clone(); coming = false; return; }
    if (Math.hypot(camera.position.x - from.x, camera.position.z - from.z) > far || Math.abs(camera.position.y - from.y) > .2) coming = true; if (wide) { camera.getWorldDirection(p); f.copy(o.position).sub(camera.position); if (Math.abs(Math.atan2(p.x * f.z - p.z * f.x, p.x * f.x + p.z * f.z)) > wide || Math.abs(o.position.y - camera.position.y + drop) > .12) coming = true; }
    if (coming) { const to = front(away, drop); o.position.lerp(to, 1 - Math.exp(-dt * 6)); face(o); if (o.position.distanceTo(to) < .012) { coming = false; from = camera.position.clone(); } } } }; return g; };
  const mapPlace = follower(.9, 0), wordsPlace = follower(.5, .5), come = () => { mapPlace.come(); wordsPlace.come(); };
  // Faces come first: whoever stands or sits before you stays visible above the panel, so it sinks when their chin would be behind it. It waits while orders are being given.
  let aimed = MAP.low, looked = 0, used = 0; const clear = now => { let want = seat.now() && camera.position.y < seat.now().y + .95 ? MAP.seated : MAP.low; camera.getWorldDirection(q); const ax = q.x, az = q.z, l = Math.hypot(ax, az);
    for (const c of faces()) { const dx = c.x - camera.position.x, dz = c.z - camera.position.z, d = Math.hypot(dx, dz); if (d < .3 || d > 5 || (dx * ax + dz * az) / (d * l) < .72) continue; want = Math.max(want, Math.atan2(camera.position.y - c.y, d) + .05 + Math.atan(MAP.half / MAP.far)); }
    want = Math.min(MAP.least, want); if (now || Math.abs(want - aimed) > .04) { aimed = want; if (!now) mapPlace.come(); } };
  const place = (o, dt, now) => { const t = performance.now(), busy = t < used + 2500; if (now || !busy && t - looked > 250) { looked = t; clear(now); } mapPlace.step(o, dt, now, MAP.far * Math.cos(aimed), MAP.far * Math.sin(aimed)); }, openMap = on => map().show(on, on ? place : null);

  // two pieces of lettering: a line of news that comes and goes, and the sign beside a door with what you can do there
  const FONT = '"Libre Caslon Text", Georgia, serif', CW = 1024, CH = 300, plate = size => { const cv = document.createElement('canvas'); cv.width = CW; cv.height = CH; const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4; const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size * CH / CW), new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthTest: false, toneMapped: false, fog: false })); m.renderOrder = 50; m.visible = false; scene.add(m); return { m, tx, c: cv.getContext('2d'), size, shown: '', spots: [] }; };
  const words = plate(1.15), door = plate(.95); let over = '', post = '';
  const letter = (p, title, acts, hands) => { const k = JSON.stringify([title, acts, hands, acts.length && over]); if (k === p.shown) return; p.shown = k; const c = p.c; c.clearRect(0, 0, CW, CH); p.spots = []; c.textAlign = 'center'; let low = CH; const n = Math.min(3, acts.length);
    if (n) { low -= 104; const w = (CW - 16 - (n - 1) * 16) / n; acts.slice(0, n).forEach((a, i) => { const s = { x: 8 + i * (w + 16), y: low + 8, w, h: 88, text: a, press: () => press(i) }; c.fillStyle = i ? '#1d1216ee' : '#b04a2a'; c.beginPath(); c.roundRect(s.x, s.y, s.w, s.h, 16); c.fill(); if (over === a) { c.strokeStyle = '#ffb43c'; c.lineWidth = 7; c.stroke(); } c.fillStyle = '#fbf1e2'; c.font = `400 36px ${FONT}`; c.fillText(hands || i > 1 ? a : `${i ? 'B or Y' : 'A or X'}: ${a}`, s.x + w / 2, s.y + 56, w - 24); p.spots.push(s); }); }
    if (title) { c.font = `400 34px ${FONT}`; const lines = []; let line = ''; for (const w of title.split(' ')) { if (line && c.measureText(line + w).width > 940) { lines.push(line); line = ''; } line += w + ' '; } lines.push(line); const r = Math.min(4, lines.length), hh = r * 42 + 26; c.fillStyle = '#1d1216d8'; c.beginPath(); c.roundRect(4, Math.max(2, low - hh), CW - 8, hh, 18); c.fill(); c.fillStyle = '#fbf1e2'; lines.slice(0, r).forEach((l, i) => c.fillText(l.trim(), CW / 2, Math.max(2, low - hh) + 44 + i * 42, 980)); }
    p.tx.needsUpdate = true; };
  const spotOn = (u, v) => { const a = u * CW, b = (1 - v) * CH; return door.spots.find(s => a >= s.x - 9 && a <= s.x + s.w + 9 && b >= s.y - 9 && b <= s.y + s.h + 9); };
  const doorLook = () => { const l = door.m.visible && caster.intersectObject(door.m, false)[0], s = l && spotOn(l.uv.x, l.uv.y); return s ? { h: l, card: s } : null; };
  const doorTouch = tip => { if (!door.m.visible) return null; door.m.worldToLocal(q.copy(tip)); if (Math.abs(q.z) > .07) return null; const s = spotOn(q.x / door.size + .5, q.y / (door.size * CH / CW) + .5); return s ? { depth: q.z, h: { point: tip.clone(), distance: 0 }, card: s } : null; };
  // the sign stands still at its door, turned to you; inside a room, somebody who knocks brings it in front of you, once
  const signStep = () => { const [title, acts] = text(), on = !!title; door.m.visible = on; if (!on) { post = ''; return; } letter(door, title, acts, rays.some(r => r.live && r.hand)); const at = sign(), k = at ? at.join() : 'here'; if (k !== post) { post = k; if (at) door.m.position.set(...at); else door.m.position.copy(front(.75, .28)); } face(door.m); };

  /* ---- hands and controllers ---- */
  const glove = new THREE.MeshBasicMaterial({ color: '#cbb597' }), ball = new THREE.SphereGeometry(1, 8, 6), beamG = new THREE.BufferGeometry().setFromPoints([V(), new THREE.Vector3(0, 0, -1)]), caster = new THREE.Raycaster();
  const grips = [0, 1].map(i => { const g = xr.getControllerGrip(i), m = new THREE.Mesh(ball, glove); m.scale.setScalar(.04); g.add(m); g.visible = false; scene.add(g); return g; });
  const rays = [0, 1].map(i => {
    const o = xr.getController(i), beam = new THREE.Line(beamG, new THREE.LineBasicMaterial({ color: '#ffe9b8', toneMapped: false, transparent: true, opacity: .75 })), joints = new THREE.InstancedMesh(ball, glove, 25), r = { o, beam, joints, bones: xr.getHand(i), grip: grips[i], right: false, live: false, hand: false, from: V(), dir: V(), fresh: true, past: [], hit: null, drag: null, palm: 0, held: false, wrist: V(), calm: 1, going: null, tip: V(), push: V(), near: null, hover: 0, down: false };
    beam.visible = joints.visible = false; beam.frustumCulled = joints.frustumCulled = false; scene.add(beam, joints);
    o.addEventListener('connected', e => { Object.assign(r, { right: e.data.handedness === 'right', hand: !!e.data.hand, live: true, fresh: true, past: [], palm: 0 }); grips[i].children[0].visible = !r.hand; }); o.addEventListener('disconnected', () => { r.live = beam.visible = joints.visible = false; drop(r); });
    o.addEventListener('squeezestart', () => { if (h.on && !r.hand) openMap(!map().open); });
    // closing the fingers pulls the ray aside a little, so a pinch counts for what the hand pointed at just before
    const before = () => { const t = performance.now(), old = r.hand && r.past.filter(a => a.t < t - 80 && a.t > t - 260).pop(); return old ? old.hit : r.hit; };
    o.addEventListener('selectstart', () => { if (!h.on || r.palm) return; const l = r.near || before();
      if (l && l.bar === 'drag') { h.dragged = map().group; const from = r.near ? r.tip : l.h.point; r.drag = { far: r.near ? 0 : r.from.distanceTo(from), off: map().group.position.clone().sub(from) }; } else if (r.near || !l && playing()) return; else if (!l) r.going = { t: 0, to: null }; else if (r.hand) act(l); });
    o.addEventListener('select', () => { if (h.on && !r.hand && !r.drag && !r.going) act(r.hit); });
    o.addEventListener('selectend', () => { const g = r.going; drop(r); if (h.on && g && g.to && g.t >= HOLD) { K.snd.tick && K.snd.tick(); travel(g.to); } }); return r; });
  const drop = r => { r.going = null; if (r.drag) { r.drag = null; h.dragged = null; } };
  const act = l => { if (!l) return; if (l.card) { K.snd.tick && K.snd.tick(); l.card.press(); } else if (l.bar === 'close') openMap(false); else if (l.bar === 'mute') { map().mute(); K.snd.tick && K.snd.tick(); } else if (!l.bar) { used = performance.now(); map().act(l); } };
  h.hands = () => grips.every(g => g.visible) ? (rays[0].right ? [grips[1], grips[0]] : grips).flatMap(g => { g.getWorldPosition(p); return [p.x, p.y, p.z]; }) : []; // the left hand first
  /** the fingertips, for whatever can be played with them; a controller counts as one finger */
  const NAILS = ['thumb-tip', 'index-finger-tip', 'middle-finger-tip', 'ring-finger-tip', 'pinky-finger-tip']; h.tips = () => rays.flatMap((r, i) => { if (!r.live) return []; if (!r.hand) { r.grip.getWorldPosition(p); return [[i + 'grip', p.x, p.y - .03, p.z]]; } return NAILS.map(n => { const j = joint(r, n); return j && [i + n, ...p.setFromMatrixPosition(j.matrix).toArray()]; }).filter(Boolean); });
  // where you would land, the way there, and how long you have looked at your palm
  const ring = new THREE.Mesh(new THREE.RingGeometry(.16, .22, 28).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#ffcf7a', transparent: true, opacity: .85, depthWrite: false, toneMapped: false })), dial = new THREE.Mesh(new THREE.RingGeometry(.026, .036, 24), new THREE.MeshBasicMaterial({ color: '#ffb43c', depthTest: false, toneMapped: false, side: THREE.DoubleSide })); ring.visible = dial.visible = false; ring.renderOrder = 4; dial.renderOrder = 70; scene.add(ring, dial);
  const ARC = 26, bow = new THREE.Line(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(ARC * 3), 3)), new THREE.LineBasicMaterial({ color: '#ffcf7a', transparent: true, opacity: .8, toneMapped: false })); bow.frustumCulled = false; bow.visible = false; scene.add(bow);
  // like throwing a ball: easier to aim far away than a straight line, and it reaches up a stair
  const throwTo = r => { const a = bow.geometry.attributes.position; let n = 0, hit = null; p.copy(r.from); f.copy(r.dir).multiplyScalar(6.2); const dt = .045; for (; n < ARC; n++) { a.setXYZ(n, p.x, p.y, p.z); const s = f.y < 0 && seat.at(p); if (s) { hit = { x: s.x, y: s.y, z: s.z, seat: s }; n++; break; } const g = at(p.x, p.z); if (g !== null && p.y <= g + .02 && f.y < 0) { if (!solid || solid(p.x, g, p.z) > .02) hit = { x: p.x, y: g, z: p.z }; n++; break; } p.addScaledVector(f, dt); f.y -= 9.8 * dt; } bow.geometry.setDrawRange(0, n); a.needsUpdate = true; return hit && Math.hypot(hit.x - camera.position.x, hit.z - camera.position.z) < FAR ? hit : null; };
  const joint = (r, n) => { const j = r.bones.joints[n]; return j && j.visible ? j : null; };
  const wrist_ = { at: V(), turn: new THREE.Quaternion() }, size_ = V(); /** the left wrist: where it is and how it is turned (-z to the fingers, y out of its back), or null */ h.wrist = () => { const r = rays.find(r => r.live && !r.right); if (!r) return null; const j = r.hand ? joint(r, 'wrist') : r.grip.visible ? r.grip : null; if (!j) return null; (r.hand ? j.matrix : (j.updateWorldMatrix(true, false), j.matrixWorld)).decompose(wrist_.at, wrist_.turn, size_); return wrist_; };
  const palmStep = (r, dt) => { // an open hand, its palm to your face, and your eyes on it
    const w = joint(r, 'wrist'), mid = joint(r, 'middle-finger-phalanx-proximal'), tips = ['index-finger-tip', 'middle-finger-tip', 'ring-finger-tip'].map(n => joint(r, n)); let yes = false;
    if (w && mid && tips.every(Boolean)) { p.setFromMatrixPosition(w.matrix); f.setFromMatrixPosition(mid.matrix); const open = tips.every(t => q.setFromMatrixPosition(t.matrix).distanceTo(p) > .135); f.add(p).multiplyScalar(.5); dial.position.copy(r.palm > 0 ? f : dial.position); q.setFromMatrixColumn(w.matrix, 1).negate(); p.copy(camera.position).sub(f).normalize(); const facing = q.dot(p) > .72; camera.getWorldDirection(q); yes = open && facing && -q.dot(p) > .88;
      p.setFromMatrixPosition(w.matrix); r.calm += (p.distanceTo(r.wrist) / Math.max(.004, dt) - r.calm) * Math.min(1, dt * 9); r.wrist.copy(p); if (r.calm > STILL && r.palm < PALM * .5 && !r.held) yes = false; }
    if (!yes) { r.palm = Math.max(0, Math.min(r.palm, PALM) - dt * 3); if (!r.palm) r.held = false; return; } if (r.held) { r.palm = PALM; return; } // the hand has to go away before it counts again
    r.palm += dt * (talking() ? PALM / PALM_TALKING : 1); if (r.palm >= PALM) { r.held = true; openMap(!map().open); K.snd.tick && K.snd.tick(); } };
  const drawHand = r => { let n = 0; for (const j of Object.values(r.bones.joints)) if (j.visible && n < 25) { M.copy(j.matrix).scale(q.setScalar(j.jointRadius || .008)); r.joints.setMatrixAt(n++, M); } r.joints.count = n; r.joints.visible = n > 0; r.joints.instanceMatrix.needsUpdate = true; };
  // a press goes into the surface; a hand that only sweeps by goes along it
  const meant = (r, n) => { const o = n.h.object; if (!o) return true; f.set(0, 0, -1).transformDirection(o.matrixWorld); const into = r.push.dot(f), along = Math.sqrt(Math.max(0, r.push.lengthSq() - into * into)); return r.hover > .1 && along < Math.max(.05, into * 1.3); };
  const watched = at => { camera.getWorldDirection(q); return q.y < -NOD && q.angleTo(p.copy(at).sub(camera.position)) < EYES; };
  const pointAt = (r, dt) => {
    r.o.updateWorldMatrix(true, false); p.setFromMatrixPosition(r.o.matrixWorld); f.setFromMatrixColumn(r.o.matrixWorld, 2).negate().normalize(); const k = r.fresh || !r.hand ? 1 : 1 - Math.exp(-dt * 18); r.fresh = false; r.from.lerp(p, k); r.dir.lerp(f, k).normalize(); caster.ray.origin.copy(r.from); caster.ray.direction.copy(r.dir);
    const t = r.hand && joint(r, 'index-finger-tip'); r.near = null; if (t) { q.setFromMatrixPosition(t.matrix); r.push.lerp(p.copy(q).sub(r.tip).divideScalar(Math.max(.004, dt)), .5); r.tip.copy(q); }
    if (r.drag) { if (r.drag.far) map().group.position.copy(r.dir).multiplyScalar(r.drag.far).add(r.from); else map().group.position.copy(r.tip); map().group.position.add(r.drag.off); face(map().group); r.hit = null; return; }
    // a fingertip at the panel or the sign: it presses when it reaches the surface, and has to come out again before the next press
    if (t && !r.going && r.palm < .1) { const m = map().touch(r.tip), n = m && watched(r.tip) ? m : doorTouch(r.tip); if (n) { r.hover += dt; r.near = n; r.hit = null; const deep = n.depth < .006; if (deep && !r.down) { r.down = true; if (r.ready && n.bar !== 'drag' && meant(r, n)) act(n); } else if (n.depth > .02) { r.down = false; r.ready = true; } return; } } r.down = r.ready = false; r.hover = 0;
    if (r.going) { r.going.t += dt; r.going.to = throwTo(r); r.hit = null; return; }
    let m = map().look(caster, r.hand); if (m && r.hand && !watched(m.h.point)) m = null; const c = doorLook(); const l = m && c ? (c.h.distance < m.h.distance ? c : m) : m || c;
    r.hit = r.palm ? null : l; r.past.push({ t: performance.now(), hit: r.hit }); if (r.past.length > 30) r.past.shift(); };

  h.step = dt => {
    const s = xr.getSession(); if (!s) return; K.cam.pos.copy(camera.position); let mx = 0, mz = 0, tr = 0; const now = {};
    blink(dt); for (const src of s.inputSources) { const g = src.gamepad; if (g && src.hand) for (const b of [5, 6]) now[src.handedness + 'swipe' + b] = g.buttons[b] && g.buttons[b].pressed; if (!g || src.hand) continue; const [ax, ay] = g.axes.length >= 4 ? [g.axes[2], g.axes[3]] : [g.axes[0] || 0, g.axes[1] || 0]; if (src.handedness === 'left') { mx = ax; mz = ay; } else tr = ax; for (const b of [3, 4, 5]) now[src.handedness + b] = g.buttons[b] && g.buttons[b].pressed; }
    for (const [i, keys] of [[0, ['left4', 'right4']], [1, ['left5', 'right5']]]) if (keys.some(k => now[k] && !was[k])) press(i); if (now.left3 && !was.left3) gauge();
    for (const [way, b] of [[-1, 5], [1, 6]]) if (['left', 'right'].some(k => now[k + 'swipe' + b] && !was[k + 'swipe' + b]) && !rays.some(r => r.palm || r.going)) rotate(way); Object.assign(was, now);
    if (Math.hypot(mx, mz) > .15) { if (seat.now()) { const s = seat.now(); if (!trip) travel({ x: s.out[0], z: s.out[2] }); } else { camera.getWorldDirection(p).setY(0).normalize(); step((p.x * -mz - p.z * mx) * dt * 2.2, (p.z * -mz + p.x * mx) * dt * 2.2, dt); } }
    else if (seat.now()) { const s = seat.now(); if (!trip && Math.hypot(camera.position.x - s.x, camera.position.z - s.z) > OFF) seat.take(null); } // they really walked away from it
    else { bathing(dt); const g = at(camera.position.x, camera.position.z); if (g !== null && Math.abs(g - y) > .25) { if (!trip) travel({ x: camera.position.x, z: camera.position.z }); } else if (!trip && g !== null && Math.abs(g - y) > .005) { y += (g - y) * Math.min(1, dt * 9); settle(); } }
    if (Math.abs(tr) > .6 && !turned) { turned = true; rotate(Math.sign(tr)); } else if (Math.abs(tr) < .3) turned = false;
    let seen = null, pick = '', way = null; dial.visible = bow.visible = false;
    for (const r of rays) {
      if (!r.live) continue; if (r.hand) { drawHand(r); palmStep(r, dt); if (r.palm > .12 && !r.held) { dial.visible = true; dial.scale.setScalar(.5 + 1.1 * r.palm / PALM); dial.quaternion.copy(camera.quaternion); } } else r.joints.visible = false; pointAt(r, dt);
      const l = r.near || r.hit; r.beam.visible = !!r.hit || !!(r.drag && r.drag.far); if (r.beam.visible) { r.beam.position.copy(r.from); r.beam.quaternion.setFromUnitVectors(q.set(0, 0, -1), r.dir); r.beam.scale.z = r.hit ? r.hit.h.distance : r.drag.far; } if (r.going && r.going.t > HOLD * .5) { bow.visible = true; way = r.going.to; } if (l && l.card) pick = l.card.text; else seen = seen || l; }
    over = pick; if (map().open) map().aim(seen && !seen.bar ? seen : null); ring.visible = !!way; if (way) ring.position.set(way.x, way.y + .02, way.z);
    signStep(); const news = note(); words.m.visible = !!news; if (news) letter(words, news, [], true); wordsPlace.step(words.m, dt, h.new || !news, WORDS.away, WORDS.drop); h.new = false;
  };

  h.offer = async (button, begin, end) => {
    if (!navigator.xr || !await navigator.xr.isSessionSupported('immersive-vr').catch(() => false)) return; button.hidden = false;
    button.onclick = async () => { if (h.on) { xr.getSession().end(); return; } const s = await navigator.xr.requestSession('immersive-vr', { optionalFeatures: ['local-floor', 'bounded-floor', 'hand-tracking'] }).catch(e => { console.error(e); return null; }); if (!s) return;
      s.addEventListener('end', () => { h.on = false; base = trip = null; grips.forEach(g => g.visible = false); rays.forEach(r => { r.beam.visible = r.joints.visible = false; drop(r); }); map().show(false); words.m.visible = door.m.visible = ring.visible = dial.visible = bow.visible = lid.visible = false; button.textContent = 'Enter VR'; end(); });
      await xr.setSession(s); if (LIGHT && s.updateTargetFrameRate && [...s.supportedFrameRates || []].includes(RATE)) s.updateTargetFrameRate(RATE).catch(() => { }); base = xr.getReferenceSpace(); h.fresh = h.new = true; map().show(false); x = y = z = yaw = 0; h.on = true; button.textContent = 'Leave VR'; const was = K.cam.pos.clone(); camera.position.set(0, EYE, 0); K.cam.pos.copy(was); begin(); };
  };
  h.act = act; h.rays = rays; h.door = door; h.words = words; // for web/e2e
  return h;
}
