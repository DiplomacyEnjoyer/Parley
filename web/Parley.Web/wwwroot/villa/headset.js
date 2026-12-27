// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The villa in a headset, through the browser (WebXR). The world never moves around the
// player: when they walk or turn, the headset's own zero point moves instead, so head
// positions are always real villa positions and everything else works as it does on a screen.
// Left stick walks, right stick turns in steps, A or X is the first button on the card, B or Y the second.
// Pressing the left stick in switches the speed readout on and off (speed.js).
// Squeezing the grip of either hand brings up the map above that hand; the other hand points at it and pulls the trigger.

import { LIGHT, RATE, SHARP } from './lighter.js';

export function createHeadset(K, { ground, press, text, map, gauge }) {
  const { THREE, renderer, scene, camera } = K, xr = renderer.xr, EYE = 1.66; let base = null, x = 0, y = 0, z = 0, yaw = 0, turned = false; const was = {};
  xr.enabled = true; if (LIGHT) xr.setFramebufferScaleFactor(SHARP); xr.setReferenceSpaceType('local-floor');
  const h = { on: false }, glove = new THREE.MeshBasicMaterial({ color: '#cbb597' }), grips = [0, 1].map(i => { const g = xr.getControllerGrip(i), m = new THREE.Mesh(new THREE.SphereGeometry(.04, 12, 8), glove); g.add(m); g.visible = false; scene.add(g); return g; });
  const beamG = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(0, 0, -1)]), caster = new THREE.Raycaster(), spin = new THREE.Matrix4();
  const rays = [0, 1].map(i => { const o = xr.getController(i), beam = new THREE.Line(beamG, new THREE.LineBasicMaterial({ color: '#ffe9b8', toneMapped: false })), r = { o, beam, right: false, live: false, seen: null, grip: grips[i] }; beam.visible = false; o.add(beam); scene.add(o);
    o.addEventListener('connected', e => { r.right = e.data.handedness === 'right'; r.live = true; }); o.addEventListener('disconnected', () => { r.live = beam.visible = false; });
    o.addEventListener('squeezestart', () => { if (!h.on) return; const mine = map().open && h.holder === r; h.holder = mine ? null : r; map().show(!mine, mine ? null : { o: grips[i], right: r.right }); });
    o.addEventListener('select', () => { if (h.on && map().open && h.holder !== r) map().act(point(r)); }); return r; });
  const point = r => { r.o.updateWorldMatrix(true, false); spin.identity().extractRotation(r.o.matrixWorld); caster.ray.origin.setFromMatrixPosition(r.o.matrixWorld); caster.ray.direction.set(0, 0, -1).applyMatrix4(spin); return map().look(caster); };
  const Y = new THREE.Vector3(0, 1, 0), turn = new THREE.Quaternion(), p = new THREE.Vector3(), f = new THREE.Vector3();

  // x, y, z, yaw: where the headset's floor point is in the villa, and which way its own "ahead" (minus z) points
  const settle = () => { if (!base) return; turn.setFromAxisAngle(Y, yaw); const inv = turn.clone().invert(), o = p.set(-x, -y, -z).applyQuaternion(inv); xr.setReferenceSpace(base.getOffsetReferenceSpace(new XRRigidTransform({ x: o.x, y: o.y, z: o.z }, { x: inv.x, y: inv.y, z: inv.z, w: inv.w }))); };
  const local = () => { f.set(camera.position.x - x, 0, camera.position.z - z); return f.applyAxisAngle(Y, -yaw); }; // the head, seen from the floor point

  h.stand = (tx, ty, tz, look) => { // put the head over a spot, looking along `look` (0 = plus z)
    const l = local().clone(); camera.getWorldDirection(p); const gaze = Math.atan2(p.x, p.z); yaw += h.fresh ? look + Math.PI - yaw : look - gaze; h.fresh = false; l.applyAxisAngle(Y, yaw); x = tx - l.x; y = ty; z = tz - l.z; settle(); };
  h.rate = () => Math.round((xr.getSession() || {}).frameRate || RATE); h.away = () => (xr.getSession() || {}).visibilityState !== 'visible';
  h.floor = () => y; h.hands = () => grips.every(g => g.visible) ? (rays[0].right ? [grips[1], grips[0]] : grips).flatMap(g => { // the left hand first
     g.getWorldPosition(p); return [p.x, p.y, p.z]; }) : [];

  h.step = dt => {
    const s = xr.getSession(); if (!s) return; K.cam.pos.copy(camera.position); let mx = 0, mz = 0, tr = 0; const now = {};
    for (const src of s.inputSources) { const g = src.gamepad; if (!g) continue; const [ax, ay] = g.axes.length >= 4 ? [g.axes[2], g.axes[3]] : [g.axes[0] || 0, g.axes[1] || 0]; if (src.handedness === 'left') { mx = ax; mz = ay; } else tr = ax; now[src.handedness + 4] = g.buttons[4] && g.buttons[4].pressed; now[src.handedness + 5] = g.buttons[5] && g.buttons[5].pressed; now[src.handedness + 3] = g.buttons[3] && g.buttons[3].pressed; }
    for (const [i, keys] of [[0, ['left4', 'right4']], [1, ['left5', 'right5']]]) if (keys.some(k => now[k] && !was[k])) press(i); if (now.left3 && !was.left3) gauge(); Object.assign(was, now);
    if (Math.hypot(mx, mz) > .15) { camera.getWorldDirection(p).setY(0).normalize(); const dx = (p.x * -mz - p.z * mx) * dt * 2.2, dz = (p.z * -mz + p.x * mx) * dt * 2.2, to = { x: camera.position.x + dx, y: y + EYE, z: camera.position.z + dz }, g = ground(to) ?? (ground({ x: camera.position.x, y: y + EYE, z: camera.position.z }) === null ? y : null); if (g !== null) { x += dx; z += dz; y += (g - y) * Math.min(1, dt * 9); settle(); } }
    else { const g = ground({ x: camera.position.x, y: y + EYE, z: camera.position.z }); if (g !== null && Math.abs(g - y) > .005) { y += (g - y) * Math.min(1, dt * 9); settle(); } }
    if (Math.abs(tr) > .6 && !turned) { turned = true; const l = local().clone(), hx = camera.position.x, hz = camera.position.z; yaw -= Math.sign(tr) * Math.PI / 4; l.applyAxisAngle(Y, yaw); x = hx - l.x; z = hz - l.z; settle(); } else if (Math.abs(tr) < .3) turned = false;
    let seen = null; for (const r of rays) { r.beam.visible = r.live && map().open && h.holder !== r; if (r.beam.visible) { const l = point(r); r.beam.scale.z = l ? l.h.distance : .6; seen = seen || l; } } if (map().open) map().aim(seen);
    sign(dt);
  };

  // the card from the screen, floating low in front, since a headset cannot show the page's own buttons
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 320; const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; const board = new THREE.Mesh(new THREE.PlaneGeometry(.80, .25), new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthTest: false, toneMapped: false })); board.renderOrder = 50; board.visible = false; scene.add(board); let shown = '';
  const sign = dt => { const [title, acts] = text(), k = title + '|' + acts.join('|'); board.visible = !!title && !map().open; if (k !== shown) { shown = k; const c = cv.getContext('2d'); c.clearRect(0, 0, 1024, 320); c.fillStyle = '#1d1216e0'; c.beginPath(); c.roundRect(4, 4, 1016, 312, 26); c.fill(); c.textAlign = 'center'; c.fillStyle = '#fbf1e2'; c.font = '400 42px "Libre Caslon Text", Georgia, serif'; let line = '', yy = 66; for (const w of title.split(' ')) { if (c.measureText(line + w).width > 940) { c.fillText(line, 512, yy); yy += 52; line = ''; } line += w + ' '; } c.fillText(line, 512, yy); c.fillStyle = '#e9b765'; c.fillText(acts.slice(0, 2).map((a, i) => `${i ? 'B or Y' : 'A or X'}: ${a}`).join('     '), 512, 282, 980); tx.needsUpdate = true; }
    camera.getWorldDirection(p).setY(0).normalize(); const a = p.multiplyScalar(1.25).add(camera.position); a.y = camera.position.y - .42; if (board.position.distanceTo(a) > 2) board.position.copy(a); board.position.lerp(a, Math.min(1, dt * 3)); board.lookAt(camera.position); };

  h.offer = async (button, begin, end) => {
    if (!navigator.xr || !await navigator.xr.isSessionSupported('immersive-vr').catch(() => false)) return; button.hidden = false;
    button.onclick = async () => { if (h.on) { xr.getSession().end(); return; } const s = await navigator.xr.requestSession('immersive-vr', { optionalFeatures: ['local-floor', 'bounded-floor', 'hand-tracking'] }).catch(e => { console.error(e); return null; }); if (!s) return;
      s.addEventListener('end', () => { h.on = false; base = null; grips.forEach(g => g.visible = false); rays.forEach(r => r.beam.visible = false); h.holder = null; map().show(false); board.visible = false; button.textContent = 'Enter VR'; end(); });
      await xr.setSession(s); if (LIGHT && s.updateTargetFrameRate && [...s.supportedFrameRates || []].includes(RATE)) s.updateTargetFrameRate(RATE).catch(() => { }); base = xr.getReferenceSpace(); h.fresh = true; h.holder = null; map().show(false); x = y = z = yaw = 0; h.on = true; button.textContent = 'Leave VR'; const at = K.cam.pos.clone(); camera.position.set(0, EYE, 0); K.cam.pos.copy(at); begin(); };
  };
  return h;
}
